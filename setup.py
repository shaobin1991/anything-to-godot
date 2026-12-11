"""Bundle the canonical portable skill without maintaining a second source copy."""

from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildPy(build_py):
    def run(self):
        super().run()
        checks = Path(__file__).parent / "tests/engine"
        destination = Path(self.build_lib) / "anything_to_godot/check_bundle"
        self.mkpath(str(destination))
        for name in ("validate_2048.gd", "cocos2dx_2048_checks.gd"):
            self.copy_file(str(checks / name), str(destination / name))
        source = Path(__file__).parent / "skills/anything-to-godot"
        for path in sorted(source.rglob("*")):
            if path.is_symlink():
                raise ValueError("Skill bundle cannot contain symbolic links")
            if path.is_file() and "__pycache__" not in path.parts:
                destination = Path(self.build_lib) / "anything_to_godot/skill_bundle" / path.relative_to(source)
                self.mkpath(str(destination.parent))
                self.copy_file(str(path), str(destination))


setup(cmdclass={"build_py": BuildPy})
