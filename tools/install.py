"""Install QRL and both companion skills without replacing local work."""
import argparse
import os
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[1] / "skills"
NAMES = ("qrl", "paper-workflow", "paper-figures")
IGNORE = {".DS_Store", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}


def snapshot(root):
    """Read this small bundle once so installation uses the exact bytes checked."""
    files = {}

    def visit(path):
        if path.is_symlink():
            raise ValueError(f"Refusing symbolic link: {path}")
        if path.name in IGNORE or path.suffix in {".pyc", ".pyo"}:
            return
        if path.is_dir():
            for child in path.iterdir():
                visit(child)
        elif path.is_file():
            files[path.relative_to(root)] = path.read_bytes()
        else:
            raise ValueError(f"Unsupported or missing path: {path}")

    visit(root)
    return files


def main():
    default = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dest", type=Path, default=default, help="Skills directory (default: CODEX_HOME/skills)")
    cli.add_argument("--check", action="store_true", help="Compare only, exit 1 if missing or different")
    args = cli.parse_args()
    dest = args.dest.expanduser()
    if SOURCE.is_symlink() or dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError("Use regular source and destination directories")
    missing = {}
    conflict = False
    for name in NAMES:
        files = snapshot(SOURCE / name)
        if not files.get(Path("SKILL.md")):
            raise ValueError(f"Missing SKILL.md for {name}")
        target = dest / name
        if not target.exists() and not target.is_symlink():
            missing[target] = files
            print(f"Missing: {target}")
        elif snapshot(target) != files:
            conflict = True
            print(f"Conflict: {target}", file=sys.stderr)
        else:
            print(f"Unchanged: {target}")
    if conflict or args.check:
        return int(conflict or bool(missing))
    for target, files in missing.items():
        target.mkdir(parents=True)
        for relative, data in files.items():
            path = target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        print(f"Installed: {target}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(f"Cannot install QRL: {error}")
