"""Check planned design values and proof metadata only. No dynamics are evaluated."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import json

rgrid = [F(1, 4), F(1, 2), F(3, 4)]
primary = [(r, t) for r in rgrid for t in [F(1, 2), 1, 2]]
controls = [(0, 1), (1, 1), (F(1, 2), 0)]
assert len(set(primary + controls)) == 12
for r, t in primary + controls:
    D, A, B = (1, r, 0), (1, 1, 0), (1, r, 1-r)
    for x in [A, B]:
        assert all(0 <= j <= 1 for j in x)
        assert sum(abs(u-v) for u, v in zip(D, x)) == 1-r
        assert sum(u != v for u, v in zip(D, x)) == int(r < 1)
proof = json.loads(Path("proof/proof.json").read_text())
assert proof["sha256"] == sha256(Path("fig1.pdf").read_bytes()).hexdigest()
assert proof["flags"] == [] and proof["image_objects"] == 0
assert abs(proof["page_mm"][0] - 160) < 0.01
for name, digest in proof["proofs"].items():
    assert sha256((Path("proof")/name).read_bytes()).hexdigest() == digest
print("Design arithmetic OK. 3 primary pairs, 27 planned evaluations + 9 controls.")
print("PDF and proof hashes verified. Dynamics NOT_RUN.")
