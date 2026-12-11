"""Copy reusable platform adapters without overwriting target edits."""
import argparse
from pathlib import Path
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True, type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    if not (project / 'project.godot').is_file():
        parser.error('--project must contain project.godot')
    source = Path(__file__).resolve().parents[1] / 'src/anything_to_godot/runtime/services'
    target = project / 'services'
    files = list(source.iterdir())
    for item in files:
        destination = target / item.name
        if destination.exists() and destination.read_bytes() != item.read_bytes():
            raise RuntimeError(f'Refusing to overwrite modified adapter: {destination}')
    target.mkdir(exist_ok=True)
    for item in files:
        shutil.copyfile(item, target / item.name)
    print(f'Prepared {len(files)} service files; SDK plugins require separate installation')


if __name__ == '__main__':
    main()
