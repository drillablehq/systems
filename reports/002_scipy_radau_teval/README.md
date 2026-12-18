# SYS-002 — SciPy `solve_ivp(method="Radau", t_eval=...)` Silent `O(1)` Interpolation Error on Stiff Forced ODEs

- **ID:** `SYS-002` | **Target:** `scipy.integrate.solve_ivp(..., method="Radau")` (`SciPy 1.13.1` – `1.18.1`)
- **Upstream Issue:** [scipy/scipy#27263](https://github.com/scipy/scipy/issues/27263) (`2026-12-18`)
- **Minimal Reproducer:** [repro.py](repro.py) | **Standalone Verifier:** [verify.py](verify.py)

---

## Summary
On stiff forced ODEs with an exact smooth solution (such as the 1D Prothero–Robinson problem `y' = -lam * (y - cos(t)) - sin(t)`, `y(0) = 1`, exact `y(t) = cos(t)`), calling `solve_ivp(..., method="Radau", t_eval=...)` or evaluating `sol.sol(t)` with `dense_output=True` returns `success=True` with **`O(1)` interpolation error** (`0.177` at `lam=1e6`, **`1.476`** at `lam=1e8` on a function bounded in `[-1, 1]`, at `rtol=1e-6, atol=1e-9`), while `method="BDF"` (`2.79e-7`) and `method="LSODA"` (`5.39e-7`) pass cleanly.

At internal mesh points (`sol.y` without `t_eval`), `Radau` meets tolerance (`6.06e-7` at `lam=1e6`, `2.38e-8` at `lam=1e8`). Because `Radau`'s stiff endpoint error filter scales down by `(I - h * gamma * J)^(-1)`, the solver takes only `6–8` very large steps across `[0, 10]`, leaving its cubic collocation polynomial (`RadauDenseOutput`) with `O(1)` error between mesh points.

**Scope note:** Hairer's original Fortran `RADAU5` exhibits the same dense-output behavior on `47/54` cases in our benchmark, so this is not solely a SciPy porting bug (though `radau.py` also differs from `radau5.f` on the `2/3` tolerance transform and skipping the second stabilized error solve on the first step).

## Measured Results (`rtol=1e-6, atol=1e-9`)

| Method | `lam` | `success` | `nfev` | Internal Mesh Error | `t_eval` / Dense Max Error |
|---|---:|---|---:|---:|---:|
| `Radau` | `1e6` | `True` | `58` | `6.06e-7` | **`1.77e-1`** |
| `Radau` | `1e8` | `True` | `44` | `2.38e-8` | **`1.48e+0`** |
| `BDF` | `1e6` | `True` | `252` | — | **`2.79e-7`** |
| `LSODA` | `1e6` | `True` | `451` | — | **`5.39e-7`** |

## Reproduce Locally

```bash
python3 repro.py
```
