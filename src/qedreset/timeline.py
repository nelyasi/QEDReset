"""Project plan as a Gantt chart, in the same style as the report figures."""

from datetime import date, timedelta

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from .style import AMBER, GRID, INK, NAVY, PLUM, RUST, SLATE, TEAL, use

PHASES = {
    "I": ("Theory and literature", NAVY),
    "II": ("Simulation and pulse design", TEAL),
    "III": ("Experimental validation", PLUM),
    "IV": ("Extension (tentative)", SLATE),
    "V": ("Evaluation and reporting", AMBER),
}

TASKS = [
    ("I", "Literature review and theoretical framework", "2026-09-28", "2026-10-09"),
    ("I", "Understand existing simulator and codebase", "2026-09-30", "2026-10-09"),
    ("II", "Simulator expansion and benchmarking", "2026-10-05", "2026-10-23"),
    ("II", "Translate model into microwave pulses", "2026-10-19", "2026-11-06"),
    ("III", "Single-cavity experimental setup", "2026-10-26", "2026-11-13"),
    ("III", "Reset measurements and data acquisition", "2026-11-09", "2026-11-20"),
    ("III", "Evaluate reset speed and fidelity", "2026-11-16", "2026-11-27"),
    ("IV", "Multi-cavity extension (tentative)", "2026-11-23", "2026-12-02"),
    ("V", "Final analysis and documentation", "2026-11-23", "2026-12-06"),
    ("V", "Final presentation preparation", "2026-11-30", "2026-12-07"),
]

MILESTONES = [
    ("Proposal draft", "2026-09-29", "right"),
    ("Final proposal", "2026-10-02", "left"),
    ("Midway seminar", "2026-11-04", "center"),
    ("Final presentation", "2026-12-07", "center"),
]


def draw():
    """Draw the planned tasks and course milestones."""
    use()
    fig, ax = plt.subplots(figsize=(7.6, 3.75))
    fig.subplots_adjust(left=.345, right=.94, top=.91, bottom=.225)
    last = len(TASKS) - 1
    for row, (phase, _, start, end) in enumerate(TASKS):
        begin, stop = date.fromisoformat(start), date.fromisoformat(end) + timedelta(days=1)
        ax.barh(last - row, stop - begin, left=begin, height=.56,
                color=PHASES[phase][1], alpha=.45 if phase == "IV" else 1, zorder=3)
    for label, day, align in MILESTONES:
        x = date.fromisoformat(day)
        ax.axvline(x, color=RUST, lw=.8, ls=(0, (3, 2)), zorder=2)
        ax.plot(x, last + .78, marker="D", ms=4.2, color=RUST, clip_on=False, zorder=5)
        shift = {"left": -4, "center": 0, "right": 4}[align]
        ax.annotate(label, (x, last + .78), xytext=(shift, 7), textcoords="offset points",
                    ha=align, va="bottom", color=RUST, fontsize=8.6, annotation_clip=False)
    ax.set_yticks(range(len(TASKS)), [task[1] for task in reversed(TASKS)])
    ax.set(xlim=(date(2026, 9, 26), date(2026, 12, 10)), ylim=(-.65, last + .78))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.xaxis.set_minor_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    ax.grid(axis="x", which="both", color=GRID, lw=.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=6, labelcolor=INK)
    handles = [Patch(facecolor=color, alpha=.45 if phase == "IV" else 1, label=f"{phase}  {name}")
               for phase, (name, color) in PHASES.items()]
    handles.append(Line2D([], [], ls="none", marker="D", ms=4.2, color=RUST,
                          label="Course milestone"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, .012), ncols=3,
               fontsize=8.6, handlelength=1.3, columnspacing=1.6)
    return fig


def render(out):
    """Write the timeline to `out` as PDF and PNG. Returns the PDF path."""
    fig = draw()
    path = out / "project_timeline.pdf"
    fig.savefig(path, metadata={"CreationDate": None})
    fig.savefig(path.with_suffix(".png"), dpi=220)
    plt.close(fig)
    return path
