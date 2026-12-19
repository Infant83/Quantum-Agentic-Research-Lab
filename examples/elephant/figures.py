"""Render vector figures at the REVTeX single-column width, using computed coordinates."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np
from clearance import CONTACTS, N, SIDE, TILT, curve, rotate, sample, side

plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans",
                     "font.size": 8, "axes.linewidth": .6, "path.simplify": False})
INK, BLUE, RED = "#112e40", "#006c77", "#b83419"
PAPER = "#fffffc"
META = {"CreationDate": None, "ModDate": None, "Creator": "QARL"}
Z = sample(N)


def cabinet(ax, angle, dots):
    # The colored casing is decorative. The unrounded inner square is the constraint.
    ax.axis("off")
    ax.set(xlim=(-101,101), ylim=(-113,137), aspect="equal")
    for x in (-73, 58):
        ax.add_patch(Rectangle((x,-94), 15, 8, color=INK))
    ax.add_patch(FancyBboxPatch((-87,-89),174,203,boxstyle="round,pad=0,rounding_size=10",
                               linewidth=.85,edgecolor=INK,facecolor="#d5e5e4"))
    ax.plot([-86,86],[83,83],color=INK,lw=.55)
    ax.add_patch(FancyBboxPatch((-72,94),43,6,boxstyle="round,pad=0,rounding_size=3",
                               linewidth=.65,edgecolor=INK,facecolor=PAPER))
    for a in np.arange(6)*np.pi/3:
        for b in (-1, 1):
            p = np.array([0,10,6,8+3j*b])*np.exp(1j*a)
            ax.plot(61+p.real,98+p.imag,color=BLUE,lw=.55,solid_capstyle="round")
    r = SIDE/2
    ax.add_patch(Rectangle((-r,-r),SIDE,SIDE,facecolor=PAPER,edgecolor=INK,lw=.65))
    frame = rotate(sample(11) if dots else Z, angle)
    mid = (frame.real.max()+frame.real.min()+1j*(frame.imag.max()+frame.imag.min()))/2
    shape = rotate(Z,angle)-mid
    ax.fill(shape.real,shape.imag,fc="#9ccbcf",ec=INK,lw=.85,zorder=2)
    # A decorative eye is not one of the constraints.
    eye = rotate(20+20j,angle)-mid
    ax.plot(eye.real,eye.imag,"o",color=INK,ms=3.1,mew=0,zorder=3)
    if dots:
        p = frame-mid
        ax.scatter(p.real,p.imag,s=10,fc="white",ec=INK,lw=.65,zorder=4)
        ax.plot([r,r],[3,23],ls=(0,(1.7,1)),lw=.85,color=RED,zorder=5)
        ax.plot(shape.real,np.where(shape.real>r,shape.imag,np.nan),lw=1.6,color=RED,zorder=6)
    else:
        p = rotate(curve(CONTACTS),angle)-mid
        ax.scatter(p.real,p.imag,s=13,marker="s",fc=BLUE,ec="white",lw=.5,zorder=4)
        for label,pt,xy in zip("RLTB",p,[(-11,9),(11,10),(2,-17),(24,7)]):
            ax.text(pt.real+xy[0],pt.imag+xy[1],label,ha="center",va="center",
                    color=INK,fontsize=7.5,weight="bold")
    for xi in range(-28,29,8):
        ax.plot([xi,xi+3],[-84,-80],color=INK,lw=.5)
    ax.text(0,129,"(a)   0°" if dots else "(b)   6.521°",ha="center",va="center",
            weight="bold",color=INK)
    ax.text(0,-106,"Trunk out" if dots else "Trunk in",color=RED if dots else BLUE,
            ha="center",va="center",weight="bold")


def refrigerators():
    fig, axes = plt.subplots(1,2,figsize=(3.375,2.13))
    fig.subplots_adjust(left=.001,right=.999,top=.995,bottom=.005,wspace=.005)
    cabinet(axes[0],0,True)
    cabinet(axes[1],TILT,False)
    fig.savefig("fridges.pdf",metadata=META)
    plt.close(fig)


def sweep():
    fig, ax = plt.subplots(figsize=(3.375,2.12))
    fig.subplots_adjust(left=.17,right=.952,bottom=.22,top=.96)
    angles = np.unique(np.r_[np.linspace(-45,45,1801), TILT])
    spans = np.array([side(Z,a) for a in angles])
    ax.set(xlim=(-45,45),ylim=(143,175),xticks=np.arange(-45,46,15),
           yticks=[145,150,155,160,165,170,175])
    ax.spines[["top","right"]].set_visible(False)
    ax.tick_params(length=2.6,width=.6,labelsize=7.1,pad=2.6)
    ax.set_xlabel(r"Rotation $\theta$ (degrees)",labelpad=2)
    ax.set_ylabel("Required side length",labelpad=3)
    ax.axhline(SIDE,color=RED,lw=.95,ls=(0,(4,2)))
    ax.fill_between(angles,SIDE,spans,where=spans<=SIDE,color="#86c9bd",interpolate=True)
    ax.plot(angles,spans,color=INK,lw=1.25)
    ax.text(-43,SIDE+.95,"Cabinet = 150",color=RED,fontsize=7.1)
    for i,offset,mark,color in [(np.argmax(spans),(14.5,-1.3),"s",INK),
                               (np.argmin(spans),(9.5,-.7),"o",BLUE)]:
        a, y = angles[i], spans[i]
        ax.plot(a,y,mark,ms=4,mec="white",mew=.55,mfc=color)
        ax.annotate(f"{y:.2f}",xy=(a,y),xytext=(a+offset[0],y+offset[1]),
                    arrowprops=dict(arrowstyle="-",lw=.6,color=color,shrinkA=2,shrinkB=3),
                    va="center",fontsize=7.6,weight="bold",color=color)
    fig.savefig("turn.pdf",metadata=META)
    plt.close(fig)


if __name__ == "__main__":
    refrigerators()
    sweep()
