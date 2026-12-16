"""The data figures of the report, drawn from the archived tables."""

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects as pe
from matplotlib.colors import LogNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator

from .data import load
from .model import PFAFF, PLUTO, PLUTO_G_KHZ, conversion_rate, population, steady_state
from .style import (
    AMBER,
    COLORS,
    DASHES,
    HEAT,
    INK,
    MARKERS,
    NAVY,
    PAPER,
    PLUM,
    RESPONSE,
    RUST,
    SLATE,
    TEAL,
    heading,
    style,
    use,
)


def figure5():
    """Storage population for increasing coupling, Pfaff parameters."""
    data = load("fig05_reconstructed_simulation.csv")
    f, ax = plt.subplots(figsize=(4.50, 2.92))
    f.subplots_adjust(left=.14, right=.97, top=.97, bottom=.16)
    style(ax)
    for i, g in enumerate((0, 24, 49, 195, 332)):
        d = data[data["g_over_2pi_khz"] == g]
        times, probs = d["time_us"], d["analytic_storage_p1"]
        color = COLORS[i]
        ax.plot(times, probs, ls=DASHES[i], color=color, label=f"{g}")
        samples = times[np.r_[10:500:20, 500]]
        q = population(samples, PFAFF, g)
        assert np.max(abs(q - np.interp(samples, times, probs))) < 1e-6
        valid = q >= 1e-4
        ax.plot(samples[valid], q[valid], ls="none", marker=MARKERS[i], ms=3.0,
                markerfacecolor=PAPER, markeredgecolor=color, markeredgewidth=.65, zorder=4)
    ax.set(xlim=(0, 5), ylim=(1e-4, 1.35), yscale="log",
           xlabel=r"Time ($\mu$s)", ylabel=r"Storage population, $P(1)$")
    ax.axhline(.01, color=SLATE, ls=(0, (2, 2)), lw=.7)
    ax.text(.99, .012, "1% target", transform=ax.get_yaxis_transform(),
            ha="right", va="bottom", color=SLATE, fontsize=8.5)
    ax.legend(loc="lower left", bbox_to_anchor=(.015, .034), title=r"$g/2\pi$ (kHz)",
              title_fontsize=9, handlelength=2.1, labelspacing=.24)
    return f


def figure6():
    """Ideal conversion model for the Pfaff device and for ours (Pluto)."""
    d = load("fig06_reconstructed_simulation.csv", True)
    e = load("fig06_reconstructed_speedup.csv")
    f, (ax, bx) = plt.subplots(1, 2, figsize=(6.30, 3.19))
    f.subplots_adjust(left=.105, right=.979, bottom=.241, top=.873, wspace=.37)
    style(ax); style(bx)
    heading(ax, "a", "Single-photon population"); heading(bx, "b", "Pluto conversion speed-up")
    configurations = [
        (PFAFF, "pumps_off", "Pfaff, pumps off", NAVY, (0, (4, 2)), None),
        (PFAFF, "critical", "Pfaff, critical", NAVY, "-", "o"),
        (PLUTO, "pumps_off", "Pluto, pumps off", TEAL, (0, (4, 2)), None),
        (PLUTO, "full_scale", "Pluto, $A=1$", TEAL, "-", "s"),
    ]
    for device, setting, label, color, linestyle, marker in configurations:
        r = d[(d["device"] == device.name) & (d["setting"] == setting)]
        ax.plot(r["time_us"], r["analytic_storage_p1"], color=color, ls=linestyle, label=label)
        if marker:
            t = np.geomspace(.1, 8 if device is PFAFF else 115, 18)
            q = population(t, device, r["g_over_2pi_khz"][0])
            visible = q >= 1e-4
            ax.plot(t[visible], q[visible], ls="none", marker=marker, ms=3.1,
                    mec=color, mfc=PAPER, mew=.7)
    ax.axhline(.01, color=SLATE, ls=(0, (1.6, 2)), lw=.7)
    ax.text(.045, .012, "1% target", transform=ax.get_yaxis_transform(),
            ha="left", va="bottom", fontsize=8.5, color=SLATE)
    ax.set(xscale="log", yscale="log", xlim=(.095, 3000), ylim=(1e-4, 1.25),
           xlabel=r"Time ($\mu$s)", ylabel=r"Storage population, $P(1)$")
    f.legend(*ax.get_legend_handles_labels(), loc="lower center",
             bbox_to_anchor=(.50, .014), ncols=4, handlelength=2.1,
             handletextpad=.45, columnspacing=1.25, fontsize=9)
    bx.plot(e["pump_scale"], e["weak_coupling_speedup_percent"], c=TEAL,
            label="Weak-coupling model")
    scale = np.array([0, .15, .3, .5, .65, .75, .85, .95, 1])
    max_g = e["g_over_2pi_khz"][-1]
    t = np.linspace(5, 50, 91)
    points = []
    for s in scale:
        q = population(t, PLUTO, max_g*s*s)
        points.append((-np.polyfit(t, np.log(q), 1)[0]*PLUTO.lifetime_us-1)*100)
    bx.plot(scale, points, ls="none", marker="o", ms=4, mfc=PAPER, mec=PLUM, mew=.9,
            label="QuTiP tail fit", clip_on=False, zorder=4)
    bx.set(xlim=(0, 1.045), ylim=(-.22, 16.4), xlabel=r"Pump amplitude, $A$",
           ylabel=r"Ideal speed-up, $\kappa_{\rm eff}/\kappa_a$ (%)")
    bx.set_xticks(np.arange(0, 1.01, .2))
    bx.set_yticks(np.arange(0, 17, 4))
    bx.legend(loc="upper left", fontsize=8.5)
    return f


def figure7():
    """Qubit Stark shift against pump amplitude, used to calibrate pump photons."""
    data = load("fig07_spectra.csv", True)
    centres = load("fig07_archived_line_centres.csv", True)
    fits = load("fig07_archived_fits.csv", True)
    f, axes = plt.subplots(1, 2, figsize=(6.30, 2.75))
    f.subplots_adjust(left=.098, right=.852, bottom=.30, top=.836, wspace=.31)
    norm = mpl.colors.PowerNorm(.78, min(data["qubit_response"]), max(data["qubit_response"]))
    for i, (ax, pump, label) in enumerate(zip(axes, ("cavity", "resonator"),
                                              ("Cavity pump", "Resonator pump"), strict=True)):
        d = data[data["pump"] == pump]
        x = np.unique(d["probe_detuning_mhz"])
        y = np.unique(d["dac_amplitude"])
        cells = d["qubit_response"].reshape(len(y), len(x))
        assert np.isfinite(cells).all()
        dx, dy = np.diff(x), np.diff(y)
        xe = np.r_[x[0]-dx[0]/2, (x[:-1]+x[1:])/2, x[-1]+dx[-1]/2]
        ye = np.r_[y[0]-dy[0]/2, (y[:-1]+y[1:])/2, y[-1]+dy[-1]/2]
        mesh = ax.pcolormesh(xe, ye, cells, cmap=RESPONSE, norm=norm, rasterized=True, antialiased=False)
        valid = centres[(centres["pump"] == pump) & np.isfinite(centres["peak_detuning_mhz"])]
        ax.scatter(valid["peak_detuning_mhz"], valid["dac_amplitude"], s=18, zorder=5,
                   facecolors=PAPER, edgecolors=INK, linewidths=.6)
        if pump == "cavity":
            fit = fits[fits["pump"] == "cavity"][0]
            slope, offset = fit["slope_mhz_per_dac_squared"], fit["offset_mhz"]
            min_a, max_a = valid["dac_amplitude"].min(), valid["dac_amplitude"].max()
            for a0, a1, linestyle in [(ye[0], min_a, "--"), (min_a, max_a, "-"), (max_a, ye[-1], "--")]:
                a = np.linspace(a0, a1, 260)
                line, = ax.plot(offset+slope*a*a, a, color="#FFC15C", lw=1.35, ls=linestyle,
                                solid_capstyle="round", zorder=4)
                line.set_path_effects([pe.Stroke(linewidth=2.3, foreground=INK), pe.Normal()])
        heading(ax, "ab"[i], label)
        ax.set(xlim=(xe[0], xe[-1]), ylim=(ye[0], ye[-1]), xlabel="Probe detuning (MHz)",
               ylabel=f"Pump amplitude, $A_{i+1}$ (DAC units)")
        ax.set_xticks([-20, -15, -10, -5, 0])
        style(ax, grid=False)
        ax.tick_params(which="both", color=PAPER, labelcolor=INK, width=.7)
    cax = f.add_axes([.878, .300, .019, .536])
    cb = f.colorbar(mesh, cax=cax)
    cb.set_label("Qubit response (a.u.)", labelpad=4)
    cb.ax.tick_params(labelsize=9, pad=2)
    cb.outline.set_linewidth(.55)
    f.legend(handles=[
        Line2D([], [], ls="none", marker="o", mfc=PAPER, mec=INK, ms=5, label="Archived line centres"),
        Line2D([], [], color=AMBER, label="Cavity Stark fit"),
        Line2D([], [], color=AMBER, ls="--", label="Fit extension within scan"),
    ], loc="lower center", bbox_to_anchor=(.48, .016), ncols=3, handlelength=1.8, columnspacing=1.30)
    return f


def figure8():
    """Modeled pump heating against pump photon numbers, with the sweep settings."""
    data = load("fig08_reconstructed_model_grid.csv")
    d = load("fig08_evacuation_sweep_settings.csv")
    x = np.unique(data["cavity_pump_photons"])
    y = np.unique(data["resonator_pump_photons"])
    n = data["model_excess_nbar"].reshape(len(x), len(y)).T
    speed = data["ideal_speedup_percent"].reshape(len(x), len(y)).T
    f, ax = plt.subplots(figsize=(5.57, 4.05))
    f.subplots_adjust(left=.129, right=.854, bottom=.29, top=.956)
    style(ax, grid=False)
    im = ax.pcolormesh(x, y, n, cmap=HEAT, norm=LogNorm(1e-4, 10), shading="nearest", rasterized=True, antialiased=False)
    ax.set(xscale="log", yscale="log", xlim=(.001, 30), ylim=(.1, 300),
           xlabel=r"Cavity-pump photons, $n_a$", ylabel=r"Resonator-pump photons, $n_b$")
    f.colorbar(im, ax=ax, pad=.025, fraction=.049, aspect=27,
               label=r"Modeled excess population, $\Delta\bar n_{\rm heat}$")
    ax.axvspan(22.6, 30, color=PAPER, alpha=.38, lw=0)
    ax.axhspan(27.6, 300, color=PAPER, alpha=.38, lw=0)
    ax.axvline(22.6, color=SLATE, lw=.58)
    ax.axhline(27.6, color=SLATE, lw=.58)
    contours = ax.contour(x, y, speed, levels=(.1, 1, 10), colors=[INK], alpha=.82,
                          linewidths=.80, linestyles="--")
    labels = ax.clabel(contours, fmt=lambda v: f"{v:g}%", fontsize=8,
                       manual=[(.12, 3.6), (.13, 35), (.72, 72)])
    for text in labels:
        text.set_path_effects([pe.Stroke(linewidth=2.1, foreground=PAPER, alpha=.8), pe.Normal()])
    ax.contourf(x, y, n, levels=[1, 20], colors="none", hatches=["///"], alpha=.75)
    for level, color in [(0.01, TEAL), (1, RUST)]:
        c = ax.contour(x, y, n, levels=[level], colors=[color], linewidths=1.45)
        c.set_path_effects([pe.Stroke(linewidth=2.55, foreground=PAPER), pe.Normal()])
    ax.axhline(6.9, c=PLUM, lw=1.05, ls=(0, (1, 2)))
    ax.plot(d["cavity_pump_photons"], d["resonator_pump_photons"],
            c=INK, marker="o", mfc=PAPER, mec=INK, mew=.9, ms=4.2, lw=1.4)
    for pos, text, col in [(.0065, "Safe", TEAL), (.57, "Danger", INK), (11.4, "Critical", RUST)]:
        ax.text(pos, 174, text, color=col, ha="center", va="center", fontweight="bold",
                bbox=dict(facecolor=PAPER, alpha=.88, edgecolor="none", pad=1.7))
    handles = [
        Line2D([], [], color=TEAL, label=r"$\Delta\bar n_{\rm heat}=0.01$"),
        Line2D([], [], color=RUST, label=r"$\Delta\bar n_{\rm heat}=1$"),
        Line2D([], [], color=INK, ls="--", label="Ideal speed-up"),
        Line2D([], [], color=PLUM, ls=(0, (1, 2)), label="Readout input limit"),
        Line2D([], [], color=INK, marker="o", mfc=PAPER, label="Evacuation settings"),
        Patch(facecolor="#E1E9F0", edgecolor=SLATE, linewidth=.55, label="Beyond DAC full scale"),
    ]
    f.legend(handles=handles, ncols=3, loc="lower center", bbox_to_anchor=(.5, .035),
             columnspacing=1.25, handlelength=1.8, handletextpad=.46)
    return f


def figure9():
    """Measured vacuum population during evacuation."""
    d = load("fig09_evacuation_populations.csv", True)
    d = d[d["averages"] == 3000]
    fits = load("fig09_archived_fits.csv", True)
    fit = fits[(fits["averages"] == 3000) & (fits["pump_scale"] == 0)][0]
    svals = np.unique(d["pump_scale"])
    f, axs = plt.subplots(2, 2, figsize=(6.30, 5.36))
    f.subplots_adjust(left=.104, right=.985, bottom=.105, top=.875, wspace=.31, hspace=.58)
    a, b, c, e = axs.ravel()
    for ax in axs.ravel():
        style(ax)
        ax.set_xlabel(r"Evacuation time ($\mu$s)")
    for ax, tag, title in zip(axs.ravel(), "abcd",
          ("All pump amplitudes", "Same data, semilog view", "Higher pump amplitudes", r"Pump amplitude $A=1$"), strict=True):
        heading(ax, tag, title)
    glyphs = []
    for i, s in enumerate(svals):
        r = d[d["pump_scale"] == s]
        x, y = r["time_us"], r["reported_p0"]
        style_args = dict(ls="none", marker=MARKERS[i], ms=3.85, mec=COLORS[i], mfc=PAPER, mew=.84)
        for ax in (a, b):
            ax.plot(x, y, **style_args, zorder=4)
        if s >= .75:
            c.plot(x, y, **style_args, zorder=4, label=f"$A={s:g}$")
        glyphs.append(Line2D([], [], **style_args, label=f"{s:g}"))
    r0 = d[d["pump_scale"] == 0]
    basis = np.exp(-r0["time_us"]/fit["time_constant_us"])
    amp, = np.linalg.lstsq(basis[:, None], -np.log(r0["reported_p0"])-fit["nbar_floor"], rcond=None)[0]
    t = np.linspace(.2, 40, 320)
    b.plot(t, np.exp(-fit["nbar_floor"]-amp*np.exp(-t/fit["time_constant_us"])),
           color=INK, lw=1.0, label="Pumps-off fit", zorder=3)
    r = d[d["pump_scale"] == 1]
    for field, color, marker, label in [
        ("reported_p0", RUST, "h", r"$P(0)$"),
        ("reported_p1", NAVY, "s", r"$P(1)$"),
    ]:
        e.plot(r["time_us"], r[field], ls="none", marker=marker, ms=4.2,
               mec=color, mfc=PAPER, mew=.90, label=label)
    a.set(xscale="log", xlim=(.18, 44), ylim=(0, 1.055), ylabel=r"$P(n=0)$")
    a.xaxis.set_major_locator(FixedLocator([.2, 1, 10, 40]))
    a.set_xticklabels(["0.2", "1", "10", "40"])
    b.set(xlim=(-1, 42), ylim=(.25, 1.15), yscale="log", ylabel=r"$P(n=0)$")
    b.set_yticks([.3, .5, 1], labels=["0.3", "0.5", "1"])
    b.tick_params(axis="y", which="minor", labelleft=False)
    for ax in (c, e):
        ax.set(xlim=(-1, 42), ylim=(0, 1.055))
    c.set_ylabel(r"$P(n=0)$")
    e.set_ylabel(r"$P(n)$")
    for ax in (a, c, e):
        ax.set_yticks(np.arange(0, 1.01, .25))
    for ax in (b, c, e):
        ax.legend(loc="lower right", fontsize=8.7, labelspacing=.26, handlelength=1.5)
    glyphs.insert(0, Line2D([], [], ls="none", label=r"Pump amplitude $A$:"))
    f.legend(handles=glyphs, ncols=8, loc="upper center", bbox_to_anchor=(.515, .985),
             fontsize=9.4, handletextpad=.34, handlelength=1, columnspacing=.94)
    return f


def figure10():
    """Mean photon number during evacuation, with the ideal model."""
    data = load("fig09_evacuation_populations.csv", strings=True)
    data = data[data["averages"] == 3000]
    fits = load("fig09_archived_fits.csv", strings=True)
    fits = fits[fits["averages"] == 3000]

    fig, ax = plt.subplots(figsize=(4.70, 3.00))
    fig.subplots_adjust(left=.151, right=.972, bottom=.155, top=.94)
    style(ax)
    end_us = 40
    ax.axvspan(end_us, 200, facecolor="#F1F4F7", edgecolor="none", zorder=0)
    ax.axvline(end_us, color="#ABB5BE", lw=.65, zorder=1)
    ax.text(89, .93, r"Beyond $40\,\mu$s", ha="center", va="top",
            fontsize=8, color="#4E5B68")
    measured_times = np.geomspace(.2, end_us, 220)
    extrapolation_times = np.geomspace(end_us, 200, 125)
    for scale, color, marker in [(0, INK, "o"), (.5, AMBER, "^")]:
        d = data[data["pump_scale"] == scale]
        f = fits[fits["pump_scale"] == scale][0]
        p0 = d["reported_p0"]
        assert np.all((0 < p0) & (p0 < 1)) and np.max(d["time_us"]) == end_us
        n = -np.log(p0)
        floor = f["nbar_floor"]
        lifetime = f["time_constant_us"]
        shape = np.exp(-d["time_us"]/lifetime)
        amplitude = np.dot(shape, n-floor)/np.dot(shape, shape)
        for t, fmt in [(measured_times, "-"), (extrapolation_times, (0, (4, 2)))]:
            ax.plot(t, floor+amplitude*np.exp(-t/lifetime), color=color, ls=fmt, lw=1.45)
        ax.plot(d["time_us"], n, ls="none", marker=marker, ms=3.9,
                mfc="white", mec=color, mew=.8, zorder=4)

    # The report's on-resonance weak-coupling model at s=1, with a cold
    # readout mode and no additional pump-induced heating.
    decay = PLUTO.kappa_a + conversion_rate(PLUTO, PLUTO_G_KHZ)
    passive_floor = float(fits[fits["pump_scale"] == 0][0]["nbar_floor"])
    ideal_floor = steady_state(PLUTO, PLUTO_G_KHZ, passive_floor)
    t = np.geomspace(.2, 200, 380)
    ideal_n = ideal_floor+(1-ideal_floor)*np.exp(-decay*t)
    ax.plot(t, ideal_n, color=NAVY, ls=(0, (1.3, 1.8)), lw=1.7)

    ax.set(xscale="log", yscale="log", xlim=(.185, 202), ylim=(.019, 1.22),
           xlabel=r"Evacuation time ($\mu$s)", ylabel=r"Mean photon number, $\langle n\rangle$")
    ax.set_xticks([.2, 1, 10, 40, 100, 200], labels=["0.2", "1", "10", "40", "100", "200"])
    ax.set_yticks([.02, .05, .1, .2, .5, 1], labels=["0.02", "0.05", "0.1", "0.2", "0.5", "1"])
    ax.tick_params(which="minor", labelbottom=False, labelleft=False)
    ax.legend(handles=[
        Line2D([], [], color=INK, marker="o", mfc="white", ms=4, label=r"$A=0$"),
        Line2D([], [], color=AMBER, marker="^", mfc="white", ms=4, label=r"$A=0.5$"),
        Line2D([], [], color=NAVY, ls=(0, (1.3, 1.8)), label=r"$A=1$, ideal model"),
    ], loc="lower left", bbox_to_anchor=(.015, .034), labelspacing=.24,
       handlelength=2.2, borderpad=.25)
    return fig


FIGURES = {
    5: ("reset_regimes", figure5),
    6: ("device_comparison", figure6),
    7: ("pump_calibration", figure7),
    8: ("heating_map", figure8),
    9: ("evacuation", figure9),
    10: ("mean_photon_evacuation", figure10),
}


def render(number, out):
    """Draw one figure and write it to `out` as PDF and PNG. Returns the PDF path."""
    use()
    name, draw = FIGURES[number]
    fig = draw()
    path = out / f"qed_fig{number:02d}_{name}.pdf"
    fig.savefig(path, dpi=450, metadata={"CreationDate": None})
    fig.savefig(path.with_suffix(".png"), dpi=220)
    plt.close(fig)
    return path
