"""Install QARL, its QRL alias and both companion skills without overwriting local work."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parents[1] / "skills"
NAMES = ("qarl", "qrl", "paper-workflow", "paper-figures")
# SHA-256 of the sorted seven-entry shasum manifest for v1.0.0:skills/qrl/.
QRL_V1 = "770b108efbb42eab467774b34f84c20a1ed6b344f8199332a3ba42b6f50c5e48"
IGNORE = {".DS_Store", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}


def snapshot(root, *, strict=False):
    """Read this small bundle once so installation uses the exact bytes checked."""
    files = {}

    def visit(path):
        if path.is_symlink():
            raise ValueError(f"Refusing symbolic link: {path}")
        if not strict and (path.name in IGNORE or path.suffix in {".pyc", ".pyo"}):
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


def matches_legacy(root):
    files = snapshot(root, strict=True)
    manifest = "".join(f"{sha256(files[p]).hexdigest()}  {p.as_posix()}\n"
                       for p in sorted(files, key=Path.as_posix))
    return sha256(manifest.encode()).hexdigest() == QRL_V1


def main():
    default = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dest", type=Path, default=default, help="Skills directory (default: CODEX_HOME/skills)")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare only, exit 1 if missing or different")
    mode.add_argument("--migrate-qrl", action="store_true",
                      help="Back up pristine QRL 1.0.0 beside the skills directory and install QARL")
    args = cli.parse_args()
    dest = args.dest.expanduser()
    if SOURCE.is_symlink() or dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError("Use regular source and destination directories")
    missing = {}
    conflict = False
    legacy = None
    for name in NAMES:
        files = snapshot(SOURCE / name)
        if not files.get(Path("SKILL.md")):
            raise ValueError(f"Missing SKILL.md for {name}")
        target = dest / name
        if not target.exists() and not target.is_symlink():
            missing[target] = files
            print(f"Missing: {target}")
        elif snapshot(target) == files:
            print(f"Unchanged: {target}")
        elif name == "qrl" and args.migrate_qrl and matches_legacy(target):
            legacy = target
            missing[target] = files
        else:
            conflict = True
            print(f"Conflict: {target}", file=sys.stderr)
    if conflict or args.check:
        return int(conflict or bool(missing))
    if legacy:
        parent = dest.resolve().parent
        if parent == dest.resolve():
            raise ValueError("Cannot back up a skill outside the filesystem root")
        backup = parent / "qrl-backup-v1.0.0"
        backup.mkdir(mode=0o700)  # An existing backup blocks migration before any skill changes.
        legacy.rename(backup / "qrl")
        print(f"Backed up: {backup / 'qrl'}")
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
        sys.exit(f"Cannot install QARL: {error}")
