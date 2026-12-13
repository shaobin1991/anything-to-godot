"""Own one fixed scratch directory while retaining reports beside it."""

from contextlib import contextmanager
from pathlib import Path
import shutil
import time


def _remove_scratch(path):
    for attempt in range(8):
        if not path.exists():
            return
        try:
            shutil.rmtree(path)
            return
        except OSError as error:
            # Windows scanners can briefly hold freshly unpacked directories open.
            if getattr(error, "winerror", None) not in {5, 32, 145} or attempt == 7:
                raise
            time.sleep(min(0.1 * 2 ** attempt, 0.8))


def publish_directory(staged, target, *, attempts=8):
    """Publish owned staging without replacing an existing target."""
    staged, target = Path(staged), Path(target)
    for attempt in range(attempts):
        if target.exists() or target.is_symlink():
            raise FileExistsError(f"Publication target already exists: {target}")
        try:
            staged.rename(target)
            return
        except OSError as error:
            # A scanner may briefly hold a freshly copied directory on Windows.
            if getattr(error, "winerror", None) not in {5, 32} or attempt + 1 == attempts:
                raise
            time.sleep(min(0.1 * 2 ** attempt, 0.8))


@contextmanager
def validation_workspace(directory, protected=(), *, after_cleanup=None):
    root = Path(directory).resolve()
    for path in protected:
        path = Path(path).resolve()
        if root.is_relative_to(path) or path.is_relative_to(root):
            raise ValueError(f"Validation workspace overlaps protected input: {path}")
    root.mkdir(parents=True, exist_ok=True)
    marker = root / ".anything-to-godot-validation"
    identity = "anything-to-godot fixed validation workspace v1\n"
    if not marker.exists():
        if any(root.iterdir()):
            raise ValueError("Refusing to claim a nonempty validation workspace")
        marker.write_text(identity, encoding="utf-8")
    if marker.is_symlink() or marker.read_text(encoding="utf-8") != identity:
        raise ValueError("Invalid validation workspace ownership marker")
    lock = root / ".lock"
    lock.mkdir()
    try:
        work = root / "work"
        try:
            # Never follow a replacement junction/symlink when deleting scratch data.
            if work.resolve() != root / "work" or work.is_symlink():
                raise ValueError("Scratch directory redirects outside its owned path")
            if work.exists():
                _remove_scratch(work)
            work.mkdir()
            yield work
        finally:
            cleanup_error = None
            try:
                if work.exists() and not work.is_symlink() and work.resolve() == root / "work":
                    _remove_scratch(work)
            except BaseException as error:
                cleanup_error = error
                raise
            finally:
                # Publish final reports while the same workspace is still locked.
                if after_cleanup is not None:
                    after_cleanup(work, cleanup_error)
    finally:
        lock.rmdir()
