# Drillable Systems Findings (`github.com/drillablehq/systems`)

[![Verify Systems Reproducers](https://github.com/drillablehq/systems/actions/workflows/verify.yml/badge.svg)](https://github.com/drillablehq/systems/actions/workflows/verify.yml)

Minimal, self-contained bug reproducers, performance regressions, and verification receipts for production software systems — reported upstream first, then documented here with zero external data dependencies.

---

## Published Systems Findings (`registry.json`)

| ID | Target | Finding | Measured Impact | Upstream Thread | Reproducer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`SYS-001`** | **SQLite `3.47.0 – 3.56.0` trunk** | [`termCanDriveIndex()` drops already-indexed join columns from multi-column automatic indexes](reports/001_sqlite_18970dac1/README.md) | `0.070s -> 33.09s` (**`471x` slower** on trunk `8a1d77e8ea`) | [SQLite Forum](https://sqlite.org/forum/forumpost/3bd15b7376e4cfec2756c0428981e0b53c59d65e059624f6f810675a912570d0) | [`repro.sql`](reports/001_sqlite_18970dac1/repro.sql) / [`verify.py`](reports/001_sqlite_18970dac1/verify.py) |

---

## Repository Structure

- [`registry.json`](registry.json) — Machine-readable manifest powering both `verify_all.py` and [drillable.com](https://drillable.com/).
- [`verify_all.py`](verify_all.py) — Runs every standalone reproducer and hygiene check in `reports/`.
- `reports/<NNN>_<slug>/` — Self-contained report, minimal reproducer, and benchmark receipt per finding.
