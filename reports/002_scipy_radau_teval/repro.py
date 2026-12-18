#!/usr/bin/env python3
"""Minimal 20-line reproducer for SYS-002: SciPy solve_ivp(method='Radau', t_eval=...) O(1) dense-output error."""
import math
import numpy as np
import scipy
from scipy.integrate import solve_ivp

print("SciPy:", scipy.__version__)
T = np.linspace(0.0, 10.0, 200)

for lam in [1e6, 1e8]:
    for method in ["Radau", "BDF", "LSODA"]:
        sol = solve_ivp(
            lambda t, y, L=lam: np.array([-L * (y[0] - math.cos(t)) - math.sin(t)]),
            (0.0, 10.0),
            np.array([1.0]),
            method=method,
            jac=lambda t, y, L=lam: np.array([[-L]]),
            t_eval=T,
            rtol=1e-6,
            atol=1e-9,
        )
        err = float(np.max(np.abs(sol.y[0] - np.cos(T))))
        print(f"lam={lam:.0e} {method:5s}: success={sol.success} nfev={sol.nfev:4d} max_err={err:.3e}")
