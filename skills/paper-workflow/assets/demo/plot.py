"""Render constructed examples, not observed data. Use a working copy."""
import csv
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root / "tables.csv").open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
if [r["example"] for r in rows] != ["I", "II", "III"]:
    raise ValueError("Unexpected examples")
totals = []
for row in rows:
    joint, a, b, neither = [int(row[k]) for k in ("both", "a_only", "b_only", "neither")]
    if min(joint, a, b, neither) < 0 or joint + a + b + neither != 10:
        raise ValueError("Expected a partition of ten")
    totals.append((joint+a, joint+b, joint))
if totals != [(9,8,7), (9,8,8), (9,7,6)]:
    raise ValueError("Examples no longer agree with the caption and proof witnesses")
with mpl.rc_context({"font.family":"serif","font.serif":["STIXGeneral","DejaVu Serif"],
                     "font.size":9, "pdf.fonttype":42, "axes.linewidth":.65, "hatch.linewidth":.6}):
    fig, ax = plt.subplots(figsize=(152/25.4,54/25.4))
    fig.subplots_adjust(left=.102,right=.985,top=.805,bottom=.19)
    for i,(label,fill,pattern) in enumerate([("A","white",""),("B","white","////"),("Both",".24","")]):
        vals = [t[i] for t in totals]
        bars = ax.bar([k+(i-1)*.225 for k in range(3)],vals,.205,label=label,
                      color=fill,edgecolor="black",lw=.65,hatch=pattern)
        ax.bar_label(bars,padding=1,fontsize=8.5)
    ax.set(xticks=[0,1,2],xticklabels=["I","II","III"],yticks=range(0,11,2),
           ylabel="Passes out of 10",ylim=(0,10.8))
    ax.spines[["top","right"]].set_visible(False)
    ax.legend(loc="lower right",bbox_to_anchor=(1,1.02),ncol=3,frameon=False,borderaxespad=0)
    ax.text(0,1.085,"Constructed examples",transform=ax.transAxes,va="center",style="italic")
    out = root / "joint.pdf"
    if out.exists():
        raise FileExistsError("Use a fresh working copy")
    fig.savefig(out,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
print(totals)
