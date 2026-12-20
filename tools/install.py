"""Install QARL, its QRL alias and both companion skills without overwriting local work."""
import argparse
from hashlib import sha256
import json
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


def install(dest, args, report):
    """Inspect the whole bundle before writing. A successful install includes a readback."""
    if SOURCE.is_symlink() or dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError("Use regular source and destination directories")
    states = report["skills"]
    sources = {}
    legacy = None
    for name in NAMES:
        files = snapshot(SOURCE / name)
        if not files.get(Path("SKILL.md")):
            raise ValueError(f"Missing SKILL.md for {name}")
        sources[name] = files
        target = dest / name
        if not target.exists() and not target.is_symlink():
            states[name] = "missing"
        elif snapshot(target) == files:
            states[name] = "unchanged"
        elif name == "qrl" and args.migrate_qrl and matches_legacy(target):
            legacy = target
            states[name] = "legacy"
        else:
            states[name] = "conflict"
    if "conflict" in states.values():
        return "conflict"
    if all(state == "unchanged" for state in states.values()):
        return "current"
    if args.check:
        return "missing"
    if legacy:
        parent = dest.resolve().parent
        if parent == dest.resolve():
            raise ValueError("Cannot back up a skill outside the filesystem root")
        backup = parent / "qrl-backup-v1.0.0"
        backup.mkdir(mode=0o700)  # An existing backup blocks migration before any skill changes.
        legacy.rename(backup / "qrl")
        report["backup"] = str(backup / "qrl")
    for name, files in sources.items():
        if states[name] == "unchanged":
            continue
        target = dest / name
        target.mkdir(parents=True)
        for relative, data in files.items():
            path = target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        states[name] = "installed"
    for name, files in sources.items():
        if snapshot(dest / name) != files:
            states[name] = "conflict"
            raise ValueError(f"Verification failed: {dest / name}")
    return "installed"


def main():
    default = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "skills"
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--dest", type=Path, default=default, help="Skills directory (default: CODEX_HOME/skills)")
    cli.add_argument("--json", action="store_true", help="Print one machine-readable result to stdout")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Compare only, exit 1 if missing or different")
    mode.add_argument("--migrate-qrl", action="store_true",
                      help="Back up pristine QRL 1.0.0 beside the skills directory and install QARL")
    args = cli.parse_args()
    report = {"mode": "check" if args.check else "install", "destination": str(args.dest), "skills": {}}
    try:
        dest = args.dest.expanduser().absolute()
        report["destination"] = str(dest)
        report["status"] = install(dest, args, report)
    except (OSError, ValueError, RuntimeError) as error:
        report.update(status="error", error=str(error))
    if args.json:
        print(json.dumps(report))
    else:
        if "backup" in report:
            print(f"Backed up: {report['backup']}")
        for name, state in report["skills"].items():
            stream = sys.stderr if state == "conflict" else sys.stdout
            print(f"{state.title()}: {Path(report['destination']) / name}", file=stream)
        if "error" in report:
            print(f"Cannot install QARL: {report['error']}", file=sys.stderr)
    return int(report["status"] not in {"installed", "current"})


if __name__ == "__main__":
    sys.exit(main())
