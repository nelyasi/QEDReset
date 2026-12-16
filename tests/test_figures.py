import matplotlib
import pytest

matplotlib.use("Agg")

from qedreset.figures import FIGURES, render  # noqa: E402
from qedreset.timeline import render as render_timeline  # noqa: E402


@pytest.mark.parametrize("number", FIGURES)
def test_figure_renders(number, tmp_path):
    pdf = render(number, tmp_path)
    assert pdf.read_bytes().startswith(b"%PDF")
    assert pdf.with_suffix(".png").stat().st_size > 10_000


def test_timeline_renders(tmp_path):
    assert render_timeline(tmp_path).read_bytes().startswith(b"%PDF")
