"""House style shared by every figure: one palette, one font stack, one set of axes."""

import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap

NAVY = "#0072B2"
TEAL = "#008B6B"
PLUM = "#A54390"
AMBER = "#C47A00"
RUST = "#D6482B"
SLATE = "#564B84"
INK = "#222831"
PAPER = "#FFFFFF"
GRID = "#EBEFF2"

# Series encodings. Colour, marker and dash change together so that figures
# stay readable in greyscale and for colour-blind readers.
COLORS = (INK, NAVY, TEAL, PLUM, AMBER, SLATE, RUST)
MARKERS = ("o", "s", "D", "v", "^", "p", "h")
DASHES = ("-", (0, (5, 2)), (0, (1.3, 1.7)), (0, (5, 2, 1.4, 2)), "-")

RESPONSE = LinearSegmentedColormap.from_list(
    "response", ["#172850", "#2052A3", "#008F97", "#42C2A0", "#F9DB65"])
HEAT = LinearSegmentedColormap.from_list(
    "heating", ["#F2FBFD", "#D1EFF8", "#8BCFE7", "#42A1CB", "#1466A5", "#172D64"])

RC = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Liberation Sans", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "dejavusans", "font.size": 9.5,
    "axes.labelsize": 9.5, "axes.titlesize": 10.5, "axes.labelcolor": INK,
    "axes.titlecolor": INK, "axes.edgecolor": INK, "axes.linewidth": 0.82,
    "xtick.labelsize": 8.6, "ytick.labelsize": 8.6, "xtick.color": INK, "ytick.color": INK,
    "xtick.major.size": 3.2, "ytick.major.size": 3.2, "xtick.minor.size": 1.8,
    "ytick.minor.size": 1.8, "legend.fontsize": 9, "legend.frameon": False,
    "lines.linewidth": 1.4, "text.color": INK, "pdf.fonttype": 42,
    "hatch.color": RUST, "hatch.linewidth": 0.50,
    "savefig.facecolor": PAPER, "figure.facecolor": PAPER, "axes.facecolor": PAPER,
}


def use():
    """Apply the house style to the current matplotlib session."""
    mpl.rcParams.update(RC)


def style(ax, grid=True):
    """Give an axis the boxed frame, inward ticks and light horizontal grid."""
    ax.spines[:].set_visible(True)
    ax.tick_params(which="both", direction="in", top=True, right=True,
                   labeltop=False, labelright=False)
    ax.set_axisbelow(grid)
    if grid:
        ax.grid(axis="y", color=GRID, linewidth=0.55)


def heading(ax, panel, title):
    """Write a left-aligned bold panel heading such as "(a)  Cavity pump"."""
    ax.set_title(f"({panel})  {title}", loc="left", fontweight="bold", pad=7)
