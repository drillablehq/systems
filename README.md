# Drillable Systems Findings (`github.com/drillablehq/systems`)

[![Verify Systems Reproducers](https://github.com/drillablehq/systems/actions/workflows/verify.yml/badge.svg)](https://github.com/drillablehq/systems/actions/workflows/verify.yml)

Minimal, self-contained bug reproducers, performance regressions, and verification receipts for production software systems — reported upstream first, then documented here with zero external data dependencies.

---

## Published Systems Findings (`registry.json`)

| ID | Target | Finding | Measured Impact | Upstream Thread | Reproducer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`SYS-001`** | **SQLite `3.47.0 – 3.56.0` trunk** | [`termCanDriveIndex()` drops already-indexed join columns from multi-column automatic indexes](reports/001_sqlite_18970dac1/README.md) | `0.070s -> 33.09s` (**`471x` slower** on trunk `8a1d77e8ea`) | [SQLite Forum](https://sqlite.org/forum/forumpost/3bd15b7376e4cfec2756c0428981e0b53c59d65e059624f6f810675a912570d0) | [`repro.sql`](reports/001_sqlite_18970dac1/repro.sql) / [`verify.py`](reports/001_sqlite_18970dac1/verify.py) |
| **`SYS-002`** | **SciPy `1.13.1 – 1.18.1`** | [`solve_ivp(method="Radau", t_eval=...)` silently returns `O(1)` interpolation error on stiff forced ODEs](reports/002_scipy_radau_teval/README.md) | `1.48` error on `cos(t)` at `rtol=1e-6` (`BDF`: `2.79e-7`) | [scipy#27263](https://github.com/scipy/scipy/issues/27263) | [`repro.py`](reports/002_scipy_radau_teval/repro.py) / [`verify.py`](reports/002_scipy_radau_teval/verify.py) |
| **`SYS-003`** | **SciPy `1.18.1`** | [`linalg.expm` accuracy regression (`~18,569 ULPs` on decoupled 3×3 symmetric matrix; fixed on `main` via `#26867`)](reports/003_scipy_expm_1181/README.md) | **`9,836x` worse** on `1.18.1` (`1.9 -> 18,569 ULPs`; fixed on `main`) | [scipy#27267](https://github.com/scipy/scipy/issues/27267) | [`repro.py`](reports/003_scipy_expm_1181/repro.py) / [`verify.py`](reports/003_scipy_expm_1181/verify.py) |
| **`SYS-004`** | **WebKit JSC (Safari & trunk)** | [`String.prototype.replace` ignores and fails to update/reset `lastIndex` on sticky (`/y`) RegExps](reports/004_webkit_jsc_sticky_replace/README.md) | `"ba".replace(/a/y, "X")` at `lastIndex=1` -> `"ba", 1` (expected `"bX", 2`); `0/4,502` `test262` recall | [WebKit#336791](https://bugs.webkit.org/show_bug.cgi?id=336791) · [test262#5241](https://github.com/tc39/test262/pull/5241) | [`repro.js`](reports/004_webkit_jsc_sticky_replace/repro.js) / [`verify.py`](reports/004_webkit_jsc_sticky_replace/verify.py) |
| **`SYS-005`** | **ripgrep `16.0.0` (`globset` HEAD)** | [`parse_class()` ignores backslash escapes inside bracket expressions (`[a\-z]`, `[\]]`) in `.gitignore`](reports/005_ripgrep_globset_class_escape/README.md) | `[a\-z].txt` turns into ASCII range `\`..`z` (silently hiding `m.txt`/`_.txt` while failing to ignore `-.txt`); `git` & `pathspec` pass `7/7` | [ripgrep#3668](https://github.com/BurntSushi/ripgrep/issues/3668) | [`repro.sh`](reports/005_ripgrep_globset_class_escape/repro.sh) / [`verify.py`](reports/005_ripgrep_globset_class_escape/verify.py) |
| **`SYS-006`** | **stalwartlabs/mail-auth (`f5e8ac08`)** | [`SPFParser::parse_macro` accepts RFC 7208 §7.1 syntax errors (`%{d0}`, unclosed `%{d`, out-of-order transformers)](reports/006_stalwart_mail_auth_spf_macros/README.md) | `7/7` invalid macros (`%{d0}`, `%{d`, `%{dr2}`, `%{d2.r3}` -> `num_parts=23`, `%{drr}`) silently expand instead of `PermError` | [mail-auth#78](https://github.com/stalwartlabs/mail-auth/issues/78) | [`repro.rs`](reports/006_stalwart_mail_auth_spf_macros/repro.rs) / [`verify.py`](reports/006_stalwart_mail_auth_spf_macros/verify.py) |
| **`SYS-007`** | **kewisch/ical.js (`e6b2e619`)** | [`expand_year_days()` silently drops `BYWEEKNO` when combined with `BYMONTH` in `FREQ=YEARLY`](reports/007_ical_js_byweekno_bymonth/README.md) | `BYWEEKNO=1;BYMONTH=1` emits ISO Week 2 `2020-01-06`; disjoint `BYWEEKNO=20;BYMONTH=1` emits all Jan Mondays; minimal fix PR (`+9/-39` LOC, 7 tests) | [ical.js#1125](https://github.com/kewisch/ical.js/pull/1125) | [`repro.js`](reports/007_ical_js_byweekno_bymonth/repro.js) / [`verify.py`](reports/007_ical_js_byweekno_bymonth/verify.py) |

---

## Repository Structure

- [`registry.json`](registry.json) — Machine-readable manifest powering both `verify_all.py` and [drillable.com](https://drillable.com/).
- [`verify_all.py`](verify_all.py) — Runs every standalone reproducer and hygiene check in `reports/`.
- `reports/<NNN>_<slug>/` — Self-contained report, minimal reproducer, and benchmark receipt per finding.
