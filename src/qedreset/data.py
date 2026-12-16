"""Access to the archived CSV tables and their checksums."""

import hashlib
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("QEDRESET_DATA", ROOT / "data" / "figures"))


def load(name, strings=False):
    """Read one table as a structured array. Set `strings` for tables with text columns."""
    return np.genfromtxt(DATA / name, names=True, delimiter=",", encoding="utf-8",
                         dtype=None if strings else float)


def verify():
    """Compare every archived table with SHA256SUMS. Returns {file name: matches}."""
    result = {}
    for line in (DATA / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        path = DATA / name
        result[name] = (path.is_file()
                        and hashlib.sha256(path.read_bytes()).hexdigest() == digest)
    return result
