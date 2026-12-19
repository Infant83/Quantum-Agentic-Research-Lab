"""Check the paper without requiring Matplotlib, NumPy or a TeX installation."""
import math
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/elephant"


class ElephantTests(unittest.TestCase):
    def test_claim_packet(self):
        subprocess.run([sys.executable, ROOT / "skills/paper-workflow/scripts/packet.py",
                        EXAMPLE, "--verify", EXAMPLE / "claims.json"], check=True)

    def test_door_and_turn(self):
        # Independent scalar form, with real and imaginary parts read from Table I.
        def point(i, n):
            t = math.tau*i/n
            s, c = math.sin, math.cos
            return complex(-60*c(t)-30*s(t)+8*s(2*t)-10*s(3*t),
                           -50*s(t)-18*s(2*t)-12*c(3*t)+14*c(5*t))

        values = {row.split()[0]: list(map(float, row.split()[1:]))
                  for row in (EXAMPLE / "results.txt").read_text().splitlines()}
        dots = [point(i, 11) for i in range(11)]
        width = max(z.real for z in dots)-min(z.real for z in dots)
        self.assertAlmostEqual(width, values["eleven_points_side"][0])
        self.assertLess(width, 150)
        n = int(values["uniform_samples"][0])
        outline = [point(i, n) for i in range(n)]
        self.assertGreater(max(z.real for z in outline)-min(z.real for z in outline), 150)
        i, j = map(int, values["diameter_pair"])
        self.assertAlmostEqual(abs(outline[i]-outline[j]), values["turn_bracket"][0])
        self.assertGreater(abs(outline[i]-outline[j]), 150)
        a = math.radians(values["tilt_deg"][0])
        tilted = [z*complex(math.cos(a), math.sin(a)) for z in outline]
        span = max(max(v)-min(v) for v in ([z.real for z in tilted], [z.imag for z in tilted]))
        self.assertAlmostEqual(span, values["fit_bracket"][0])
        self.assertLess(span + 618*(math.pi/n)**2, 150)
