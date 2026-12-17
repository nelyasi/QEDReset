"""Ideal conversion model: two lossy modes coupled by a beam splitter.

Times are in microseconds and couplings g/2pi and linewidths kappa/2pi in kHz.
"""

from dataclasses import dataclass

import numpy as np
import qutip as qt


@dataclass(frozen=True)
class Device:
    """Lifetime of the mode to reset and linewidth of the output mode."""

    name: str
    lifetime_us: float
    output_khz: float

    @property
    def kappa_a(self):
        """Intrinsic decay rate of the storage mode, in inverse microseconds."""
        return 1 / self.lifetime_us

    @property
    def kappa_b(self):
        """Decay rate of the output mode, in inverse microseconds."""
        return 2 * np.pi * self.output_khz / 1000

    @property
    def critical_khz(self):
        """Critical coupling g_c/2pi = (kappa_b/2pi)/4."""
        return self.output_khz / 4


PFAFF = Device("Pfaff", 450, 663)
PLUTO = Device("Pluto", 13.7, 813)
PLUTO_G_KHZ = 18.7  # largest coupling reached, at pump amplitude A = 1


def conversion_rate(device, g_khz):
    """Weak-coupling conversion rate kappa_eff = 4 g^2 / kappa_b, in inverse microseconds."""
    return 4 * (2 * np.pi * g_khz / 1000) ** 2 / device.kappa_b


def steady_state(device, g_khz, thermal):
    """Mean photon number balancing the intrinsic bath and an empty output mode."""
    return device.kappa_a * thermal / (device.kappa_a + conversion_rate(device, g_khz))


def population(time, device, g_khz):
    """P(1) of the storage mode after starting in one photon, integrated with QuTiP."""
    a = qt.tensor(qt.destroy(2), qt.qeye(2))
    b = qt.tensor(qt.qeye(2), qt.destroy(2))
    state = qt.tensor(qt.basis(2, 1), qt.basis(2, 0))
    hamiltonian = 2 * np.pi * g_khz / 1000 * (a.dag() * b + a * b.dag())
    result = qt.mesolve(hamiltonian, state, np.r_[0, time],
                        [np.sqrt(device.kappa_a) * a, np.sqrt(device.kappa_b) * b],
                        e_ops=[a.dag() * a],
                        options={"atol": 1e-11, "rtol": 1e-9, "nsteps": 25000})
    return np.asarray(result.expect[0][1:])
