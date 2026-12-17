"""Add the labels of Figure 11 to the bath-cooling render.

    python blender/label_bath_cooling.py blender/bath_cooling.png build/qed_fig11_bath_cooling.pdf
"""

import argparse
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch
from PIL import Image

HOT = "#C8431B"
COLD = "#1F63C6"
MUTED = "#5B646D"

# Coordinates below are Figure 3 pixels, so the chip has the same size and position there.
WIDTH, HEIGHT, TOP = 3040, 1010, 240
RENDER_EXTENT = (440, 2680, 1240, 480)

FONT = "Liberation Sans"
mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", FONT], "pdf.fonttype": 42,
    "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": f"{FONT}:italic",
    "mathtext.bf": f"{FONT}:bold",
})


def on_white(path):
    """Read the transparent render and place it on a white page."""
    rgba = np.array(Image.open(path).convert("RGBA"))
    rgba[rgba[..., 3] < 14] = (255, 255, 255, 0)
    page = Image.new("RGBA", rgba.shape[1::-1], (255, 255, 255, 255))
    page.alpha_composite(Image.fromarray(rgba))
    return page.convert("RGB")


def arrow(ax, start, end, color, width, head, **kwargs):
    style = f"-|>,head_length={2 * head},head_width={head}"
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, color=color, lw=width, zorder=5,
                                 mutation_scale=1, joinstyle="miter", capstyle="butt",
                                 shrinkA=0, shrinkB=0, **kwargs))


def label(render, out):
    fig = plt.figure(figsize=(6.3, 6.3 * HEIGHT / WIDTH))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.imshow(on_white(render), extent=RENDER_EXTENT, interpolation="none", aspect="auto")
    ax.set(xlim=(0, WIDTH), ylim=(TOP + HEIGHT, TOP))
    centre = {"ha": "center", "va": "center", "zorder": 6}
    left = {"ha": "left", "va": "center", "zorder": 6}

    box = {"boxstyle": "round,pad=0.28", "fc": "white", "ec": "none", "alpha": 0.95}
    for x, tip, color, text in [
        (1150, (1225, 862), COLD,
         "$\\bf{Cold:}$ readout mode $b$\n6.808 GHz,  $\\bar{n}_b\\approx 0$"),
        (1800, (1690, 872), HOT,
         "$\\bf{Hot:}$ SNAIL mode $a$\n4.016 GHz,  $\\bar{n}_{\\rm th}=0.029$"),
    ]:
        ax.plot([tip[0], x], [tip[1], 985], color=color, lw=1, zorder=5)
        ax.text(x, 1022, text, color=color, fontsize=7.6, bbox=box, linespacing=1.35, **centre)

    arrow(ax, (1650, 745), (1300, 745), "white", 1.3, 2.1, connectionstyle="arc3,rad=.22")
    ax.text(1475, 642, r"conversion $a\rightarrow b$,  $\kappa_{\rm eff}$", color="white",
            fontsize=7.6, **centre)
    ax.text(1463, 893, "qubit $c$", color="white", fontsize=7, **centre)

    arrow(ax, (1117, 492), (1117, 330), COLD, 1.6, 2.7)
    ax.text(1150, 352, r"$\bf{Photons\ leave}$ through the readout line", color=COLD, fontsize=8, **left)
    ax.text(1150, 408, r"output decay rate $\kappa_b$", color=MUTED, fontsize=7.4, **left)
    fig.savefig(out, dpi=600, facecolor="white")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("render", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    label(args.render, args.out)
