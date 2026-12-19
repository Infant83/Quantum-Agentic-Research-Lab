"""Render final-size color and grayscale checks. Needs Python 3.9+ and Poppler."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


def tool(name, directory):
    if directory is not None:
        path = directory.expanduser().resolve() / name
        return str(path) if path.is_file() and os.access(path, os.X_OK) else None
    path = shutil.which(name)
    if path:
        return path
    # The Codex desktop runtime may put only the pdfinfo/pdftoppm shims on PATH.
    shim = shutil.which("pdftoppm")
    if shim:
        place = Path(shim).resolve().parent
        if place.name == "override" and place.parent.name == "bin":
            candidate = place.parent.parent / "native/poppler/poppler/bin" / name
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
    return None


def run(*args):
    r = subprocess.run(args, capture_output=True, text=True, errors="replace",
                       timeout=120, env={**os.environ, "LC_ALL": "C"})
    if r.returncode:
        raise ValueError(f"{Path(args[0]).name} stopped: {r.stderr.strip()[:300]}")
    return r.stdout


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf", type=Path)
    cli.add_argument("--out", type=Path, required=True, help="New directory for the proof")
    cli.add_argument("--page", type=int, default=1, help="One-based page")
    cli.add_argument("--width-mm", type=float, help="Target width of this page at insertion")
    cli.add_argument("--dpi", type=int, default=200)
    cli.add_argument("--vector-only", action="store_true", help="Flag image objects in line art")
    cli.add_argument("--poppler-bin", type=Path)
    a = cli.parse_args()
    doc = a.pdf.expanduser().resolve()
    out = a.out.expanduser().resolve()
    if not doc.is_file() or a.page < 1 or a.dpi < 1 or out.exists():
        cli.error("Use an existing PDF, a positive page and dpi, and a new output folder.")
    names = ("pdfinfo", "pdftoppm", "pdffonts", "pdfimages")
    bins = {k: tool(k, a.poppler_bin) for k in names}
    if not all(bins.values()):
        cli.error("Missing Poppler tools: " + ", ".join(k for k in names if not bins[k]))
    flags = ["-f", str(a.page), "-l", str(a.page)]
    info = run(bins["pdfinfo"], *flags, "-box", doc)
    dims = re.search(r"^Page\s+(?:\d+\s+)?size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
    rot = re.search(r"^Page\s+(?:\d+\s+)?rot:\s+(-?\d+)", info, re.M)
    if not dims or not rot:
        cli.error("Could not read page geometry.")
    w, h = [float(d) * 25.4 / 72 for d in dims.groups()]
    if int(rot[1]) % 180:
        w, h = h, w
    target = w if a.width_mm is None else a.width_mm
    if not math.isfinite(target) or min(target, w, h) <= 0:
        cli.error("Expected a finite positive page size.")
    scale = target / w
    if max(w, h) * scale * a.dpi / 25.4 > 12000:
        cli.error("Use a lower preview resolution.")
    font_rows = run(bins["pdffonts"], *flags, doc).splitlines()[2:]
    image_rows = run(bins["pdfimages"], *flags, "-list", doc).splitlines()[2:]
    alerts = []
    if not font_rows:
        alerts.append("No font objects detected. Inspect outlined or rasterized labels.")
    if any("Type 3" in row for row in font_rows):
        alerts.append("Type 3 font detected. Check the venue's font policy.")
    if any(len(row.split()) < 5 or row.split()[-5] != "yes" for row in font_rows):
        alerts.append("A font is unembedded or the font table could not be parsed.")
    if a.vector_only and image_rows:
        alerts.append("Image objects detected in a vector-only check.")
    out.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for mode, extra in (("color", []), ("gray", ["-gray"])):
        run(bins["pdftoppm"], *flags, "-singlefile", "-cropbox", "-r",
            str(scale * a.dpi), "-png", *extra, doc, out / mode)
        img = out / (mode + ".png")
        hashes[img.name] = hashlib.sha256(img.read_bytes()).hexdigest()
    report = dict(file=doc.name, sha256=hashlib.sha256(doc.read_bytes()).hexdigest(),
                  page=a.page, page_mm=[round(w, 3), round(h, 3)],
                  target_width_mm=round(target, 3), insertion_scale=round(scale, 5),
                  preview_dpi=a.dpi, proofs=hashes, fonts=font_rows,
                  image_objects=len(image_rows), vector_only=a.vector_only,
                  flags=alerts, requires_visual_and_data_review=True)
    (out / "proof.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
    print(f"{doc.name} p.{a.page}, {target:.2f} mm, {len(font_rows)} fonts, "
          f"{len(image_rows)} image objects. Inspect both previews in {out}")
    for issue in alerts:
        print(issue)
    return 1 if alerts else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"PDF check incomplete: {exc}")
