# Plotting style

Every figure uses the settings in [`qedreset.style`](../src/qedreset/style.py), so a new plot matches the report without manual tuning.

```python
import matplotlib.pyplot as plt
from qedreset.style import NAVY, heading, style, use

use()
fig, ax = plt.subplots(figsize=(4.5, 2.9))
style(ax)
heading(ax, "a", "Single-photon population")
ax.plot([0, 1, 2], [1, 0.4, 0.1], color=NAVY)
```

## Colors

| Name | Hex | Series marker |
| --- | --- | --- |
| `INK` | `#222831` | circle |
| `NAVY` | `#0072B2` | square |
| `TEAL` | `#008B6B` | diamond |
| `PLUM` | `#A54390` | triangle down |
| `AMBER` | `#C47A00` | triangle up |
| `SLATE` | `#564B84` | pentagon |
| `RUST` | `#D6482B` | hexagon |

Use them in this order for a series. `RESPONSE` is the colormap for measured qubit response and `HEAT` is the one for modeled heating.

## Rules

- **Separate series by more than color.** Change the marker or dash as well, so the figure still reads in greyscale.
- **Show measurements as open markers and models as lines.** Use dashes where a fit extends beyond the data.
- **Set the figure to its printed width.** Full text width is 6.3 inches, which keeps 8.5 to 10.5 pt text readable on the page.
- **Put units in the axis label**, in parentheses.
- **Use Arial.** Liberation Sans has the same metrics and is used where Arial is missing.
