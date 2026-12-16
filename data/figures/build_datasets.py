"""Export report datasets from the Pluto archive and reconstruct the published models."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

import h5py
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import curve_fit

FIGURES = Path(__file__).resolve().parent
DATA_ROOT = "data/pluto_SNAIL/2026"
CAVITY_LIFETIME_US = 13.7
PLUTO_OUTPUT_RATE = 2 * np.pi * 0.813  # angular rate in inverse microseconds
PFAFF_OUTPUT_RATE = 2 * np.pi * 0.663
CAVITY_PHOTONS_AT_FULL_DAC = 22.6
OUTPUT_PHOTONS_AT_FULL_DAC = 27.6
PUMP_SCALES = [0, 0.07, 0.15, 0.3, 0.5, 0.75, 1]
G_MAX_MHZ = 0.0025 * np.sqrt(CAVITY_PHOTONS_AT_FULL_DAC * 0.6**2
                              * OUTPUT_PHOTONS_AT_FULL_DAC * 0.5**2)


def table(name, header, rows):
    with (FIGURES / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        for row in rows:
            writer.writerow(
                "" if isinstance(value, (float, np.floating)) and not np.isfinite(value)
                else format(value, ".14g") if isinstance(value, (float, np.floating))
                else value
                for value in row
            )


def source(archive, member, manifest, label):
    content = archive.read(member)
    manifest.append((label, member, hashlib.sha256(content).hexdigest()))
    return h5py.File(io.BytesIO(content), "r")


def metadata(file, experiment):
    config = json.loads(file["config"][()])
    settings = config["settings"][f"ResetCavityTwoTone4WM{experiment}Settings"]
    detuning = config["parameters"]["reset_cavity_two_tone_4wm_common_detuning"]
    return detuning / 1e6, settings


def stark(archive, manifest):
    member = f"{DATA_ROOT}/12/Data_1201/pluto_SNAIL_R1_ResetCavityTwoTone4WMPumpStark_2026-12-01_10h28m21s.hdf5"
    with source(archive, member, manifest, "Figure 7") as file:
        detuning, settings = metadata(file, "PumpStark")
        assert detuning == 60 and settings["num_averages"] == 500
        p = file["post_processed"]
        spectrum, centres, fits = [], [], []
        for pump, channel in [("cavity", "cav"), ("resonator", "res")]:
            amplitudes = p[f"pump_amplitudes/{channel}"][:]
            probe = p["probe_detunings"][:] / 1e6
            response = p[f"spec_maps/{channel}"][:]
            peaks = p[f"peak_freqs/{channel}"][:] / 1e6
            assert response.shape == (len(amplitudes), len(probe))
            for amplitude, values, peak in zip(amplitudes, response, peaks, strict=True):
                spectrum.extend((pump, amplitude, frequency, signal)
                                for frequency, signal in zip(probe, values, strict=True))
                centres.append((pump, amplitude, peak))
            offset, slope, error = p[f"stark_per_pump/{channel}"][:] / 1e6
            fits.append((pump, offset, slope, error, "converged" if np.isfinite(slope) else "failed"))
        assert abs(fits[0][2] + 69.2887) < 0.001 and fits[1][-1] == "failed"
    table("fig07_spectra.csv", ["pump", "dac_amplitude", "probe_detuning_mhz", "qubit_response"], spectrum)
    table("fig07_archived_line_centres.csv", ["pump", "dac_amplitude", "peak_detuning_mhz"], centres)
    table("fig07_archived_fits.csv", ["pump", "offset_mhz", "slope_mhz_per_dac_squared",
                                    "slope_error_mhz_per_dac_squared", "automatic_fit"], fits)


def evacuation(archive, manifest):
    rows, fits = [], []
    for stamp, averages in [("11h09m24s", 3000), ("11h05m14s", 500)]:
        run = f"2026-12-01_{stamp}"
        member = f"{DATA_ROOT}/12/Data_1201/pluto_SNAIL_R1_ResetCavityTwoTone4WMEvacuation_{run}.hdf5"
        with source(archive, member, manifest, "Figure 9" if averages == 3000 else "500-average check") as file:
            detuning, settings = metadata(file, "Evacuation")
            assert detuning == 60 and settings["num_averages"] == averages
            p = file["post_processed"]
            scales, time = p["amplitudes"][:], p["durations"][:] * 1e6
            p0, p1 = p["pop_maps/0"][:], p["pop_maps/1"][:]
            rates, errors, floors = (p[key][:] for key in ("rate_vs_amp", "rate_vs_amp_err", "nbar_floor"))
            assert p0.shape == p1.shape == (7, 20) and np.allclose(scales, PUMP_SCALES)
            for i, scale in enumerate(scales):
                status = "excluded_readout_corruption" if scale >= 0.75 else "included"
                for time_us, vacuum, one in zip(time, p0[i], p1[i], strict=True):
                    rows.append((run, averages, scale, time_us, vacuum, one, vacuum + one, status))
                late_sum = np.mean(p0[i, -4:] + p1[i, -4:])
                included = i < 5
                fits.append((run, averages, scale, rates[i] if included else np.nan,
                             errors[i] if included else np.nan, 1e6 / rates[i] if included else np.nan,
                             floors[i] if included else np.nan, late_sum, status))
            if averages == 3000:
                assert np.allclose(1e6 / rates[:5], [12.37, 12.50, 12.05, 10.97, 8.99], atol=0.006)
                assert np.allclose((p0 + p1)[-2:, -4:].mean(axis=1), [1.15, 1.83], atol=0.006)
    table("fig09_evacuation_populations.csv", ["run", "averages", "pump_scale", "time_us",
          "reported_p0", "reported_p1", "reported_p0_plus_p1", "analysis_status"], rows)
    table("fig09_archived_fits.csv", ["run", "averages", "pump_scale", "rate_per_s",
          "archived_rate_error_per_s", "time_constant_us", "nbar_floor", "mean_p0_plus_p1_last_four",
          "analysis_status"], fits)


def heating(archive, manifest):
    rows, buildup = [], []
    prefix = f"{DATA_ROOT}/11/Data_1125/"
    for member in sorted(archive.namelist()):
        if not (member.startswith(prefix) and "4WMPumpReadout" in member and member.endswith(".hdf5")):
            continue
        with source(archive, member, manifest, "Figure 8 inputs") as file:
            detuning, settings = metadata(file, "PumpReadout")
            p = file["post_processed"]
            cases, waits, a, b = (p[key][:] for key in ("cases", "waits", "a", "b"))
            time_us = settings["pump_duration"] * 1e6
            for i, (cavity, resonator) in enumerate(cases):
                for j, wait in enumerate(waits):
                    q = np.clip(a[i, j], 0, 0.45)
                    p0 = np.clip((b[i, j] - q) / (1 - 2 * q), 1e-3, 1)
                    nbar = 1 / p0 - 1
                    rows.append((Path(member).stem, detuning, settings["num_averages"], time_us, wait * 1e6,
                                 cavity, resonator, a[i, j], b[i, j], p0, nbar))
                    if "_14h47m" in member and np.isclose(cavity, 0.3) and resonator == 0:
                        buildup.append((time_us, nbar))
    assert len(buildup) == 6 and len(rows) > 40
    times, nbar = np.array(sorted(buildup)).T
    fit, _ = curve_fit(lambda t, nss, tau: nss * -np.expm1(-t / tau), times, nbar, p0=(1, 10))
    assert np.allclose(fit, [1.09, 10.83], atol=0.01)
    table("fig08_heating_measurements.csv", ["run", "pump_detuning_mhz", "averages",
          "pump_duration_us", "post_pump_wait_us", "cavity_pump_dac", "resonator_pump_dac",
          "qubit_readout_a", "selective_readout_b", "corrected_p0", "thermal_nbar"], rows)
    table("fig08_buildup_fit.csv", ["nbar_steady_state", "time_constant_us"], [fit])

    # The paper reports the safe boundary at about 0.05 photons at negligible conversion.
    # This fixes h/Gamma_a approximately; the original map generator was unavailable.
    k_a = 1 / CAVITY_LIFETIME_US
    h_per_us = k_a * 0.01 / 0.05
    grid, sweep = [], []
    for n_a in np.geomspace(1e-3, 30, 101):
        for n_b in np.geomspace(0.1, 300, 101):
            gamma_conv = 4 * (2 * np.pi * 0.0025)**2 * n_a * n_b / PLUTO_OUTPUT_RATE
            grid.append((n_a, n_b, h_per_us * n_a / (k_a + gamma_conv), gamma_conv / k_a * 100))
    for scale in PUMP_SCALES[1:]:
        sweep.append((scale, CAVITY_PHOTONS_AT_FULL_DAC * (0.6 * scale)**2,
                      OUTPUT_PHOTONS_AT_FULL_DAC * (0.5 * scale)**2))
    table("fig08_reconstructed_model_grid.csv", ["cavity_pump_photons", "resonator_pump_photons",
          "model_excess_nbar", "ideal_speedup_percent"], grid)
    table("fig08_evacuation_sweep_settings.csv", ["pump_scale", "cavity_pump_photons",
          "resonator_pump_photons"], sweep)


def single_photon(time, lifetime_us, output_rate, g_mhz):
    # The single-excitation amplitudes obey the two lossy-mode equations.
    g = 2 * np.pi * g_mhz
    matrix = np.array([[-0.5 / lifetime_us, -1j * g], [-1j * g, -0.5 * output_rate]])
    exact = np.array([abs(expm(matrix * t)[0, 0])**2 for t in time])
    numerical = solve_ivp(lambda _, state: matrix @ state, (0, time[-1]),
                          np.array([1 + 0j, 0j]), t_eval=time, method="DOP853",
                          rtol=2e-10, atol=1e-12)
    if not numerical.success:
        raise RuntimeError(numerical.message)
    integrated = abs(numerical.y[0])**2
    assert np.max(abs(exact - integrated)) < 1e-7
    return exact, integrated


def simulations():
    time = np.linspace(0, 5, 501)
    rows = []
    for g_khz in (0, 24, 49, 195, 332):
        exact, numerical = single_photon(time, 450, PFAFF_OUTPUT_RATE, g_khz / 1000)
        rows.extend(zip(np.full(len(time), g_khz), time, exact, numerical, strict=True))
    table("fig05_reconstructed_simulation.csv", ["g_over_2pi_khz", "time_us",
          "analytic_storage_p1", "numerical_storage_p1"], rows)

    time = np.geomspace(0.05, 3000, 560)
    rows = []
    for device, lifetime, output_rate, setting, g_mhz in [
        ("Pfaff", 450, PFAFF_OUTPUT_RATE, "pumps_off", 0),
        ("Pfaff", 450, PFAFF_OUTPUT_RATE, "critical", 0.663 / 4),
        ("Pluto", CAVITY_LIFETIME_US, PLUTO_OUTPUT_RATE, "pumps_off", 0),
        ("Pluto", CAVITY_LIFETIME_US, PLUTO_OUTPUT_RATE, "full_scale", G_MAX_MHZ),
    ]:
        exact, numerical = single_photon(time, lifetime, output_rate, g_mhz)
        rows.extend((device, setting, g_mhz * 1000, t, a, b)
                    for t, a, b in zip(time, exact, numerical, strict=True))
    table("fig06_reconstructed_simulation.csv", ["device", "setting", "g_over_2pi_khz", "time_us",
          "analytic_storage_p1", "numerical_storage_p1"], rows)
    rows = []
    time = np.linspace(5, 50, 91)
    for scale in np.linspace(0, 1, 101):
        g_mhz = G_MAX_MHZ * scale**2
        induced_rate = 4 * (2 * np.pi * g_mhz)**2 / PLUTO_OUTPUT_RATE
        _, numerical = single_photon(time, CAVITY_LIFETIME_US, PLUTO_OUTPUT_RATE, g_mhz)
        fitted_rate = -np.polyfit(time, np.log(numerical), 1)[0]
        rows.append((scale, g_mhz * 1000, 100 * induced_rate * CAVITY_LIFETIME_US,
                     100 * (fitted_rate * CAVITY_LIFETIME_US - 1)))
    assert np.isclose(rows[-1][2], 15, atol=0.3)
    table("fig06_reconstructed_speedup.csv", ["pump_scale", "g_over_2pi_khz",
          "weak_coupling_speedup_percent", "numerical_tail_fit_speedup_percent"], rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Local path to the laboratory data.zip")
    args = parser.parse_args()
    manifest = []
    with ZipFile(args.archive) as archive:
        stark(archive, manifest)
        heating(archive, manifest)
        evacuation(archive, manifest)
    simulations()
    table("source_manifest.csv", ["used_for", "archive_member", "source_sha256"], manifest)
    outputs = sorted(FIGURES.glob("*.csv"))
    (FIGURES / "SHA256SUMS").write_text(
        "".join(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in outputs),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
