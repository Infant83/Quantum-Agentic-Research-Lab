"""Adaptable example: paired unit scores and their observed differences, no inference.
Input CSV has one independent unit per row: unit,before,after. Python 3.9+, Matplotlib 3.7+.
"""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
import math
from pathlib import Path
import random
from statistics import mean

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# These defaults are for a wide two-panel plate. Reflow for a single column.
STYLE = {"font.family":"serif", "font.serif":["STIXGeneral","DejaVu Serif"],
         "font.size":9, "mathtext.fontset":"stix", "axes.linewidth":.65,
         "axes.labelsize":9.5, "xtick.labelsize":8.5, "ytick.labelsize":8.5,
         "xtick.direction":"in", "ytick.direction":"in",
         "xtick.major.width":.65, "ytick.major.width":.65,
         "pdf.fonttype":42, "ps.fonttype":42, "svg.fonttype":"none"}


def pairs(path):
    if path is None:
        rng = random.Random(41)
        x = [rng.uniform(2.5, 8.5) for _ in range(56)]
        return [(v, v + rng.gauss(.55, .85)) for v in x]
    seen, values = set(), []
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        if sorted(rows.fieldnames or []) != ["after", "before", "unit"]:
            raise ValueError("Use only unit,before,after columns. Check the unit of analysis.")
        for i, row in enumerate(rows, 2):
            key = (row["unit"] or "").strip()
            if not key or key in seen or None in row:
                raise ValueError(f"Blank/repeated unit or malformed row {i}. Resolve pairing first.")
            seen.add(key)
            pair = tuple(float(row[v] or "nan") for v in ("before", "after"))
            if not all(map(math.isfinite, pair)):
                raise ValueError(f"Missing or nonfinite score at row {i}.")
            values.append(pair)
    if not values:
        raise ValueError("No paired rows.")
    return values


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true", help="Labeled synthetic data only")
    mode.add_argument("--input", type=Path)
    p.add_argument("--out", type=Path, required=True, help="New output directory")
    p.add_argument("--unit", default="a.u.", help="Measurement unit, e.g. ms")
    a = p.parse_args()
    if a.out.exists():
        p.error("Use a new directory to preserve previous outputs.")
    values = pairs(a.input)
    n = len(values)
    delta = [y-x for x,y in values]
    counts = Counter(values)
    data_hash = None if a.demo else sha256(a.input.read_bytes()).hexdigest()
    with mpl.rc_context(STYLE):
        fig, (left, right) = plt.subplots(1, 2, figsize=(160/25.4, 70/25.4))
        fig.subplots_adjust(left=.09, right=.98, bottom=.24, top=.91, wspace=.38)
        x, y = zip(*counts.keys())
        low, high = min(min(x), min(y)), max(max(x), max(y))
        pad = .08 * (high-low) if high>low else max(abs(high)*.05,.05)
        lim = (low-pad, high+pad)
        left.plot(lim, lim, color=".35", lw=.8, ls="--")
        area = min(15, 190/max(counts.values()))
        left.scatter(x, y, s=[area*k for k in counts.values()], marker="o",
                     edgecolors="#174669", facecolors="none", linewidths=.85)
        left.set(aspect="equal", xlim=lim, ylim=lim,
                 xlabel=f"Before ({a.unit})", ylabel=f"After ({a.unit})")
        left.tick_params(top=True, right=True)
        left.xaxis.set_major_locator(MaxNLocator(5))
        left.yaxis.set_major_locator(MaxNLocator(5))
        left.text(.50,1.02,rf"$n={n}$",transform=left.transAxes,ha="center",va="bottom")
        repeated = [(xy,k) for xy,k in counts.items() if k>1]
        if len(repeated) <= 5:
            for xy,k in repeated:
                side = 1 if xy[0] < (low+high)/2 else -1
                left.annotate(f"×{k}",xy,xytext=(side*(3+math.sqrt(area*k)/2),0),
                              textcoords="offset points",va="center",
                              ha="left" if side>0 else "right",fontsize=8)
        elif repeated:
            left.text(.5,-.32,"Symbol area scales with count",transform=left.transAxes,
                      ha="center",fontsize=8)
        # Preserve integer-valued increments, especially exact ties at zero.
        bars = dict(facecolor=".78",edgecolor="black",lw=.65)
        if all(v.is_integer() for v in delta) and max(delta)-min(delta)<=35:
            centers = sorted(set(delta))
            freq = [delta.count(v) for v in centers]
            edges = None
            right.bar(centers,freq,width=.72,**bars)
            if max(delta)-min(delta) <= 8:
                right.set_xticks(range(int(min(delta)), int(max(delta))+1))
            else:
                right.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=7))
        else:
            centers = None
            freq, bins, _ = right.hist(delta,bins="auto",**bars)
            edges = bins.tolist()
        if min(delta)<=0<=max(delta):
            right.axvline(0,color="black",ls=":",lw=.95,zorder=0)
        right.margins(x=.07,y=.14)
        right.set(xlabel=f"After − before ({a.unit})", ylabel="Number of units")
        right.yaxis.set_major_locator(MaxNLocator(integer=True,nbins=5))
        right.spines[["top","right"]].set_visible(False)
        right.tick_params(direction="out")
        for ax,letter in [(left,"a"),(right,"b")]:
            ax.text(-.23,1.02,f"({letter})",transform=ax.transAxes,fontsize=10,va="bottom")
        if a.demo:
            fig.text(.5,.018,"Synthetic example",ha="center",fontsize=8,style="italic")
        if int(sum(freq)) != n:
            raise ValueError("Histogram lost observations.")
        a.out.mkdir(parents=True,exist_ok=False)
        path = a.out/"paired.pdf"
        fig.savefig(path,metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)
    report = dict(synthetic=a.demo, seed=41 if a.demo else None, input_sha256=data_hash,
                  matplotlib=mpl.__version__, unit=a.unit, n=n, distinct_pairs=len(counts),
                  max_multiplicity=max(counts.values()), marker_area="proportional to multiplicity",
                  mean_after_minus_before=mean(delta), observed_bin_edges=edges,
                  discrete_values=centers, unchanged_pairs=delta.count(0),
                  observed_counts=[int(k) for k in freq], pdf_sha256=sha256(path.read_bytes()).hexdigest())
    (a.out/"checks.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",
                                     encoding="utf-8")
    print(path)


if __name__=="__main__":
    main()
