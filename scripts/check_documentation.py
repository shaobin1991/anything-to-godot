"""Check bilingual documentation coverage, local navigation and rule identities."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")
RULE = re.compile(r"\b(?:cocos2dx|cocos-creator|unity|unreal|layaair|validation)\.[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*)+\b")
IDENTITY = re.compile(r"[a-z][a-z0-9-]*(?:\.[a-z][a-z0-9-]*){2,}")
DECLARATION = re.compile(r"^\s*(?:Rule ID|ID|规则 ID)\s*[:：]\s*`([^`]+)`", re.M)


def prose(text):
    """Ignore examples so sample links and headings are not treated as navigation."""
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield line


def anchors(text):
    result = set()
    counts = Counter()
    for line in prose(text):
        result.update(re.findall(r'<a\s+id="([^"]+)"', line))
        if re.match(r"^#{1,6} ", line):
            title = re.sub(r"^#+ ", "", line)
            slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
            count = counts[slug]
            counts[slug] += 1
            result.add(slug + (f"-{count}" if count else ""))
    return result


def check(root):
    docs = sorted(f for f in root.rglob("*.md")
                  if not any(p.startswith(".") for p in f.relative_to(root).parts))
    human = [f for f in docs if f.relative_to(root).parts[0] != "skills"]
    base = [f for f in human if ".zh-CN." not in f.name]
    errors = []
    texts = {f: f.read_text(encoding="utf-8") for f in docs}
    ids = {f: anchors(text) for f, text in texts.items()}

    def error(path, message):
        errors.append(f"{path.relative_to(root).as_posix()}: {message}")

    definitions = {}
    for path in docs:
        if path.name.startswith("RULE_TEMPLATE"):
            continue
        for line in prose(texts[path]):
            for identity in DECLARATION.findall(line):
                if not IDENTITY.fullmatch(identity):
                    error(path, f"invalid semantic rule ID: {identity}")
                elif ".zh-CN." not in path.name:
                    if identity in definitions:
                        error(path, f"duplicate rule ID: {identity}; first declared in {definitions[identity].relative_to(root).as_posix()}")
                    else:
                        definitions[identity] = path

    for source in base:
        target = source.with_name(source.stem + ".zh-CN.md")
        if target not in texts:
            error(source, "missing Chinese counterpart")
            continue
        rule_ids = lambda text: set(RULE.findall(text)) | set(DECLARATION.findall("\n".join(prose(text))))
        if rule_ids(texts[source]) != rule_ids(texts[target]):
            error(target, "rule IDs differ from English counterpart")
        # Diagram labels are prose and may be translated; executable examples must match.
        examples = lambda text: [(language.strip(), None if language.strip() == "mermaid" else body)
                                 for language, body in re.findall(r"^```([^\n]*)\n(.*?)^```", text, re.M | re.S)]
        if examples(texts[source]) != examples(texts[target]):
            error(target, "fenced examples differ from English counterpart")
        for path, label, destination in [(source, "\u7b80\u4f53\u4e2d\u6587", target.name),
                                         (target, "English", source.name)]:
            if not any(m[1] == label and m[2] == destination
                       for line in prose(texts[path]) for m in LINK.finditer(line)):
                error(path, "missing language switch")
    for path in human:
        for line in prose(texts[path]):
            for match in LINK.finditer(line):
                label, url = match.groups()
                parsed = urlsplit(url)
                if parsed.scheme or parsed.netloc:
                    continue
                dest = (path.parent / unquote(parsed.path)).resolve() if parsed.path else path
                if not dest.exists():
                    error(path, f"missing local target: {url}")
                    continue
                if parsed.fragment and dest.suffix == ".md":
                    dest_ids = ids.get(dest)
                    if dest_ids is None:
                        dest_ids = anchors(dest.read_text(encoding="utf-8"))
                    if unquote(parsed.fragment) not in dest_ids:
                        error(path, f"missing section: {url}")
                if ".zh-CN." in path.name and dest in base and label != "English":
                    error(path, f"Chinese navigation points to English prose: {url}")
    return len(base), errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    pairs, errors = check(args.root.resolve())
    print(json.dumps({"document_pairs": pairs, "errors": errors}, indent=2))
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
