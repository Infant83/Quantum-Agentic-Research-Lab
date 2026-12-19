"""Rehearse the exact bundled example only. No downloads and no project discovery."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "assets/demo"
PIN = "39f682b7ba292509969e5327ff5a053b1f68266784c7c7e33a56e1c638618773"
NAMES = ["joint_floor", "ten_units", "sharp_case", "missing_b"]


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def run(cwd, cmd, reject=None):
    proc = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=205)
    if reject:
        if proc.returncode <= 0 or reject not in proc.stdout+proc.stderr:
            raise RuntimeError("Negative control failed for an unexpected reason or was accepted")
        return reject
    if proc.returncode:
        raise RuntimeError((proc.stdout+proc.stderr)[-1000:])
    return proc.stdout.strip()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--lean",default="lean")
    cli.add_argument("--rocq-vsix",required=True,type=Path)
    cli.add_argument("--out",type=Path,required=True)
    args = cli.parse_args()
    lean, node = shutil.which(args.lean),shutil.which("node")
    if not lean or not node or args.out.exists():
        cli.error("Need Lean, Node.js and a new report path")
    if sha(args.rocq_vsix) != PIN:
        cli.error("Unexpected coq-lsp VSIX digest")
    ls, vs = DEMO/"Joint.lean", DEMO/"Joint.v"
    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        for file in (ls,vs):
            shutil.copyfile(file,tmp/file.name)
        report = {"scope":"Constructed Joint example only", "inputs":{f.name:sha(f) for f in
                  [ls,vs,HERE/"rocq_demo.cjs",Path(__file__)]},"vsix_sha256":PIN}
        log = run(tmp,[lean,"Joint.lean"])
        if not all(f"'{n}' " in log for n in NAMES) or "sorry" in log:
            raise ValueError("Check Lean assumptions and declaration names")
        bad = ls.read_text().replace("¬ (8 ≤ 7)", "(8 ≤ 7)")
        (tmp/"Reject.lean").write_text(bad)
        report["lean"]={"version":run(tmp,[lean,"--version"]), "assumptions":log,
                        "negative_diagnostic":run(tmp,[lean,"Reject.lean"],"is false")}
        with zipfile.ZipFile(args.rocq_vsix) as archive:
            for member in archive.infolist():
                if member.filename.startswith("extension/wasm-bin/"):
                    archive.extract(member,tmp)
        cmd=[node,HERE/"rocq_demo.cjs",tmp/"extension/wasm-bin"]
        result=json.loads(run(tmp,cmd+["Joint.v"]))
        if result["version"]["coq"]!="9.1.0" or not result["assumptions"].startswith("Closed under") or result["warnings"]:
            raise ValueError("Review Rocq assumptions, version or warnings")
        (tmp/"Reject.v").write_text(vs.read_text().replace("~ (8 <= 7)", "(8 <= 7)"))
        result["negative_diagnostic"]=run(tmp,cmd+["Reject.v"],"in proof sharp_case")
        result["node"]=run(tmp,[node,"--version"])
        report["rocq"]=result
        with args.out.open("x",encoding="utf-8") as stream:
            json.dump(report,stream,indent=2,ensure_ascii=False)
            stream.write("\n")
        print("Joint example checked in Lean and Rocq. Read the scope and assumptions in",args.out)


if __name__=="__main__":
    main()
