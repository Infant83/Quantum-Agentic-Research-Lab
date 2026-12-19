"""Square clearances for the static Fourier elephant. Angles in degrees, t in radians."""
import math
from pathlib import Path

import numpy as np

N = 8192
SIDE = 150.0
# Approximate support contacts in the tilted pose, in the order R,L,T,B.
CONTACTS = np.array([4789, 425, 6625, 864]) * (2*np.pi/N)


def curve(t):
    # Mayer, Khairy and Howard, Am. J. Phys. 78, 648 (2010), Table I.
    # Their two coordinate series (u,v) are plotted here as (v,-u).
    s, c = np.sin, np.cos
    u = 50*s(t) + 18*s(2*t) + 12*c(3*t) - 14*c(5*t)
    v = -60*c(t) - 30*s(t) + 8*s(2*t) - 10*s(3*t)
    return v - 1j*u


def sample(n):
    return curve(np.arange(n) * (2*np.pi/n))


def equal_span_angle():
    # Equate the horizontal projection of RL to the vertical projection of TB.
    R, L, T, B = curve(CONTACTS)
    a, b = R-L, T-B
    return math.degrees(math.atan2(a.real-b.imag, a.imag+b.real))


TILT = equal_span_angle()


def rotate(z, angle):
    return z * np.exp(1j*np.deg2rad(angle))


def spans(z, angle):
    p = rotate(z, angle)
    return np.ptp(p.real), np.ptp(p.imag)


def side(z, angle):
    return max(spans(z, angle))


def diameter(z):
    # Exhaust the unordered sample pairs with only linear temporary storage.
    d, i = max((np.max(np.abs(z[i+1:] - p)), i) for i, p in enumerate(z[:-1]))
    j = int(np.argmax(np.abs(z - z[i])))
    return d, i, j


def check_contacts(z):
    """Find the four candidate indices independently by bisection."""
    lo, hi = 6., 7.
    def difference(angle):
        w, h = spans(z, angle)
        return w-h
    assert 1.095 < difference(lo) < 1.105 and -1.005 < difference(hi) < -.995
    for _ in range(40):
        mid = (lo+hi)/2
        if difference(mid) > 0:
            lo = mid
        else:
            hi = mid
    p = rotate(z, (lo+hi)/2)
    idx = [p.real.argmax(), p.real.argmin(), p.imag.argmax(), p.imag.argmin()]
    assert np.max(np.abs(z[idx] - curve(CONTACTS))) < 1e-9
    assert abs(difference(TILT)) < 1e-10 and abs(TILT - mid) < 1e-10
    return idx, difference(6), difference(7)


def lower_bounds():
    # A signed projected chord with two positive endpoint values stays
    # above the smaller one over any angular interval shorter than pi.
    R, L, T, B = curve(CONTACTS)
    for chord, start, stop, axis in [(R-L, -45, TILT, 'real'),
                                     (T-B, TILT, 40, 'imag'),
                                     (R-B, 40, 45, 'imag')]:
        values = getattr(rotate(chord, np.array([start, stop])), axis)
        assert 0 < stop-start < 180 and min(values) > 0
        yield tuple(values)


def calculate():
    z = sample(N)
    # Componentwise absolute bounds on the second derivative.
    bound = math.hypot(60+30+8*4+10*9, 50+18*4+12*9+14*25)
    assert bound < 618
    error = 618 * math.pi**2 / N**2
    contacts, f6, f7 = check_contacts(z)
    rows = list(lower_bounds())
    lower = min(min(row) for row in rows)
    upper = side(z, TILT) + error
    d, i, j = diameter(z)
    w, h = spans(z, 0)
    dots = side(sample(11), 0)
    # Every 11-point sample is inside the centered cabinet. Only the tip escapes.
    points = sample(11)
    offset = (min(points.real)+max(points.real)+1j*(min(points.imag)+max(points.imag)))/2
    shifted = z-offset
    assert shifted.real.max() > SIDE/2 and shifted.real.min() > -SIDE/2
    assert abs(shifted.imag).max()+error < SIDE/2
    assert lower <= side(z, TILT)+1e-10 and abs(lower-side(z,TILT)) < 1e-10
    # Check decisions and the rounded values in the paper.
    assert 146.4265 < lower < upper < 146.4267
    assert 171.6914 < d < d+error < 171.6916
    assert 154.515 < w < w+error < 154.525 and 144.285 < h < h+error < 144.295
    assert 147.215 < dots < 147.225 and dots < SIDE < w
    assert upper < SIDE < d
    assert abs(side(z, TILT+180)-side(z, TILT)) < 1e-10
    assert (i, j) == (756, 4844)
    result = [
        f"uniform_samples {N}",
        f"span_error_bound {error:.10f}",
        f"upright_width_height {w:.8f} {h:.8f}",
        f"eleven_points_side {dots:.8f}",
        "support_indices " + " ".join(map(str, contacts)),
        f"span_differences_at_6_7 {f6:.8f} {f7:.8f}",
        f"tilt_deg {TILT:.8f}",
        f"tilted_width_height {spans(z,TILT)[0]:.8f} {spans(z,TILT)[1]:.8f}",
    ]
    result.extend(f"{name} {a:.8f} {b:.8f}" for name,(a,b) in zip(("RL","TB","RB"),rows))
    result.extend([f"fit_bracket {lower:.8f} {upper:.8f}",
                   f"diameter_pair {i} {j}",
                   f"turn_bracket {d:.8f} {d+error:.8f}"])
    return "\n".join(result) + "\n"


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Compare with saved results")
    opts = cli.parse_args()
    output = calculate()
    print(output, end="")
    if opts.check and output != Path(__file__).with_name("results.txt").read_text(encoding="utf-8"):
        raise SystemExit("Numerical replay differs from results.txt")
