import numpy as np
import pytest

from qedreset.data import load
from qedreset.model import PFAFF, PLUTO, PLUTO_G_KHZ, conversion_rate, population, steady_state


@pytest.mark.parametrize("g_khz", [0, 24, 49, 195, 332])
def test_qutip_reproduces_archived_curves(g_khz):
    table = load("fig05_reconstructed_simulation.csv")
    curve = table[table["g_over_2pi_khz"] == g_khz][10::49]
    assert np.allclose(population(curve["time_us"], PFAFF, g_khz),
                       curve["analytic_storage_p1"], atol=1e-6)


def test_heating_map_uses_the_weak_coupling_rate():
    grid = load("fig08_reconstructed_model_grid.csv")[::997]
    g_khz = 2.5 * np.sqrt(grid["cavity_pump_photons"] * grid["resonator_pump_photons"])
    speedup = 100 * conversion_rate(PLUTO, g_khz) / PLUTO.kappa_a
    assert np.allclose(speedup, grid["ideal_speedup_percent"], rtol=1e-6)


def test_ideal_numbers_quoted_in_the_report():
    assert np.isclose(PFAFF.critical_khz, 166, atol=0.5)
    assert np.isclose(conversion_rate(PLUTO, PLUTO_G_KHZ) / PLUTO.kappa_a, 0.15, atol=5e-3)
    assert np.isclose(steady_state(PLUTO, PLUTO_G_KHZ, 0.029), 0.025, atol=5e-4)
