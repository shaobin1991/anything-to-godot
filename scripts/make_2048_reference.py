"""Compatibility entry point for the packaged independent sample oracle."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from anything_to_godot.helpers.cocos2048_reference import *

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    print(write_reference(args.source,args.output))

if __name__ == "__main__":
    main()
