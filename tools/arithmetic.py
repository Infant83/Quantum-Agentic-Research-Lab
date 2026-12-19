"""Compile a small, shared integer specification. Never evaluate manuscript code."""
import operator
import re

COMPARE = {"<=": operator.le, "<": operator.lt, "=": operator.eq}
ROCQ_HEADER = ["From Stdlib Require Import Lia ZArith.BinInt.", "Open Scope Z_scope."]
AXIOMS = {"propext", "Quot.sound", "Classical.choice"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parse(text, variables):
    """Both sides are sums of signed decimal constants and declared variables."""
    require(isinstance(text, str) and 0 < len(text) <= 512, "Expected a short integer comparison")
    parts = re.split(r"(<=|<|=)", text)
    require(len(parts) == 3, "Use one comparison per clause")

    def terms(side):
        result = []
        for term in side.split("+"):
            term = term.strip()
            if term in variables:
                result.append(term)
            else:
                require(re.fullmatch(r"-?(?:0|[1-9][0-9]{0,11})", term), "Unknown term " + term)
                result.append(int(term))
        return result
    return terms(parts[0]), parts[1], terms(parts[2])


def holds(clause, witness):
    def total(side):
        return sum(x if type(x) is int else witness[x] for x in side)
    left, sign, right = clause
    return COMPARE[sign](total(left), total(right))


def expression(clause, bindings, lean):
    def side(terms):
        values = [bindings[t] if isinstance(t, str) else t for t in terms]
        return " + ".join(("(" + str(v) + " : Int)" if lean else "(" + str(v) + ")")
                          if type(v) is int else v for v in values)
    left, sign, right = clause
    op = "≤" if lean and sign == "<=" else sign
    return "(" + side(left) + " " + op + " " + side(right) + ")"


def contract(entry):
    name, spec = entry["theorem"], entry["formula"]
    require(isinstance(name, str) and re.fullmatch(r"qarl_[a-z][a-z0-9_]{0,47}", name),
            "Use qarl_ followed by an ASCII theorem name")
    require(isinstance(spec, dict) and set(spec) == {"variables", "assume", "claim", "witness", "counterclaim"},
            "Check formula keys")
    variables, witness = spec["variables"], spec["witness"]
    require(isinstance(variables, list) and 0 < len(variables) <= 32 and
            all(isinstance(v, str) and re.fullmatch("[a-z][a-z0-9_]{0,31}", v) for v in variables)
            and len(set(variables)) == len(variables), "Invalid or duplicate variable")
    require(isinstance(witness, dict) and set(witness) == set(variables) and
            all(type(x) is int and abs(x) < 10**12 for x in witness.values()), "Invalid integer witness")
    require(isinstance(spec["assume"], list) and len(spec["assume"]) <= 32, "Expected a list of premises")
    clauses = [parse(text, variables) for text in [*spec["assume"], spec["claim"], spec["counterclaim"]]]
    used = {term for a, _, b in clauses[:-1] for term in a + b if isinstance(term, str)}
    require(used == set(variables), "Unused variables in " + name)
    require(all(holds(c, witness) for c in clauses[:-1]), "Witness violates premises or claim of " + name)
    require(not holds(clauses[-1], witness), "Witness must disprove the counterclaim of " + name)
    return name, {v: "v" + str(i) for i, v in enumerate(variables)}, clauses, witness


def generate(entries):
    """Generate one universal theorem and one checked witness per manuscript ID."""
    lean, rocq = ["import Std"], ROCQ_HEADER.copy()
    line_map = {}
    require(0 < len(entries) <= 64, "Expected 1 to 64 formal claims")
    require(len({e["id"] for e in entries}) == len(entries), "Duplicate formal claim ID")
    for i, entry in enumerate(entries):
        name, variables, clauses, witness = contract(entry)
        require(name not in line_map, "Repeated theorem " + name)
        for concrete in (False, True):
            target = "witness_" + name if concrete else name
            for use_lean, lines in ((True, lean), (False, rocq)):
                bindings = witness if concrete else variables
                tests = [expression(c, bindings, use_lean) for c in clauses]
                false_test = tests.pop()
                if concrete:
                    tests.append(("¬ " if use_lean else "~ ") + false_test)
                    binder = ""
                    join = " ∧ " if use_lean else " /\\ "
                    if i == 0:
                        if use_lean:
                            bad_l = ["import Std", "theorem qarl_false : " + false_test + " := by", "  decide"]
                        else:
                            bad_v = ROCQ_HEADER + ["Theorem qarl_false : " + false_test + ".", "Proof. intros. lia. Qed."]
                else:
                    binder = " (" + " ".join(variables.values()) + (" : Int)" if use_lean else " : Z)")
                    join = " → " if use_lean else " -> "
                statement = target + binder + " : " + join.join(tests)
                record = line_map.setdefault(target, {"id": entry["id"]})
                if use_lean:
                    lean.extend(["theorem " + statement + " := by", "  decide" if concrete else "  omega",
                                 "#print axioms " + target])
                    record["lean"] = len(lean)
                else:
                    proof = "Proof. repeat split; lia. Qed." if concrete else "Proof. intros. lia. Qed."
                    rocq.extend(["Theorem " + statement + ".", proof, "Print Assumptions " + target + "."])
                    record.update(rocq=len(rocq), qed=proof.index("Qed."))
    rocq.extend(["Module QarlCompletion.", "End QarlCompletion."])
    sources = {"Proof.lean": lean, "Proof.v": rocq, "Reject.lean": bad_l, "Reject.v": bad_v}
    return {name: "\n".join(lines) + "\n" for name, lines in sources.items()}, line_map


def audit_lean(messages, targets):
    """Require exactly the requested #print axioms messages and no warnings."""
    require(targets, "No Lean targets")
    result = {}
    for d in messages:
        require(d["severity"] == "information" and d["fileName"] == "Proof.lean" and d["pos"]["column"] == 0,
                "Unexpected Lean diagnostic " + d["data"][:400])
        m = re.fullmatch(r"'(\w+)' (?:does not depend on any axioms|depends on axioms: \[([^\]]+)\])", d["data"])
        require(m and m[1] in targets and m[1] not in result and d["pos"]["line"] == targets[m[1]]["lean"],
                "Missing, misplaced or unexpected Lean audit")
        axioms = m[2].split(", ") if m[2] else []
        require(set(axioms) <= AXIOMS, "Unapproved Lean axiom in " + d["data"])
        result[m[1]] = axioms
    require(result.keys() == targets.keys(), "Incomplete Lean proof coverage")
    return result


def rocq_events(data):
    require(data["completed"] is True and data["version"]["coq"] == "9.1.0" and
            data["version"]["coq_lsp"] == "0.2.4", "Unsupported or incomplete Rocq worker")
    return [(d["line"], d["character"], d["severity"], d["message"]) for d in data["diagnostics"]]


def audit_rocq(data, targets, end_line):
    require(targets, "No Rocq targets")
    events = rocq_events(data)
    for line, col, severity, msg in events:
        require(severity in (3, 4) and not msg.strip().startswith("Axioms:"),
                f"Rocq line {line} {msg[:400]}")
    closed = "Closed under the global context"
    require(sorted(e for e in events if e[2] == 3) ==
            sorted((p["rocq"], 0, 3, closed) for p in targets.values()), "Incomplete Rocq assumption reports")
    for target, at in targets.items():
        require((at["rocq"] - 1, at["qed"], 4, target + " is defined") in events, "Missing Qed for " + target)
    require((end_line, 0, 4, "Module QarlCompletion is defined") in events, "Unfinished Rocq source")
    return {name: closed for name in targets}


def reject_lean(code, messages):
    require(code == 1 and len(messages) == 1 and messages[0]["fileName"] == "Reject.lean" and
            messages[0]["severity"] == "error" and messages[0]["pos"] == {"line": 3, "column": 2} and
            messages[0]["data"].startswith("tactic 'decide' proved that the proposition") and
            messages[0]["data"].endswith("is false"), "Bad Lean control, inspect diagnostics")


def reject_rocq(data):
    issues = [e for e in rocq_events(data) if e[2] <= 2]
    require(len(issues) == 2 and issues[0][:3] == (4, 15, 1) and
            " ".join(issues[0][3].split()) == "Tactic failure: Cannot find witness." and
            issues[1][:3] == (4, 20, 1) and
            issues[1][3].strip().startswith("(in proof qarl_false): Attempt to save an incomplete proof"),
            "Bad Rocq control, inspect diagnostics")
