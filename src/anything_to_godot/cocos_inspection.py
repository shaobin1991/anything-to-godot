"""Bounded textual Cocos source context, not a C++ compiler or call graph."""
import ast
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

LIMIT = 8 * 1024 * 1024


def reject_link(path):
    if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
        raise ValueError("Linked/reparse input is unsupported: " + str(path))


def mask_cpp(text):
    pattern = r'//[^\n]*|/\*[\s\S]*?\*/|R"([^ ()\\\t\r\n]{0,16})\([\s\S]*?\)\1"|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
    masked = re.sub(pattern, lambda match: re.sub(r"[^\r\n]", " ", match[0]), text)
    if "/*" in masked or '"' in masked or "'" in masked:
        raise ValueError("Unterminated or unsupported C++ literal/comment")
    return masked


def closing(mask, opening, left="{", right="}"):
    depth = 0
    for index in range(opening, len(mask)):
        depth += (mask[index] == left) - (mask[index] == right)
        if depth > 256:
            raise ValueError("C++ delimiter nesting exceeds 256")
        if depth == 0:
            return index
    raise ValueError("Unbalanced C++ delimiters")


def constant_value(expression, known):
    # Python accepts digit separators/suffix forms with different C++ meanings.
    for token in re.findall(r"\b[0-9][\w.]*", expression):
        if not re.fullmatch(r"0|[1-9][0-9]*", token):
            raise ValueError("Only unsuffixed decimal integer literals are supported")
    def value(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            result = node.value
        elif isinstance(node, ast.Name):
            result = known[node.id]
            if type(result) is not int:
                raise ValueError("Integer constant required")
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            result = value(node.operand) * (-1 if isinstance(node.op, ast.USub) else 1)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div)):
            a, b = value(node.left), value(node.right)
            if isinstance(node.op, ast.Add): result = a + b
            elif isinstance(node.op, ast.Sub): result = a - b
            elif isinstance(node.op, ast.Mult): result = a * b
            else:
                if b == 0: raise ValueError("Division by zero")
                result = (abs(a) // abs(b)) * (-1 if (a < 0) != (b < 0) else 1)
        else:
            raise ValueError("Unsupported constant expression")
        if not -(2 ** 31) <= result < 2 ** 31:
            raise ValueError("Constant overflows int32")
        return result
    if len(expression) > 1024:
        raise ValueError("Constant expression exceeds limit")
    return value(ast.parse(expression, mode="eval").body)


def file_context(text):
    mask = mask_cpp(text)
    classes = []
    for match in re.finditer(r"\b(?:class|struct)\s+(\w+)\s*([^;{}]*)\{", mask):
        if len(classes) >= 256: raise ValueError("Class candidates exceed 256 per file")
        opening = match.end() - 1
        end = closing(mask, opening)
        declarations = []
        body = mask[opening + 1:end]
        # Keep only class-level declarations; local constants are not member context.
        level = 0
        levels = []
        for character in body:
            levels.append(level)
            level += (character == "{") - (character == "}")
        for declaration in re.finditer(r"\b(?:const|constexpr)\s+(int|bool)\s+(\w+)\s*=\s*([^;{}]+);", body):
            if levels[declaration.start()] == 0:
                if len(declarations) >= 1024: raise ValueError("Constant declarations exceed 1,024 per class")
                declarations.append({"type": declaration[1], "name": declaration[2],
                                     "expression": declaration[3].strip(),
                                     "initializer_override_hint": bool(re.search(r"\b" + re.escape(declaration[2]) + r"\s*[({]", body))
                                     or bool(re.search(r"\bvolatile\b", body[max(body.rfind(";", 0, declaration.start()), body.rfind("}", 0, declaration.start())) + 1:declaration.start()])),
                                     "line": text[:opening + 1 + declaration.start()].count("\n") + 1})
        known = {}
        unique = Counter(item["name"] for item in declarations)
        for _ in range(len(declarations)):
            changed = False
            for item in declarations:
                name = item["name"]
                if name in known or unique[name] != 1 or item["initializer_override_hint"]:
                    continue
                try:
                    result = (constant_value(item["expression"], known) if item["type"] == "int"
                              else {"true": True, "false": False}[item["expression"]])
                    known[name] = result
                    item["value"] = result
                    changed = True
                except (ValueError, KeyError, SyntaxError, RecursionError):
                    pass
            if not changed:
                break
        classes.append({"name": match[1], "inheritance_hint": match[2].strip(),
                        "line": text[:match.start()].count("\n") + 1, "constants": declarations})
    methods = []
    consumed = -1
    for match in re.finditer(r"\b((?:[A-Za-z_]\w*::)+)(~?[A-Za-z_]\w*)\s*\(", mask):
        if match.start() <= consumed:
            continue
        if len(methods) >= 4096: raise ValueError("Method candidates exceed 4,096 per file")
        opening = match.end() - 1
        param_end = closing(mask, opening, "(", ")")
        tail = re.match(r"\s*(?:const\s*)?(?=\{)", mask[param_end + 1:])
        owner, name = match[1][:-2], match[2]
        constructor = name in {owner.split("::")[-1], "~" + owner.split("::")[-1]}
        if tail:
            body_start = param_end + 1 + tail.end()
        elif constructor and mask[param_end + 1:].lstrip().startswith(":"):
            body_start = mask.find("{", param_end + 1)
            if body_start < 0: continue
        else:
            continue
        end = closing(mask, body_start)
        start = mask.rfind("\n", 0, match.start()) + 1
        prefix = mask[start:match.start()].strip()
        return_type = re.sub(r"^(?:inline\s+)?", "", prefix).strip()
        methods.append({"owner": owner, "name": name, "qualified_name": owner + "::" + name,
                        "return_type": return_type, "parameters": text[opening + 1:param_end],
                        "line": text[:start].count("\n") + 1, "end_line": text[:end].count("\n") + 1,
                        "constructor": constructor, "source": text[start:end + 1],
                        "body": text[body_start + 1:end], "basis": "textual-definition-candidate"})
        consumed = end
    return {"classes": classes, "methods": methods,
            "includes": [match[1] for match in re.finditer(r'^\s*#\s*include\s*[<"]([^>"\n]+)[>"]', text, re.MULTILINE)
                         if "#" in mask[match.start():match.end()]],
            "symbol_hints": sorted(set(re.findall(r"\b(?:scheduleUpdate|schedule|unschedule|createScene|runWithScene|onKeyPressed|onKeyReleased|drawRect|drawSolidRect)\b", mask)))}


def inspect_project(source, output):
    source = Path(source).resolve(strict=True)
    original_output = Path(output)
    if os.path.lexists(original_output):
        raise ValueError("Output already exists; choose a fresh directory")
    output = original_output.resolve()
    if source.is_relative_to(output) or output.is_relative_to(source):
        raise ValueError("Source and output must not contain each other")
    roots = [path for path in (source / "Classes", source / "src/Classes") if path.is_dir()]
    if len(roots) != 1:
        raise ValueError("Expected exactly one Classes/ or src/Classes/ source tree")
    for path in (roots[0], roots[0].parent): reject_link(path)
    paths = []
    entries = 0
    for current, directories, files in os.walk(roots[0], followlinks=False):
        directories.sort()
        for name in directories + sorted(files):
            path = Path(current) / name
            reject_link(path)
            entries += 1
            if entries > 20000:
                raise ValueError("Source tree exceeds 20,000 entries")
            if path.is_file() and path.suffix.lower() in {".cpp", ".cc", ".cxx", ".h", ".hpp"}:
                paths.append(path)
    documents, hashes, evidence = {}, {}, False
    total = 0
    for path in sorted(paths):
        with path.open("rb") as stream: raw = stream.read(LIMIT + 1)
        if len(raw) > LIMIT: raise ValueError("Source exceeds 8 MiB: " + path.name)
        total += len(raw)
        if total > 64 * 1024 * 1024: raise ValueError("Source text exceeds 64 MiB total")
        text = raw.decode("utf-8-sig")
        relative = path.relative_to(source).as_posix()
        context = file_context(text)
        context["source"] = text
        context["resource_hints"] = sorted(set(re.findall(r'"([^"\r\n]+\.(?:png|jpg|plist|ttf|mp3|wav))"', text)))
        documents[relative] = context
        hashes[relative] = hashlib.sha256(raw).hexdigest()
        evidence |= "cocos2d.h" in context["includes"]
    if not evidence:
        raise ValueError("Source tree lacks cocos2d.h include evidence")
    version = None
    metadata = source / ".cocos-project.json"
    if metadata.exists():
        reject_link(metadata)
        if metadata.stat().st_size > LIMIT: raise ValueError("Oversized project metadata")
        raw = metadata.read_bytes()
        data = json.loads(raw.decode("utf-8-sig"))
        version = data.get("engine_version") if isinstance(data, dict) else None
        hashes[metadata.name] = hashlib.sha256(raw).hexdigest()
    methods = []
    for path, context in documents.items():
        for item in context["methods"]:
            item["id"] = "method_" + str(len(methods))
            methods.append({"id": item["id"], "file": path, "line": item["line"],
                            "qualified_name": item["qualified_name"]})
    report = {"schema_version": 1, "engine": "cocos2d-x", "status": "inspected", "source_version": version,
              "conversion_available": False, "class_tree": roots[0].relative_to(source).as_posix(),
              "documents": sorted(documents), "methods": methods, "source_hashes": hashes,
              "limits": ["Textual qualified definition candidates; no C++ AST/call-graph guarantee",
                         "In-class inline methods, macros/templates and inherited state need agent context",
                         "Literal resource and API hints may include inactive source; no engine execution"]}
    notice_data = None
    notice = source / "LICENSE"
    if notice.is_file():
        reject_link(notice)
        with notice.open("rb") as stream: notice_data = stream.read(1024 * 1024 + 1)
        if len(notice_data) > 1024 * 1024: raise ValueError("Oversized source notice")
        report["source_notice"] = {"path": "LICENSE", "sha256": hashlib.sha256(notice_data).hexdigest()}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cocos-inspect-", dir=output.parent) as temporary:
        staged = Path(temporary) / "inspection"
        for path, data in documents.items():
            target = staged / "documents" / (path + ".json")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        (staged / "inspection-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        if notice_data is not None: (staged / "SOURCE_LICENSE.txt").write_bytes(notice_data)
        staged.rename(output)
    return report
