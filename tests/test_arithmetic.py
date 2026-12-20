"""Check formula generation and diagnostic policy offline. No prover runs here."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

spec = spec_from_file_location("arithmetic", Path(__file__).resolve().parents[1] /
                               "skills/paper-workflow/scripts/arithmetic.py")
arith = module_from_spec(spec)
spec.loader.exec_module(arith)


def claim(**changes):
    formula = dict(variables=["x", "y"], assume=["x + -2 <= y", "y = -3"],
                   claim="x < 0", witness={"x": -1, "y": -3}, counterclaim="x < -1")
    return dict(id="C021", theorem="qarl_offset", formula={**formula, **changes})


def diagnostic(line, column, severity, message):
    return dict(line=line, character=column, severity=severity, message=message)


def worker(events):
    return dict(completed=True, version={"coq": "9.1.0", "coq_lsp": "0.2.4"}, diagnostics=events)


class ArithmeticTests(unittest.TestCase):
    def test_signed_arithmetic_and_coverage(self):
        other = claim(variables=["z"], assume=["z = -2"], claim="z + z = -4",
                      witness={"z": -2}, counterclaim="0 <= z")
        other.update(id="C034", theorem="qarl_double")
        source, targets = arith.generate([claim(), other])
        self.assertIn("(v0 v1 : Int) : (v0 + (-2 : Int) ≤ v1) → (v1 = (-3 : Int)) → (v0 < (0 : Int))",
                      source["Proof.lean"])
        self.assertIn("(v0 v1 : Z) : (v0 + (-2) <= v1) -> (v1 = (-3)) -> (v0 < (0))", source["Proof.v"])
        self.assertIn("¬ ((-1 : Int) < (-1 : Int))", source["Proof.lean"])
        self.assertIn("~ ((-1) < (-1))", source["Proof.v"])
        self.assertIn("qarl_false : ((-1 : Int) < (-1 : Int))", source["Reject.lean"])
        self.assertIn("qarl_false : ((-1) < (-1))", source["Reject.v"])
        self.assertEqual(len(targets), 4)
        for entry in (claim(), other):
            for name in (entry["theorem"], "witness_" + entry["theorem"]):
                pos = targets[name]
                self.assertEqual(pos["id"], entry["id"])
                self.assertEqual(source["Proof.lean"].splitlines()[pos["lean"] - 1], "#print axioms " + name)
                lines = source["Proof.v"].splitlines()
                self.assertEqual(lines[pos["rocq"] - 1], "Print Assumptions " + name + ".")
                self.assertEqual(lines[pos["rocq"] - 2][pos["qed"]:], "Qed.")

    def test_rejects_malformed_source_and_injected_commands(self):
        for bad in ("x < y < 0", "x <= 0.3", "x = x. Admitted.", "x < 0\n#eval 42",
                    "x + = 1", "x < unknown", "x <= 1000000000000", "x = 00", True):
            with self.subTest(clause=bad), self.assertRaises(ValueError):
                arith.generate([claim(claim=bad)])
        for entries in ([], [claim(), dict(claim(), id="C022")], [claim(extra=1)],
                        [dict(claim(), theorem="qarl_x\naxiom bogus : False")],
                        [claim(variables=["x", "x"])], [claim(variables=["x", "y. Qed."])]):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                arith.generate(entries)

    def test_nonvacuity_and_false_control_must_share_the_witness(self):
        for bad in (claim(assume=["x = y", "x < y"]), claim(claim="0 <= x"),
                    claim(counterclaim="x < 1"), claim(witness={"x": -1}),
                    claim(assume=["x < y", "y = 0"], witness={"x": -1, "y": False}),
                    claim(witness={"x": -1, "y": -3.0}),
                    claim(variables=["x", "y", "z"], witness={"x": -1, "y": -3, "z": 1})):
            with self.subTest(formula=bad["formula"]), self.assertRaises(ValueError):
                arith.generate([bad])

    def test_lean_requires_exact_targets_locations_and_allowed_axioms(self):
        _, targets = arith.generate([claim()])
        first = dict(fileName="Proof.lean", severity="information", pos={"line": 4, "column": 0},
                     data="'qarl_offset' depends on axioms: [propext, Classical.choice, Quot.sound]")
        last = dict(first, pos={"line": 7, "column": 0},
                    data="'witness_qarl_offset' does not depend on any axioms")
        self.assertEqual(arith.audit_lean([first, last], targets),
                         {"qarl_offset": ["propext", "Classical.choice", "Quot.sound"],
                          "witness_qarl_offset": []})
        for bad in ("sorryAx", "hiddenAssumption", "unsafe._native.native_decide.ax_1"):
            with self.subTest(axiom=bad), self.assertRaises(ValueError):
                arith.audit_lean([dict(first, data=first["data"].replace("propext", bad)), last], targets)
        for events in ([last], [first, first, last], [dict(first, pos=last["pos"]), last],
                       [dict(first, fileName="Reject.lean"), last], [dict(first, severity="warning"), last]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                arith.audit_lean(events, targets)

    def test_rocq_requires_each_qed_and_closed_context_through_end(self):
        source, targets = arith.generate([claim()])
        end = len(source["Proof.v"].splitlines())
        closed = "Closed under the global context"
        logs = [diagnostic(4, 20, 4, "qarl_offset is defined"), diagnostic(5, 0, 3, closed),
                diagnostic(7, 26, 4, "witness_qarl_offset is defined"), diagnostic(8, 0, 3, closed),
                diagnostic(end, 0, 4, "Module QarlCompletion is defined")]
        self.assertEqual(arith.audit_rocq(worker(logs), targets, end), dict.fromkeys(targets, closed))
        admitted = [diagnostic(4, 0, 4, "qarl_offset is declared"),
                    diagnostic(5, 0, 3, "Axioms:\nqarl_offset : False"), *logs[2:]]
        for events in (admitted, logs[1:], logs[:-1], [logs[0], *logs[2:]], [*logs, logs[1]],
                       [*logs, diagnostic(3, 0, 4, "Axioms: untrusted")],
                       [*logs, diagnostic(4, 0, 2, "warning")], [*logs, diagnostic(3, 0, 1, "error")]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                arith.audit_rocq(worker(events), targets, end)
        for report in (dict(worker(logs), completed=False), dict(worker(logs), version={"coq": "8.20"})):
            with self.subTest(report=report), self.assertRaises(ValueError):
                arith.audit_rocq(report, targets, end)

    def test_only_expected_diagnostics_count_as_rejection(self):
        lean = dict(fileName="Reject.lean", pos={"line": 3, "column": 2}, severity="error",
                    data="tactic 'decide' proved that the proposition\n  -1 < -1\nis false")
        arith.reject_lean(1, [lean])
        for code, events in ((0, [lean]), (1, []), (1, [dict(lean, data="syntax error")]),
                             (1, [dict(lean, pos={"line": 2, "column": 0})]), (1, [lean, lean])):
            with self.subTest(code=code, events=events), self.assertRaises(ValueError):
                arith.reject_lean(code, events)
        fail = diagnostic(4, 15, 1, "Tactic failure: Cannot find witness.")
        qed = diagnostic(4, 20, 1, "(in proof qarl_false): Attempt to save an incomplete proof")
        arith.reject_rocq(worker([fail, qed]))
        for events in ([], [qed], [fail], [dict(fail, message="Syntax error"), qed],
                       [fail, dict(qed, character=15)], [fail, qed, diagnostic(4, 0, 2, "warning")]):
            with self.subTest(events=events), self.assertRaises(ValueError):
                arith.reject_rocq(worker(events))
