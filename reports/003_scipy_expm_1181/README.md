# SYS-003 — SciPy `1.18.1` `linalg.expm` Accuracy Regression (`~18,569 ULPs` on Decoupled Diagonal Entry)

- **ID:** `SYS-003` | **Target:** `scipy.linalg.expm` (`SciPy 1.18.1` C `matrix_exponential` implementation)
- **Status:** Fixed on SciPy `main` via [PR #26867](https://github.com/scipy/scipy/pull/26867) (verified `2026-12-18` on `2.1.0.dev0+git20261217.fff2bfe`: `1.9 ULPs` at `x=16`); still reproduces on released `SciPy 1.18.1`.
- **Upstream Issue:** [scipy/scipy#27267](https://github.com/scipy/scipy/issues/27267) (`2026-12-18`)
- **Minimal Reproducer:** [repro.py](repro.py) | **Standalone Verifier:** [verify.py](verify.py)

---

## Summary
While auditing `scipy.linalg.expm` on real Harwell-Boeing / SuiteSparse matrices (`HB/lns_131`, `HB/fs_183_1`, `HB/fs_183_3` scaled to `||A||_1 = 16`, hitting `> 1,000x` normwise contract error across `15` SuiteSparse sources even after `matrix_balance`), we isolated a **`~9,800x` accuracy regression in SciPy `1.18.1`** compared to SciPy `1.13.1`.

It reduces to a **3×3 symmetric block-diagonal matrix** where entry `(0, 0)` is completely decoupled, so `expm(A)[0, 0]` must equal `math.exp(x)`:

```python
A = np.array([
    [x, 0.0, 0.0],
    [0.0, -1e-3, 1e-4],
    [0.0, 1e-4, -1e-3],
])
```

## Measured Comparison (`expm(A)[0, 0]` vs `math.exp(x)`)

| `x` | SciPy `1.13.1` (`rel_err` / ULPs) | SciPy `1.18.1` (`rel_err` / ULPs) | SciPy `main` (`2.1.0.dev0`, `#26867`) | `1.18.1` Regression |
|---:|---:|---:|---:|---:|
| `2.0` | `1.20e-16` (`1.1 ULPs`) | `1.20e-16` (`1.1 ULPs`) | `1.20e-16` (`1.1 ULPs`) | `1.0x` |
| `4.0` | `0.00e+00` (`0.0 ULPs`) | **`5.16e-13` (`4,643 ULPs`)** | `0.00e+00` (`0.0 ULPs`) | exact -> 4,643 ULPs |
| `5.0` | `2.68e-15` (`24.1 ULPs`) | `3.14e-14` (`283 ULPs`) | `2.68e-15` (`24.1 ULPs`) | `11.7x` |
| `8.0` | `1.53e-16` (`1.4 ULPs`) | **`1.03e-12` (`9,285 ULPs`)** | `1.53e-16` (`1.4 ULPs`) | **`6,756x` worse** |
| `16.0` | `2.10e-16` (`1.9 ULPs`) | **`2.06e-12` (`18,569 ULPs`)** | `2.10e-16` (`1.9 ULPs`) | **`9,836x` worse** |

Making the 2×2 block triangular (`A[1, 2] = 0`) restores `0 ULPs` in `1.18.1` via the triangular fast path. On non-triangular inputs, `x = 4, 8, 16` all scale down to `4.0` (`x / 2^s = 4.0`) and lose ~4 digits (growing linearly with `2^s`), while `x = 5.0` is `16x` more accurate — pointing to a Padé degree or `theta` threshold mismatch around `4.0` in the new C `matrix_exponential` implementation.

## Reproduce Locally

```bash
python3 repro.py
```
