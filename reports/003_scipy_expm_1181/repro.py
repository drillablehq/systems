#!/usr/bin/env python3
"""Minimal 15-line reproducer for SYS-003: SciPy 1.18.1 linalg.expm ~18,569-ULP accuracy regression."""
import math
import numpy as np
import scipy
from scipy.linalg import expm

print("SciPy:", scipy.__version__)
for x in [2.0, 4.0, 5.0, 8.0, 16.0]:
    A = np.array([
        [x, 0.0, 0.0],
        [0.0, -1e-3, 1e-4],
        [0.0, 1e-4, -1e-3],
    ])
    val = expm(A)[0, 0]
    exact = math.exp(x)
    rel = abs(val - exact) / exact
    print(f"x={x:4.1f}: rel_err={rel:.3e} ({rel / 2**-53:.1f} ULPs)")
