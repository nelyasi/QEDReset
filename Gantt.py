import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from datetime import datetime
from pathlib import Path

tasks = [
    ("I",   "Literature review & theoretical framework", "2026-09-28", "2026-10-09"),
    ("I",   "Understand existing simulator and codebase", "2026-09-30", "2026-10-09"),

    ("II",  "Simulator expansion and benchmarking",       "2026-10-05", "2026-10-23"),
    ("II",  "Translate model into microwave pulses",      "2026-10-19", "2026-11-06"),

    ("III", "Single-cavity experimental setup",           "2026-10-26", "2026-11-13"),
    ("III", "Reset measurements and data acquisition",    "2026-11-09", "2026-11-20"),
    ("III", "Evaluate reset speed and fidelity",          "2026-11-16", "2026-11-27"),

    ("IV",  "Multi-cavity extension (tentative)",         "2026-11-23", "2026-12-02"),

    ("V",   "Final analysis and documentation",           "2026-11-23", "2026-12-06"),
    ("V",   "Final presentation preparation",             "2026-11-30", "2026-12-07"),
]

milestones = [
    ("Proposal draft",      "2026-09-29"),
    ("Final proposal",      "2026-10-02"),
    ("Midway seminar",      "2026-11-04"),
    ("Final presentation",  "2026-12-07"),
]

def dt(s):
    return datetime.strptime(s, "%Y-%m-%d")

PAPER = "#FBFAF7"
INK = "#1C2430"
MUTED = "#5E6872"
GRID = "#D7DCE2"
MILESTONE = "#7F3F4A"


phase_colors = {
    "I":   "#355C7D",  
    "II":  "#4F7C73",  
    "III": "#A66A4A", 
    "IV":  "#7A6F9B",  
    "V":   "#B08A3E",  
}


phase_hatches = {
    "I":   "///",
    "II":  "\\\\\\",
    "III": "xx",
    "IV":  "..",
    "V":   "++",
}


plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 16,
    "axes.titlesize": 28,
    "axes.labelsize": 18,
    "xtick.labelsize": 15,
    "ytick.labelsize": 17,
    "legend.fontsize": 14,
    "hatch.linewidth": 0.9,
})

# --------------------------
# FIGURE
# --------------------------
fig, ax = plt.subplots(figsize=(18, 10.5), facecolor=PAPER)
ax.set_facecolor(PAPER)

ypos = list(range(len(tasks)))[::-1]

# Bars
for y, (phase, label, start, end) in zip(ypos, tasks):
    s, e = dt(start), dt(end)
    ax.barh(
        y=y,
        width=(e - s).days + 1,
        left=mdates.date2num(s),
        height=0.62,
        color=phase_colors[phase],
        edgecolor="white",
        linewidth=1.4,
        hatch=phase_hatches[phase],
        zorder=3,
    )

# Milestones
for label, date in milestones:
    x = mdates.date2num(dt(date))
    ax.axvline(
        x,
        color=MILESTONE,
        linewidth=1.6,
        linestyle=(0, (3, 3)),
        alpha=0.85,
        zorder=1,
    )
    ax.scatter(
        x,
        len(tasks) - 0.05,
        marker="D",
        s=80,
        color=MILESTONE,
        edgecolor=PAPER,
        linewidth=1.2,
        zorder=5,
        clip_on=False,
    )
    ax.text(
        x,
        len(tasks) + 0.18,
        label,
        rotation=32,
        ha="left",
        va="bottom",
        fontsize=15,
        fontweight="bold",
        color=MILESTONE,
        zorder=6,
    )

# Labels
ax.set_yticks(ypos)
ax.set_yticklabels([row[1] for row in tasks], color=INK, fontweight="semibold")

# Date axis
ax.set_xlim(dt("2026-09-27"), dt("2026-12-10"))
ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=1))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
ax.xaxis.set_minor_locator(mdates.DayLocator())

# Grid
ax.grid(axis="x", which="major", color=GRID, linewidth=1.0, zorder=0)
ax.grid(axis="x", which="minor", visible=False)
ax.grid(axis="y", visible=False)

# Phase separators
for y in [7.5, 5.5, 2.5, 1.5]:
    ax.axhline(y, color=GRID, linewidth=1.2, zorder=0)

# Spines
for spine in ["top", "right", "left"]:
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color("#9DA7B1")
ax.spines["bottom"].set_linewidth(1.1)

ax.tick_params(axis="y", length=0, pad=14)
ax.tick_params(axis="x", colors=MUTED, length=5, pad=8)

legend_elements = [
    Patch(facecolor=phase_colors["I"],   hatch=phase_hatches["I"], edgecolor="white", label="I  Theory & literature"),
    Patch(facecolor=phase_colors["II"],  hatch=phase_hatches["II"], edgecolor="white", label="II  Simulation & pulse design"),
    Patch(facecolor=phase_colors["III"], hatch=phase_hatches["III"], edgecolor="white", label="III  Experimental validation"),
    Patch(facecolor=phase_colors["IV"],  hatch=phase_hatches["IV"], edgecolor="white", label="IV  Extension"),
    Patch(facecolor=phase_colors["V"],   hatch=phase_hatches["V"], edgecolor="white", label="V  Evaluation & reporting"),
    Line2D([0], [0], marker="D", color="none",
           markerfacecolor=MILESTONE, markeredgecolor=MILESTONE,
           markersize=8, label="Course milestone"),
]

ax.legend(
    handles=legend_elements,
    loc="upper center",
    bbox_to_anchor=(0.5, -0.13),
    ncol=3,
    frameon=False,
    handlelength=2.0,
    handleheight=1.4,
    columnspacing=1.8,
    fontsize=14,
)

fig.text(
    0.18, 0.045,
    "Tentative extension is pursued only if the single-cavity protocol is validated on schedule.",
    ha="left",
    fontsize=13.5,
    color=MUTED,
)

plt.subplots_adjust(left=0.34, right=0.97, top=0.84, bottom=0.22)

out_png = Path("/mnt/data/bosonic_mode_reset_gantt_bold_patterned.png")
out_pdf = Path("/mnt/data/bosonic_mode_reset_gantt_bold_patterned.pdf")

fig.savefig(out_png, dpi=300, bbox_inches="tight", facecolor=PAPER)
fig.savefig(out_pdf, bbox_inches="tight", facecolor=PAPER)

plt.show()

print(f"PNG: {out_png}")
print(f"PDF: {out_pdf}")