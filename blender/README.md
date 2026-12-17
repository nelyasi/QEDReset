# Blender models and animations

## Chip model

[`SNAIL_Chip_3D.blend`](SNAIL_Chip_3D.blend) is the 3D model of the chip: the niobium film, the two resonators, the transmon, the SNAIL, studio lighting and five cameras. Figure 3(a) uses the view of `CAM_01_Overview`.

## Figure 11

[`bath_cooling.blend`](bath_cooling.blend) is the hot and cold bath scene, built from the chip model in the Figure 3 view. [`bath_cooling.png`](bath_cooling.png) is the full-resolution render without labels. To rebuild the figure from the repository root:

```sh
pip install bpy opencv-python-headless pillow

python blender/render_bath_cooling.py --out build/bath_cooling.png
python blender/label_bath_cooling.py build/bath_cooling.png build/qed_fig11_bath_cooling.pdf
```

The `bpy` package needs the Python version it was built for. Version 5.3.1 was used here with Python 3.13. A full-resolution render on two CPU cores takes about 20 minutes; `--scale 0.5 --samples 32` gives a quick preview.

## Animations

The chip animations from the final presentation, at 1920 × 1080 and about 20 seconds each.

| File | Shows |
| --- | --- |
| [`cavity_pump_calibration.mp4`](animations/cavity_pump_calibration.mp4) | Qubit Stark shift with the cavity pump on |
| [`resonator_pump_calibration.mp4`](animations/resonator_pump_calibration.mp4) | Qubit Stark shift with the resonator pump on |
| [`evacuation.mp4`](animations/evacuation.mp4) | Displacement, evacuation with both pumps, and readout |
| [`bath_cooling.mp4`](animations/bath_cooling.mp4) | Cooling of the SNAIL mode by the cold readout mode |

The cooling animation illustrates the ideal process and was not measured. Its labels end at a mean photon number of 0.012, while the model in the report gives 0.025. Use the value from the report.
