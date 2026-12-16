# Data for the TRA200 report

This directory accompanies *Parametric Release and Fast Reset of Multiphoton Quantum States in Circuit QED*. The CSV files contain measured arrays, archived fit outputs, and reconstructed model data.

| Report figure | Files and provenance |
| --- | --- |
| 5. Reset regimes | [Simulation curves](fig05_reconstructed_simulation.csv) reconstructed at the five coupling values in the figure using the Pfaff device parameters in the report. |
| 6. Pfaff versus Pluto | [Population curves](fig06_reconstructed_simulation.csv) and [ideal speed-up](fig06_reconstructed_speedup.csv) reconstructed on resonance for the reported device parameters. |
| 7. Stark calibration | [Measured qubit-response grids](fig07_spectra.csv), [archived line centres](fig07_archived_line_centres.csv), and [archived automatic fits](fig07_archived_fits.csv) from the 1 December 2026 10:28:21 run, at a common detuning of +60 MHz. Empty fields denote unavailable automatic results. The resonator-pump slope quoted in the report came from a separate reading of the spectrum. |
| 8. Pump heating | [Pump-only measurements](fig08_heating_measurements.csv) from 25 November 2026, [40 MHz build-up fit](fig08_buildup_fit.csv), [reconstructed heating map](fig08_reconstructed_model_grid.csv), and [evacuation sweep settings](fig08_evacuation_sweep_settings.csv). |
| 9. Evacuation | [Measured population estimates](fig09_evacuation_populations.csv) and [archived fit summary](fig09_archived_fits.csv) for the 1 December 2026 11:09:24 run (3,000 averages) and the 11:05:14 check (500 averages). |
| 10. Mean photon number | Uses the 3,000-average rows of the Figure 9 tables for pump amplitudes 0 and 0.5, converted with ⟨n⟩ = −ln P(0). The ideal curve is computed in [`figures.py`](../../src/qedreset/figures.py). |

The measured tables preserve the experiment's post-processed values. They include the spectroscopic response as stored by the acquisition software and the recorded population estimates. The evacuation rows for pump scales 0.75 and 1 retain the unphysical readout estimates and are flagged as excluded. Their fit fields are blank. The reported late-time sum uses the last four samples in each row.

The Figure 5 and 6 tables were regenerated using the single-excitation lossy two-mode model, with the same reported lifetimes, output decay rates and coupling settings. The files give matrix-exponential results and independently time-integrated amplitudes converted to probabilities. They are reconstructions of the model, with a new sampling grid, and the numerical column comes from SciPy integration. The Figure 6 speed-up uses the weak-coupling expression and a log-linear fit to the reconstructed numerical population from 5 to 50 µs.

The Figure 8 model grid uses the report's steady-state heating equation and weak-coupling conversion expression. Its heating coefficient is inferred from the reported safe-zone boundary near 0.05 cavity-pump photons at negligible conversion. The grid provides an approximate reconstruction. The source measurements and extracted readout columns are available independently in the measurements CSV.

## Provenance and regeneration

[Source manifest](source_manifest.csv) gives individual archive member paths and SHA-256 digests for every selected HDF5 run. The exported CSVs contain the relevant arrays and measurement settings. The original acquisition archive is retained separately from this repository.

With the original `data.zip`, run from the repository root:

```sh
pip install -e ".[archive]"
python data/figures/build_datasets.py /path/to/data.zip
(cd data/figures && shasum -a 256 -c SHA256SUMS)
```

[SHA256SUMS](SHA256SUMS) records the digests of the archived CSVs. Floating-point results of regenerated fits and simulations may differ slightly across dependency versions.
