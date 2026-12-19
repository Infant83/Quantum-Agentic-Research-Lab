"""Test manuscript preflight and evidence boundaries without calling a prover."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/elephant-check"
ORIGINAL = ROOT / "examples/elephant"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "input"
        shutil.copytree(EXAMPLE, self.source)
        self.ledger = self.source / "links.json"

    def check(self, success=False, source=None, name="run", seal=None):
        folder = self.root / name
        cmd = [sys.executable, "-B", ROOT / "tools/review.py", source or self.source,
               "--out", folder, "--lean", self.root / "missing-lean",
               "--rocq-vsix", self.root / "missing-vsix"]
        if seal:
            cmd.extend(["--verify", seal])
        run = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0 if success else 1, run.stdout + run.stderr)
        self.assertNotIn("Traceback", run.stderr)
        return folder

    def test_rounded_inputs_and_implications_match_published_rows(self):
        rows = (self.source / "bounds.txt").read_text().splitlines()
        original = (ORIGINAL / "results.txt").read_text().splitlines()
        self.assertEqual(rows[1:3], [r for r in original if r.startswith(("fit_bracket ", "turn_bracket "))])
        upper = int((Decimal(rows[1].split()[2])*100).to_integral_value(rounding=ROUND_CEILING))
        lower = int((Decimal(rows[2].split()[1])*100).to_integral_value(rounding=ROUND_FLOOR))
        self.assertEqual(rows[4:], [f"fit_upper {upper}", f"turn_lower {lower}",
                                   "cabinet 15000", "larger_cabinet 16000"])
        _, fit, turn = read(self.ledger)["claims"]
        margin = (15000 - upper) // 2
        self.assertEqual(fit["formula"], dict(
            variables=["gap"], assume=["0 <= gap", f"gap + {upper} + gap <= 15000"],
            claim=f"gap <= {margin}", witness={"gap": margin}, counterclaim=f"gap <= {margin-1}"))
        deficit = lower - 16000
        self.assertEqual(turn["formula"], dict(
            variables=["required", "cabinet"], assume=[f"{lower} <= required", "cabinet = 16000"],
            claim=f"cabinet + {deficit} <= required", witness={"required": lower, "cabinet": 16000},
            counterclaim=f"cabinet + {deficit+1} <= required"))
        self.assertEqual((margin, deficit), (178, 1169))

    def test_link_check_has_no_proof_and_does_not_overwrite(self):
        folder = self.check(True, ORIGINAL, seal=ORIGINAL / "claims.json")
        report = read(folder / "review.json")
        self.assertEqual(report["status"], "LINKS_ONLY")
        self.assertEqual(report["commands"], {})
        self.assertEqual(report["scientific_review"], "REQUIRED")
        self.assertEqual(read(folder / "claims.json"), read(ORIGINAL / "claims.json"))
        self.assertIn("LINKS_ONLY", (folder / "review.md").read_text(encoding="utf-8"))
        self.check()
        self.assertEqual(read(folder / "review.json"), report)

    def test_receipt_alone_cannot_replace_missing_provers(self):
        (self.source / "proofs.json").write_text('{"status":"PROVED_FOR_SPEC"}')
        folder = self.check()
        report = read(folder / "review.json")
        self.assertEqual(report["status"], "FAILED")
        self.assertEqual([report[k]["status"] for k in ("lean", "rocq")], ["NOT_RUN"] * 2)
        self.assertTrue((folder / "Proof.lean").exists() and (folder / "Proof.v").exists())
        self.assertFalse((folder / "claims.json").exists() or (folder / "packet").exists())
        self.assertTrue(all(c["formal"] != "PROVED_FOR_SPEC" for c in report["claims"]))

    def test_stale_manuscript_seal_prevents_replay(self):
        cfg = read(self.ledger)
        for entry in cfg["claims"][1:]:
            entry["kind"] = "derivation"
            for key in ("run_report", "theorem", "formula"):
                del entry[key]
        self.ledger.write_text(json.dumps(cfg))
        saved = self.check(True, name="first") / "claims.json"
        with (self.source / "paper.md").open("a") as f:
            f.write("\nA revised conclusion.\n")
        folder = self.check(seal=saved)
        self.assertIn("digest mismatch", read(folder / "review.json")["error"])
        self.assertFalse((folder / "Proof.lean").exists())

    def test_bad_witness_or_duplicate_key_blocks_generation(self):
        cfg = read(self.ledger)
        cfg["claims"][1]["formula"]["witness"]["gap"] = 177
        self.ledger.write_text(json.dumps(cfg))
        folder = self.check()
        self.assertIn("counterclaim", read(folder / "review.json")["error"])
        self.assertFalse((folder / "Proof.v").exists())
        self.ledger.write_text('{"claims": [], "claims": []}')
        self.assertIn("Duplicate JSON key", read(self.check(name="dup") / "review.json")["error"])

    def test_circular_evidence_and_links_are_rejected(self):
        src = self.source / "bounds.txt"
        src.unlink()
        os.link(self.source / "paper.md", src)
        self.assertIn("Circular evidence", read(self.check() / "review.json")["error"])
        src.unlink()
        src.symlink_to(EXAMPLE / "bounds.txt")
        self.assertIn("symbolic", read(self.check(name="symlink") / "review.json")["error"])
