![QEDReset: parametric release and fast reset of multiphoton quantum states in circuit QED](docs/assets/banner.png)

# QEDReset

[![CI](https://github.com/nelyasi/QEDReset/actions/workflows/ci.yml/badge.svg)](https://github.com/nelyasi/QEDReset/actions/workflows/ci.yml)

Data, models and figure code for the report *Parametric Release and Fast Reset of Multiphoton Quantum States in Circuit QED*, written for the course TRA200 at Chalmers University of Technology.

Long-lived microwave modes make good quantum memories but are slow to empty. Following [Pfaff et al.](https://doi.org/10.1038/nphys4143), we used two microwave pumps to convert photons from a SNAIL resonator into a lossy readout resonator, where they leave the chip. The pumps made the mode decay faster, but towards a hotter steady state, so we did not achieve a net reset.

## Results

| Quantity | Value | Source |
| --- | --- | --- |
| Largest conversion coupling, $g/2\pi$ | 18.7 kHz | Calibration, pump amplitude $A = 1$ |
| Speed-up allowed by the ideal model | at most 15 % | Model, $A = 1$ |
| Fitted speed-up with both pumps on | (38 ± 8) % | Measurement, $A = 0.5$ |
| Steady-state photon number, pumps off | 0.029 | Fit to measurement |
| Steady-state photon number, pumps on | 0.31 | Fit to measurement, $A = 0.5$ |

The measured speed-up is larger than conversion can explain, and the steady state rises instead of falling. Both are consistent with heating by the pumps.

## Figures

Select a figure to open the vector PDF.

| | |
| --- | --- |
| [![Reset regimes](figures/qed_fig05_reset_regimes.png)](figures/qed_fig05_reset_regimes.pdf)<br>**Figure 5.** Reset regimes for increasing coupling | [![Device comparison](figures/qed_fig06_device_comparison.png)](figures/qed_fig06_device_comparison.pdf)<br>**Figure 6.** Ideal model for the Pfaff device and ours |
| [![Pump calibration](figures/qed_fig07_pump_calibration.png)](figures/qed_fig07_pump_calibration.pdf)<br>**Figure 7.** Pump photons calibrated from the qubit Stark shift | [![Heating map](figures/qed_fig08_heating_map.png)](figures/qed_fig08_heating_map.pdf)<br>**Figure 8.** Modeled pump heating and the sweep settings |
| [![Evacuation](figures/qed_fig09_evacuation.png)](figures/qed_fig09_evacuation.pdf)<br>**Figure 9.** Measured evacuation of the SNAIL mode | [![Mean photon number](figures/qed_fig10_mean_photon_evacuation.png)](figures/qed_fig10_mean_photon_evacuation.pdf)<br>**Figure 10.** Mean photon number and the ideal model |

[Figure 3](figures/qed_fig03_device.png) shows the device and setup and is stored as a finished file.

## Chip animations

[![Animation of the evacuation sequence on the chip](docs/assets/evacuation.gif)](blender/animations/evacuation.mp4)

The evacuation sequence: prepare the SNAIL mode, switch on both pumps, then read out through the qubit. The [`blender/`](blender/README.md) folder has this and three other animations in full quality, together with the 3D chip model.

[![Cooling in the ideal model](figures/qed_fig11_bath_cooling.png)](figures/qed_fig11_bath_cooling.pdf)

**Figure 11.** Cooling in the ideal model without pump heating, rendered from the same chip model

## Quick start

Requires Python 3.10 or later.

```sh
git clone https://github.com/nelyasi/QEDReset.git
cd QEDReset
pip install -e .

qedreset verify          # check the data against its checksums
qedreset figures         # redraw Figures 5 to 10 into build/
qedreset figures 9 10    # redraw selected figures
```

The ideal model can also be used directly:

```python
from qedreset.model import PLUTO, PLUTO_G_KHZ, conversion_rate, steady_state

conversion_rate(PLUTO, PLUTO_G_KHZ) / PLUTO.kappa_a    # 0.148, the ideal speed-up
steady_state(PLUTO, PLUTO_G_KHZ, thermal=0.029)        # 0.025 photons
```

## Repository

| Path | Contents |
| --- | --- |
| [`data/figures/`](data/figures/README.md) | Measured and reconstructed tables, with provenance and checksums |
| [`figures/`](figures) | Figures as used in the report |
| [`blender/`](blender/README.md) | Chip model, Figure 11 scene and animations |
| [`src/qedreset/`](src/qedreset) | Ideal model, figure code and shared plotting style |
| [`docs/style.md`](docs/style.md) | Plotting style guide |
| [`docs/timeline.md`](docs/timeline.md) | Project plan |
| [`tests/`](tests) | Checks on the data, the model and the figures |

## Development

```sh
pip install -e ".[dev]"
ruff check .
pytest
```

The same checks run on GitHub for every pull request and every push to `main`.

## Authors

Cristiano Corona, Josefin Dejeborn Holmes and Seyed Navid Elyasi. Supervised by Dr. Axel Martin Eriksson.

To cite this work, use [`CITATION.cff`](CITATION.cff) or the *Cite this repository* button on GitHub.
