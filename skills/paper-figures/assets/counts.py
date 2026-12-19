"""Annotate conditional counts. Import draw_counts into a project plot.
Run with --demo for a labeled synthetic example. Python 3.9+, NumPy and Matplotlib.
"""
import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import numpy as np


def draw_counts(ax, passed, eligible, xlabels, ylabels):
    """Rows run from bottom to top. Use NaN in both arrays for unobserved cells."""
    num, den = (np.asarray(a, dtype=float) for a in (passed, eligible))
    if num.shape != (len(ylabels), len(xlabels)) or num.shape != den.shape or not den.size:
        raise ValueError("Label lengths must match a nonempty row by column table.")
    missing = np.isnan(den)
    if not np.array_equal(np.isnan(num), missing):
        raise ValueError("Mark unobserved cells missing in both arrays.")
    for values in (num[~missing], den[~missing]):
        if not np.isfinite(values).all() or np.any(values < 0) or np.any(values != np.floor(values)):
            raise ValueError("Expected nonnegative integer counts.")
    if (num > den).any():
        raise ValueError("More passes than eligible observations.")
    peak = max(1., float(np.max(den[~missing], initial=0)))
    cmap = LinearSegmentedColormap.from_list("counts", ["white", "#8abbd4", "#14385a"])
    cmap.set_bad("white")
    mesh = ax.pcolormesh(np.ma.masked_invalid(den), cmap=cmap, vmin=0, vmax=peak,
                         linewidth=.55, edgecolors=".40", rasterized=False)
    ax.set_xticks(np.arange(len(xlabels)) + .5, xlabels)
    ax.set_yticks(np.arange(len(ylabels)) + .5, ylabels)
    ax.tick_params(length=0, pad=4)
    for i,j in np.ndindex(den.shape):
        if missing[i,j]:
            text = "NA"
        elif den[i,j] == 0:
            text = "—"
        else:
            text = f"{int(num[i,j])}/{int(den[i,j])}"
        ax.text(j+.5,i+.5,text,ha="center",va="center",
                color="white" if den[i,j] >= .75*peak else "black")
    return mesh


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", required=True)
    parser.add_argument("--out",type=Path,required=True,help="New output directory")
    args=parser.parse_args()
    with mpl.rc_context({"font.family":"serif","font.serif":["STIXGeneral","DejaVu Serif"],
                         "font.size":9,"mathtext.fontset":"stix","pdf.fonttype":42}):
        fig, ax = plt.subplots(figsize=(85/25.4,70/25.4))
        fig.subplots_adjust(left=.19,right=.975,top=.86,bottom=.27)
        draw_counts(ax, [[np.nan,0,0],[0,3,5],[2,7,12]],
                        [[np.nan,0,4],[0,5,8],[3,10,16]],
                        ["1","2","3"],["0.1","0.2","0.3"])
        ax.set(xlabel="Duration (ms)",ylabel="Current (mA)")
        ax.set_title("Passes / eligible trials",fontsize=9,pad=6)
        fig.text(.5,.026,"Synthetic example",ha="center",fontsize=8,style="italic")
        args.out.mkdir(parents=True,exist_ok=False)
        fig.savefig(args.out/"counts.pdf", metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)
