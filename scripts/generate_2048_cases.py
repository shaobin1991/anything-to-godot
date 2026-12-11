"""Compatibility entry point for the packaged independent sample oracle."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from anything_to_godot.helpers.cocos2048_cases import *

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reference", nargs=argparse.REMAINDER, required=True)
    args = parser.parse_args()
    cases = write_cases(args.reference,args.output)
    print(f"Wrote {len(cases)} C++ reference cases to {args.output}")

if __name__ == "__main__":
    main()
