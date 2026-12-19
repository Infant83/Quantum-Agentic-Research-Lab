"""Check local manuscript links and hash explicitly referenced files. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "paper-workflow-local-v1"
ID = r"C[0-9]{3,}"
KINDS = {"plan", "source", "record", "derivation", "illustration", "formal"}


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def check(folder):
    files = {}
    def load(name, text=True):
        ensure(nonblank(name) and not Path(name).is_absolute(), "Expected a relative path")
        parts = Path(name).parts
        ensure(parts and not any(p.startswith(".") for p in parts), "Hidden or parent path")
        path = folder
        for part in parts:
            path = path / part
            ensure(not path.is_symlink(), "Symbolic link in " + name)
        ensure(path.is_file(), "Missing file " + name)
        data = path.read_bytes()
        ensure(len(data) > 0, "Empty file " + name)
        digest = hashlib.sha256(data).hexdigest()
        ensure(files.setdefault(name, digest) == digest, "File changed during check")
        return data.decode("utf-8") if text else None
    cfg = json.loads(load("links.json"))
    ensure(cfg.get("schema") == SCHEMA, "Use the portable links.json schema only")
    draft = load(cfg["draft"])
    reserved = (folder / cfg["draft"], folder / "links.json")
    ensure(not reserved[0].samefile(reserved[1]), "The draft must be separate from links.json")

    def evidence_text(name):
        text = load(name)
        ensure(not any((folder / name).samefile(p) for p in reserved), "Circular evidence: " + name)
        return text

    items = cfg["claims"]
    ensure(isinstance(items, list) and items, "No claims")
    known = set()
    for entry in items:
        cid = entry["id"]
        ensure(nonblank(cid) and re.fullmatch(ID, cid) and cid not in known, "Invalid or repeated claim ID")
        known.add(cid)
        kind = entry["kind"]
        ensure(kind in KINDS and nonblank(entry["statement"]) and nonblank(entry["limits"]),
               f"Check kind, statement and limits of {cid}")
        if kind == "source":
            ensure(all(nonblank(entry.get(k)) for k in ("url","checked","access")), f"Source details for {cid}")
        if kind == "formal":
            ensure(nonblank(entry.get("theorem")) and nonblank(entry.get("run_report")), f"Proof metadata for {cid}")
            evidence_text(entry["run_report"])
        evidence = entry["evidence"]
        ensure(isinstance(evidence,list) and (evidence or kind=="plan"), f"Missing support for {cid}")
        for ref in evidence:
            anchor = ref["anchor"]
            body = evidence_text(ref["path"])
            whole = ref.get("whole_line", False)
            ensure(isinstance(whole, bool), f"Use a boolean for whole_line in {cid}")
            ensure(nonblank(anchor) and (anchor in body.splitlines() if whole else anchor in body),
                   f"Anchor mismatch for {cid}")
    used = set()
    for group in re.findall(r"\{\s*(C\d[^{}]*)\}", draft):
        for item in group.split(","):
            ensure(re.fullmatch(ID,item.strip()), "Malformed claim tag " + group)
            used.add(item.strip())
    ensure(used==known, f"Unmatched IDs {sorted(used ^ known)}")
    artifacts = cfg.get("artifacts", [])
    ensure(isinstance(artifacts, list) and all(map(nonblank, artifacts)), "Expected artifact paths")
    for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", draft):
        ref_path = (Path(cfg["draft"]).parent / target).as_posix()
        ensure(ref_path in artifacts, "Unlisted inline image: " + target)
    for name in artifacts:
        load(name,text=False)
    return dict(schema=SCHEMA, claims=sorted(known), sha256=files,
                scope="Local links and content digests only. Scientific and editorial review required.")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder",type=Path,help="Project-local folder with links.json")
    options=cli.add_mutually_exclusive_group()
    options.add_argument("--seal",type=Path,help="Write a new hash record without copying the inputs")
    options.add_argument("--verify",type=Path,help="Compare current files against an existing record")
    a=cli.parse_args()
    record=check(a.folder.resolve(strict=True))
    if a.seal:
        with a.seal.open("x",encoding="utf-8") as f:
            json.dump(record,f,ensure_ascii=False,indent=2,sort_keys=True)
            f.write("\n")
    if a.verify:
        expected=json.loads(a.verify.read_text(encoding="utf-8"))
        ensure(expected==record,"Current inputs or ledger differ from saved record")
    print(f"{len(record['claims'])} tagged claims, {len(record['sha256'])} files. {record['scope']}")


if __name__=="__main__":
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:
        sys.exit(f"Check failed: {e}")
