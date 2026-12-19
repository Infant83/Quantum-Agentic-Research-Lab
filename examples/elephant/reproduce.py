"""Replay QARL's elephant example in a fresh output directory. Python 3.9+."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    for name in ("elephant.tex", "references.bib", "results.txt", "clearance.py", "figures.py"):
        shutil.copyfile(ROOT / name, out / name)

    def run(*args):
        result = subprocess.run(args, cwd=out, text=True, errors="replace",
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if result.returncode:
            raise ValueError(f"{args[0]} failed\n{result.stdout[-1800:]}")
        return result.stdout

    print(run(sys.executable, "-B", "clearance.py", "--check"), end="")
    run(sys.executable, "-B", "figures.py")
    tex = ("pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "elephant.tex")
    run(*tex)
    bib = run("bibtex", "elephant")
    if "Warning--" in bib:
        raise ValueError(bib)
    run(*tex)
    run(*tex)
    log = (out / "elephant.log").read_text(errors="replace")
    if not re.search(r"Output written on elephant.pdf \(2 pages", log):
        raise ValueError("Expected two pages. Inspect elephant.log.")
    flags = [line for line in log.splitlines() if re.search(
        r"Overfull|Missing character|Warning:|undefined references|undefined citations", line)]
    if flags:
        raise ValueError("\n".join(flags))
    for name in ("fridges.pdf", "turn.pdf", "elephant.pdf"):
        raw = (out / name).read_bytes()
        match = "identical" if raw == (ROOT / name).read_bytes() else "differs (check rendering and versions)"
        print(name, hashlib.sha256(raw).hexdigest(), match)
    print("Two-page calculation example built at", out / "elephant.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="A new directory")
    try:
        build(parser.parse_args().out.expanduser().resolve())
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
