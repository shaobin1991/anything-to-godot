"""Run an authorized native Windows build with an explicit environment block.

Example: python scripts/run_windows_build.py -- cmake.exe -S source -B build
Only the child environment is normalized; global settings are unchanged.
"""
import argparse
import os
import subprocess


def run(command, environment):
    # Windows names are case-insensitive; explicit env avoids inheriting a raw
    # environment block containing both NAME and name from a Unix-style host.
    normalized = {name.upper(): value for name, value in environment.items()}
    return subprocess.run(command, env=normalized, shell=False).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command[:1] == ["--"]:
        command = command[1:]
    if not command:
        parser.error("Supply a native executable and its arguments after --")
    if os.name != "nt":
        parser.error("This helper targets Windows native builds")
    try:
        return run(command, os.environ)
    except OSError as error:
        # Do not echo environment values or command arguments into diagnostics.
        parser.exit(1, f"Cannot start native build (OS error {error.errno})\n")


if __name__ == "__main__":
    raise SystemExit(main())
