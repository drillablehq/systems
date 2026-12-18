#!/usr/bin/env python3
"""Standalone verifier for SYS-002 (SciPy solve_ivp Radau t_eval O(1) interpolation error)."""
from __future__ import annotations

import math
import numpy as np
import scipy
from scipy.integrate import solve_ivp


def main() -> None:
    T = np.linspace(0.0, 10.0, 200)
    lam = 1e8

    sol_radau = solve_ivp(
        lambda t, y: np.array([-lam * (y[0] - math.cos(t)) - math.sin(t)]),
        (0.0, 10.0),
        np.array([1.0]),
        method="Radau",
        jac=lambda t, y: np.array([[-lam]]),
        rtol=1e-6,
        atol=1e-9,
        dense_output=True,
    )
    assert sol_radau.success
    mesh_err = float(np.max(np.abs(sol_radau.y[0] - np.cos(sol_radau.t))))
    dense_err = float(np.max(np.abs(sol_radau.sol(T)[0] - np.cos(T))))

    sol_bdf = solve_ivp(
        lambda t, y: np.array([-lam * (y[0] - math.cos(t)) - math.sin(t)]),
        (0.0, 10.0),
        np.array([1.0]),
        method="BDF",
        jac=lambda t, y: np.array([[-lam]]),
        t_eval=T,
        rtol=1e-6,
        atol=1e-9,
    )
    assert sol_bdf.success
    bdf_err = float(np.max(np.abs(sol_bdf.y[0] - np.cos(T))))
    assert bdf_err < 1e-5, f"BDF control failed: {bdf_err}"

    print(f"SciPy version      : {scipy.__version__}")
    print(f"Radau mesh_err     : {mesh_err:.3e} (steps={len(sol_radau.t)-1})")
    print(f"Radau t_eval_err   : {dense_err:.4f} (success={sol_radau.success})")
    print(f"BDF   t_eval_err   : {bdf_err:.3e} (success={sol_bdf.success})")
    print(f"O(1) Radau dense   : {'YES' if dense_err > 0.1 else 'NO (fixed or bounded)'}")


if __name__ == "__main__":
    main()
