import numpy as np

from qedreset.data import load, verify


def test_archived_tables_match_their_checksums():
    result = verify()
    assert len(result) == 13
    assert all(result.values()), [name for name, ok in result.items() if not ok]


def test_evacuation_numbers_quoted_in_the_report():
    fits = load("fig09_archived_fits.csv", strings=True)
    fits = fits[fits["averages"] == 3000]
    off, half = (fits[fits["pump_scale"] == a][0] for a in (0, 0.5))
    assert np.isclose(off["nbar_floor"], 0.029, atol=5e-4)
    assert np.isclose(half["nbar_floor"], 0.31, atol=5e-3)
    assert np.isclose(off["time_constant_us"] / half["time_constant_us"], 1.38, atol=5e-3)
