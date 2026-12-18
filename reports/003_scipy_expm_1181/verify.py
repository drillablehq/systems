#!/usr/bin/env python3
"""Standalone verifier for SYS-003 (SciPy 1.18.1 linalg.expm accuracy regression on decoupled diagonal entry)."""
from __future__ import annotations

import math
import numpy as np
import scipy
from scipy.linalg import expm


def main() -> None:
    print(f"SciPy version : {scipy.__version__}")
    results = {}
    for x in [2.0, 4.0, 5.0, 8.0, 16.0]:
        A = np.array([
            [x, 0.0, 0.0],
            [0.0, -1e-3, 1e-4],
            [0.0, 1e-4, -1e-3],
        ])
        val = float(expm(A)[0, 0])
        exact = math.exp(x)
        rel = abs(val - exact) / exact
        ulps = rel / (2.0 ** -53)
        results[x] = (rel, ulps)
        print(f"  x={x:4.1f}: rel_err={rel:.3e} ({ulps:8.1f} ULPs)")

    # Verify triangular control stays exact (0 ULPs)
    A_tri = np.array([[16.0, 0.0, 0.0], [0.0, -1e-3, 0.0], [0.0, 1e-4, -1e-3]])
    rel_tri = abs(float(expm(A_tri)[0, 0]) - math.exp(16.0)) / math.exp(16.0)
    assert rel_tri < 1e-14, f"Triangular control unexpected error: {rel_tri}"

    regressed = results[16.0][1] > 1000.0
    print(f"Triangular ctrl : rel_err={rel_tri:.3e}")
    print(f"1.18.1 regressed: {'YES (>1000 ULPs at x=16)' if regressed else 'NO (pre-1.18.1 or fixed)'}")


if __name__ == "__main__":
    main()
