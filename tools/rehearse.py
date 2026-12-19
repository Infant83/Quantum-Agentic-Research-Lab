"""Build the QARL teaching note and inspect the figure and the typeset page."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
WORKFLOW = SKILLS / "paper-workflow"
FIGURES = SKILLS / "paper-figures"


def run(cwd, *args):
    proc = subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, errors="replace")
    if proc.returncode:
        raise RuntimeError(f"{args[0]} exited {proc.returncode}\n{proc.stdout[-1600:]}")
    return proc.stdout


def typeset(folder, engine, stem, pages):
    for _ in range(2):
        run(folder, engine, "-no-shell-escape", "-interaction=nonstopmode",
            "-halt-on-error", f"{stem}.tex")
    log = (folder / f"{stem}.log").read_text(errors="replace")
    flags = [line for line in log.splitlines() if re.search(
        r"Overfull|Missing character|LaTeX Warning|Package \S+ Warning|undefined references", line)]
    if flags or not re.search(rf"Output written on .*?\.pdf \({pages} page[s]?\b", log):
        raise RuntimeError(f"Check {stem}.log for page count or warnings\n" + "\n".join(flags))


def rehearse(output):
    output.mkdir(parents=True)
    study = output / "study"
    shutil.copytree(WORKFLOW / "assets/demo", study, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    shutil.copyfile(SKILLS / "qarl/assets/article.tex", study / "article.tex")
    print(run(study, sys.executable, "plot.py").strip())
    typeset(study, "pdflatex", "article", 1)
    # Only modify the disposable manifest. The sources are read-only.
    manifest = study / "links.json"
    config = json.loads(manifest.read_text(encoding="utf-8"))
    config["artifacts"].extend(["article.tex", "article.pdf"])
    manifest.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    for mode in ("--seal", "--verify"):
        print(run(output, sys.executable, WORKFLOW / "scripts/packet.py", study,
                  mode, output / "claims.json").strip())
    for source, label, extra in (("joint.pdf", "figure", ("--width-mm", "152")),
                                 ("article.pdf", "article", ())):
        print(run(output, sys.executable, FIGURES / "scripts/proof.py", study / source,
                  "--vector-only", *extra, "--out", label).strip())
    print("Inspect both pairs of previews. The proof assistants are a separate check.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", required=True, type=Path, help="New build directory")
    cli.add_argument("--guide", action="store_true", help="Also build the Korean QARL handbook")
    args = cli.parse_args()
    folder = args.out.expanduser().resolve()
    try:
        rehearse(folder)
        if args.guide:
            from guide import handbook
            handbook(folder, SKILLS, run, typeset)
    except (OSError, RuntimeError, ValueError) as error:
        sys.exit(str(error))
