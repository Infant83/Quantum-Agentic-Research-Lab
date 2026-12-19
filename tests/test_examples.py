"""Check pedagogical inputs without running a research simulation or proof engine."""
import csv
import hashlib
from itertools import product
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "skills/paper-workflow"
DEMO = WORK / "assets/demo"


class ExampleTests(unittest.TestCase):
    def test_shared_population(self):
        with (DEMO / "tables.csv").open(encoding="utf-8", newline="") as stream:
            examples = {row[0]: tuple(map(int, row[1:])) for row in list(csv.reader(stream))[1:]}
        possible = [(j, a, b, d) for j, a, b, d in product(range(11), repeat=4)
                    if j + a + b + d == 10 and j+a >= 9 and j+b >= 8]
        self.assertEqual(min(j for j, *_ in possible), 7)
        self.assertEqual({j for j, a, b, d in possible if j+a == 9 and j+b == 8}, {7, 8})
        self.assertIn(examples["I"], possible)
        self.assertIn(examples["II"], possible)
        self.assertNotIn(examples["III"], possible)
        self.assertEqual(examples["III"], (6, 3, 1, 0))

    def test_proof_sources_match_example_report(self):
        report = json.loads((ROOT / "examples/example-proof.json").read_text(encoding="utf-8"))
        files = (DEMO / "Joint.lean", DEMO / "Joint.v", WORK / "scripts/rocq_demo.cjs",
                 WORK / "scripts/check_demo.py")
        self.assertEqual(report["inputs"], {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
