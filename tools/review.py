"""Run fresh, offline checks. Existing receipts never confer proof status."""
import argparse
import datetime
import hashlib
import io
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from arithmetic import audit_lean, audit_rocq, generate, reject_lean, reject_rocq, require

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills/paper-workflow/scripts"))
import packet
from check_demo import PIN

REPORT = "proofs.json"
WORKER = HERE / "rocq_worker.cjs"
SCOPE = "Generated integer implications and concrete witnesses only. Prose, evidence and modelling need review."


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, "Duplicate JSON key " + k)
        obj[k] = v
    return obj


def load(path):
    def reject(value):
        raise ValueError("Expected finite JSON numbers, got " + value)
    def finite(value):
        number = float(value)
        return number if math.isfinite(number) else reject(value)
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                      parse_constant=reject, parse_float=finite)


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


def local(folder, rel):
    require(isinstance(rel, str) and rel and Path(rel).as_posix() == rel and not Path(rel).is_absolute(),
            "Use canonical relative file names")
    cur = folder
    for part in Path(rel).parts:
        cur /= part
        require(not part.startswith(".") and not cur.is_symlink(), "Hidden, parent or symbolic path " + rel)
    require(cur.is_file(), "Missing input " + rel)
    return cur


def snapshot(folder, config, target):
    """Copy only ledger-declared inputs for the checked edition. No proof receipt is copied."""
    names = {"links.json", config["draft"], *config.get("artifacts", [])}
    draft, ledger = local(folder, config["draft"]), local(folder, "links.json")
    require(not draft.samefile(ledger), "Draft and ledger must be separate")
    for claim in config["claims"]:
        for ref in claim["evidence"]:
            evidence = local(folder, ref["path"])
            require(not evidence.samefile(draft) and not evidence.samefile(ledger), "Circular evidence")
            names.add(ref["path"])
        if claim["kind"] == "formal":
            require(claim["run_report"] == REPORT, "Formal claims must reference proofs.json")
        else:
            require(not {"formula", "theorem", "run_report"}.intersection(claim),
                    "Only formal claims may declare proofs")
    for rel in sorted(names):
        require(rel.casefold() != REPORT, "Proof receipt cannot support itself")
        src = local(folder, rel)
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with src.open("rb") as inp, dest.open("xb") as out:
            shutil.copyfileobj(inp, out)
    require(load(target / "links.json") == config, "Ledger changed while copying")


def command(args, cwd, out, key, runs):
    # Isolated cwd, no project initializers, no manuscript code, no inherited plugin paths.
    env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": str(cwd), "LANG": "en_US.UTF-8"}
    runs[key] = {"exit": None, "argv": [Path(a).name if Path(a).is_absolute() else str(a) for a in args]}
    with (out / (key + ".stdout")).open("xb") as stdout, (out / (key + ".stderr")).open("xb") as stderr:
        try:
            proc = subprocess.run(args, cwd=cwd, env=env, stdout=stdout, stderr=stderr, timeout=205)
            runs[key]["exit"] = proc.returncode
        except subprocess.TimeoutExpired:
            runs[key]["timeout_seconds"] = 205
            raise
        finally:
            for f, suffix in ((stdout, "stdout"), (stderr, "stderr")):
                runs[key][suffix] = digest(Path(f.name))
    return proc.returncode, (out / (key + ".stdout")).read_text(encoding="utf-8").strip()


def lean_checks(exe, cwd, out, runs, targets, status):
    binary = shutil.which(exe)
    if not binary:
        raise FileNotFoundError("Lean not found. Set LEAN_BIN or --lean")
    binary = str(Path(binary).absolute())
    status["status"] = "FAILED"
    rc, version = command([binary, "--version"], cwd, out, "lean-version", runs)
    require(rc == 0 and version.startswith("Lean (version 4."), "Lean 4 required")
    status.update(version=version, binary_sha256=digest(Path(binary)))
    rc, raw = command([binary, "--json", "Proof.lean"], cwd, out, "lean-proof", runs)
    require(rc == 0, "Lean rejected the proof. Read lean-proof.stdout")
    status["axioms"] = audit_lean([json.loads(line) for line in raw.splitlines()], targets)
    rc, raw = command([binary, "--json", "Reject.lean"], cwd, out, "lean-reject", runs)
    reject_lean(rc, [json.loads(line) for line in raw.splitlines()])
    status.update(status="CHECKED", negative_control="REJECTED_AS_EXPECTED")


def rocq_checks(vsix, cwd, out, runs, targets, status):
    binary = shutil.which("node")
    if not binary or not vsix or not Path(vsix).is_file():
        raise FileNotFoundError("Node or coq-lsp archive missing. Set ROCQ_VSIX or --rocq-vsix")
    binary = str(Path(binary).absolute())
    status["status"] = "FAILED"
    bundle = Path(vsix).read_bytes()
    require(hashlib.sha256(bundle).hexdigest() == PIN, "Unexpected coq-lsp VSIX SHA-256")
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        for member in archive.infolist():
            if member.filename.startswith("extension/wasm-bin/"):
                archive.extract(member, cwd)
    rc, version = command([binary, "--version"], cwd, out, "node-version", runs)
    require(rc == 0 and version.startswith("v"), "Node unavailable")
    status.update(node=version, vsix_sha256=PIN, node_sha256=digest(Path(binary)))
    cmd = [binary, WORKER, cwd / "extension/wasm-bin"]
    rc, raw = command(cmd + ["Proof.v"], cwd, out, "rocq-proof", runs)
    require(rc == 0, "Rocq worker failed. Read rocq-proof.stderr")
    result = json.loads(raw)
    status["version"] = result["version"]
    status["assumptions"] = audit_rocq(result, targets, len((cwd / "Proof.v").read_text().splitlines()))
    rc, raw = command(cmd + ["Reject.v"], cwd, out, "rocq-reject", runs)
    require(rc == 0, "Rocq control process failed")
    negative = json.loads(raw)
    require(negative["version"] == result["version"], "Rocq version changed")
    reject_rocq(negative)
    status.update(status="CHECKED", negative_control="REJECTED_AS_EXPECTED")


ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.TimeoutExpired,
          zipfile.BadZipFile, RecursionError)


def prove(entries, args, out, report, hashes):
    sources, targets = generate(entries)
    report["targets"] = targets
    report["negative_control_from"] = entries[0]["id"]
    tools = [HERE / n for n in ("arithmetic.py", "review.py", "rocq_worker.cjs")]
    tools.extend([Path(packet.__file__), Path(packet.__file__).with_name("check_demo.py")])
    report["tools"] = {p.name: digest(p) for p in tools}
    with tempfile.TemporaryDirectory() as temp:
        cwd = Path(temp)
        for name, text in sources.items():
            (out / name).write_text(text, encoding="utf-8")
            (cwd / name).write_text(text, encoding="utf-8")
        for key, fn, arg in (("lean", lean_checks, args.lean), ("rocq", rocq_checks, args.rocq_vsix)):
            state = report[key]
            try:
                fn(arg, cwd, out, report["commands"], targets, state)
            except ERRORS as error:
                state["error"] = str(error)
        require(all(report[k]["status"] == "CHECKED" for k in ("lean", "rocq")),
                "Dual proof incomplete. " + " ".join(report[k].get("error", "") for k in ("lean", "rocq")))
        for name, text in sources.items():
            require(all((base/name).read_bytes() == text.encode() for base in (cwd, out)),
                    "Proof source changed during check")
    return {"schema": "qarl-integer-v1", "scope": SCOPE, "status": "PROVED_FOR_SPEC",
            "inputs": hashes, "sources": {n: digest(out/n) for n in sources},
            "targets": targets, "tools": report["tools"], "lean": report["lean"], "rocq": report["rocq"],
            "negative_control_from": entries[0]["id"]}


def review(args, out, report):
    folder = args.folder.resolve(strict=True)
    cfg = load(local(folder, "links.json"))
    entries = [c for c in cfg["claims"] if c["kind"] == "formal"]
    require(all(isinstance(c["id"], str) and re.fullmatch(packet.ID, c["id"]) for c in cfg["claims"]),
            "Use a claim identifier such as C001")
    report["claims"] = [{"id": c["id"], "kind": c["kind"], "statement": c["statement"],
                         "limits": c["limits"], "evidence": c["evidence"],
                         **{k: c[k] for k in ("formula", "theorem", "url", "access", "checked") if k in c},
                         "formal": "NOT_RUN" if c["kind"] == "formal" else "OUT_OF_SCOPE"}
                        for c in cfg["claims"]]
    prior = folder / REPORT
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        snapshot(folder, cfg, stage)
        if entries:
            # The existing packet format requires a local file for each proof.
            # A private placeholder allows a structural preflight before any tool runs.
            save(stage/REPORT, {"status": "NOT_RUN"})
        else:
            require(not prior.exists(), "Unclaimed proof report. Check the ledger")
        hashes = packet.check(stage)["sha256"]
        hashes.pop(REPORT, None)
        report["inputs"] = hashes
        if args.verify:
            old = load(args.verify)
            expected = dict(old["sha256"])
            if entries:
                expected.pop(REPORT, None)
            require(expected == hashes, "Input digest mismatch against saved record")
        if entries:
            (stage/REPORT).unlink()
            proof = prove(entries, args, out, report, hashes)
            save(stage/REPORT, proof)
            if prior.is_symlink() or prior.exists():
                require(local(folder, REPORT).read_bytes() == (stage/REPORT).read_bytes(),
                        "Stale or inconsistent proofs.json. Preserve this edition and check a fresh source copy")
        seal = packet.check(stage)
        require(all(digest(local(folder, n)) == value and seal["sha256"][n] == value
                    for n, value in hashes.items()), "Source changed during review")
        if args.verify:
            require(old == seal, "Saved packet or proof receipt differs from replay")
        save(out/"claims.json", seal)
        if entries:
            shutil.copytree(stage, out/"packet")
            require(packet.check(out/"packet") == seal, "Saved packet mismatch")
            for c in report["claims"]:
                if c["kind"] == "formal":
                    c["formal"] = "PROVED_FOR_SPEC"
    return "PROVED_FOR_SPEC" if entries else "LINKS_ONLY"


def write_summary(out, report):
    """An editable handoff. Keep arbitrary manuscript text inside indented blocks."""
    lines = ["# 원고 검토 기록", "", "**" + report["status"] + "**", "",
             "이 기록은 문장의 과학적 타당성이나 논문의 게재 가능성을 판정하지 않는다.",
             "실행 명령과 진단 파일의 해시는 [실행 기록](review.json)에서 확인한다.", ""]
    if report["status"] == "LINKS_ONLY":
        lines += ["원고의 주장 번호와 근거 위치, 파일 해시를 확인했다. 증명기는 실행하지 않았다.", ""]
    if "error" in report:
        lines += ["오류가 해결될 때까지 이 실행을 근거로 쓰지 않는다.", "",
                  *["    " + s for s in report["error"].splitlines()], ""]
    for key in ("lean", "rocq"):
        state = report[key]
        lines += ["- " + key + "  " + state["status"] + "  " + state.get("negative_control", "")]
    if report["status"] == "PROVED_FOR_SPEC":
        lines += ["", "정수 명제와 전제 충족 사례만 확인했다. [Lean](Proof.lean)과 [Rocq](Proof.v)에서 지시하는 변수 v0, v1 등은 아래 변수 목록의 순서와 같다.",
                  "각 명제의 사례는 반대 주장을 반박한다. 첫 사례는 별도 파일에서도 거짓 비교를 시도했다."]
    for c in report.get("claims", []):
        lines += ["", "## " + str(c["id"]) + "  " + c["formal"], ""]
        for field in ("statement", "limits", "url", "access", "checked", "theorem", "formula", "evidence"):
            if field in c:
                lines += ["    " + field + "  " + json.dumps(c[field], ensure_ascii=False)]
        if c["formal"] == "PROVED_FOR_SPEC":
            name = c["theorem"]
            lines += ["    Lean  " + str(report["lean"]["axioms"][name]),
                      "    Rocq  " + report["rocq"]["assumptions"][name]]
    lines += ["", "## 사람이 판단할 항목", "",
              "- [ ] 원고와 수식의 전제, 단위, 양화 범위, 결론의 강도가 일치한다.",
              "- [ ] 원자료에서 수치와 오차를 다시 계산하고 문헌의 실제 지지 범위를 확인했다.",
              "- [ ] 표, 초록, 그림, 발표에서 조건과 한계를 동일하게 설명한다.",
              "- [ ] 검토자와 판본, 반론, 수정한 위치, 재검 결과와 남은 쟁점을 별도 기록했다."]
    (out/"review.md").write_text("\n".join(s.rstrip() for s in lines) + "\n", encoding="utf-8")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="Folder containing links.json")
    cli.add_argument("--out", type=Path, required=True, help="New private run directory")
    cli.add_argument("--verify", type=Path, help="Compare with an earlier claims.json as well")
    cli.add_argument("--lean", default=os.environ.get("LEAN_BIN", "lean"))
    cli.add_argument("--rocq-vsix", default=os.environ.get("ROCQ_VSIX"))
    args = cli.parse_args()
    out = args.out.absolute()
    out.mkdir(parents=True, exist_ok=False)
    report = {"status": "FAILED", "run": out.name, "commands": {}, "scope": SCOPE,
              "python": platform.python_version(), "platform": platform.system() + "-" + platform.machine(),
              "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "lean": {"status": "NOT_RUN"}, "rocq": {"status": "NOT_RUN"},
              "scientific_review": "REQUIRED", "manuscript_equivalence": "REQUIRED"}
    try:
        report["status"] = review(args, out, report)
    except ERRORS as error:
        report["error"] = str(error)
        for c in report.get("claims", []):
            if c["kind"] == "formal" and report["commands"]:
                c["formal"] = "NOT_ESTABLISHED"
    report["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save(out/"review.json", report)
    write_summary(out, report)
    print(report["status"], out/"review.json")
    print(report.get("error", SCOPE if report["status"] == "PROVED_FOR_SPEC" else
                     "Links and digests only. No proof engines ran. Scientific review required."))
    return int(report["status"] == "FAILED")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        sys.exit(main())
    except OSError as error:
        sys.exit(str(error))
