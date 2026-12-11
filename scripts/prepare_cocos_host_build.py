"""Prepare an isolated Windows Cocos host project using an existing engine build."""

import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "http://schemas.microsoft.com/developer/msbuild/2003"
TAG = "{" + NS + "}"


def prepare(reference: Path, host: Path) -> Path:
    reference = reference.resolve(strict=True)
    host = host.resolve(strict=True)
    project = host / "original_physics.vcxproj"
    if project.exists():
        raise ValueError("Host build project already exists.")
    if not (host / "main.cpp").is_file() or not (host / "official_methods.inc").is_file():
        raise ValueError("Prepare the official physics host first.")
    tree = ET.parse(reference)
    root = tree.getroot()
    for group in root.findall(TAG + "ItemGroup"):
        for item in list(group):
            if item.tag in {TAG + name for name in ["ClCompile", "ClInclude", "CustomBuild", "ProjectReference"]}:
                group.remove(item)
    group = ET.SubElement(root, TAG + "ItemGroup")
    ET.SubElement(group, TAG + "ClCompile", Include=str(host / "main.cpp"))
    for item in root.iter(TAG + "AdditionalDependencies"):
        parts = []
        for part in (item.text or "").split(";"):
            path = Path(part)
            if part and not path.is_absolute() and ("/" in part or "\\" in part) and "$(" not in part:
                # Unselected configurations may not have been built (e.g. Debug).
                path = (reference.parent / path).resolve()
                part = str(path)
            parts.append(part)
        item.text = ";".join(parts)
    for group in root.findall(TAG + "ItemDefinitionGroup"):
        for name in ["PreBuildEvent", "PostBuildEvent"]:
            item = group.find(TAG + name)
            if item is not None:
                group.remove(item)
    for name, filename in [("ImportLibrary", "original_physics.lib"), ("ProgramDataBaseFile", "original_physics.pdb")]:
        for item in root.iter(TAG + name):
            item.text = str(host / "bin" / filename)
    group = ET.Element(TAG + "PropertyGroup")
    for name, value in [("OutDir", str(host / "bin") + "\\"), ("IntDir", str(host / "obj") + "\\"), ("TargetName", "original_physics")]:
        ET.SubElement(group, TAG + name).text = value
    index = next(i for i, item in enumerate(root) if item.tag == TAG + "Import" and "Microsoft.Cpp.targets" in item.attrib.get("Project", ""))
    root.insert(index, group)
    ET.register_namespace("", NS)
    tree.write(project, encoding="utf-8", xml_declaration=True)
    return project


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-project", required=True, type=Path)
    parser.add_argument("--host", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(prepare(args.reference_project, args.host))
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
