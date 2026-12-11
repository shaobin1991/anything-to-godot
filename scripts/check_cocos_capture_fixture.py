"""Check only the maintained Cocos camera/stencil/scene-replacement fixture."""
import argparse
import json
from pathlib import Path


def inspect(directory):
    from PIL import Image, ImageChops, ImageDraw
    directory = Path(directory)
    report = json.loads((directory / 'preflight.json').read_text(encoding='utf-8'))
    if report.get('status') != 'captured' or report.get('visible') is not False or report.get('focused') is not False:
        raise ValueError('Expected a completed hidden capture')
    if report.get('extra_iterations') != 3:
        raise ValueError('Fixture requires three extra iterations')
    for name, color in [('initial.png', (255, 0, 0)), ('final.png', (255, 255, 0))]:
        with Image.open(directory / name) as image:
            actual = image.convert('RGB')
            if actual.size != (320, 240):
                raise ValueError('Expected 320x240 fixture pixels')
            expected = Image.new('RGB', actual.size)
            draw = ImageDraw.Draw(expected)
            draw.rectangle((10, 210, 29, 229), fill=color)
            draw.rectangle((100, 210, 119, 229), fill=(0, 255, 0))
            if ImageChops.difference(actual, expected).getbbox() is not None:
                raise ValueError('Camera exclusion, stencil bounds or running scene differs: ' + name)
    return {'passed': True, 'checks': 2, 'scope': 'Synthetic Cocos camera/stencil/scene replacement fixture only'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, required=True)
    args = parser.parse_args()
    try:
        result = inspect(args.results)
    except (OSError, ValueError, ImportError) as error:
        result = {'passed': False, 'error': str(error)}
    print(json.dumps(result))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
