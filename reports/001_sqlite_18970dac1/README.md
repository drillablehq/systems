# SYS-001 — SQLite Query Planner Regression (`~470x` Slower Since `3.47.0` / Commit `18970dac1`)

- **ID:** `SYS-001` | **Target:** SQLite `3.47.0 – 3.56.0` trunk (`src/where.c:termCanDriveIndex()`)
- **Upstream Report:** [SQLite User Forum Thread](https://sqlite.org/forum/forumpost/3bd15b7376e4cfec2756c0428981e0b53c59d65e059624f6f810675a912570d0) (`2026-12-18`)
- **Pure-SQL Reproducer:** [repro.sql](repro.sql) | **Standalone Verifier:** [verify.py](verify.py)

---

## Summary
Commit `18970dac182b703f61422a23a921cef436f9ce7f` (May 28, 2024, first released in **SQLite 3.47.0**, still present on trunk **`8a1d77e8ea8c` / `3.56.0`**) updated `termCanDriveIndex()` in `src/where.c` to check `columnIsGoodIndexCandidate(pSrc->pSTab, leftCol)` so SQLite avoids building redundant single-column automatic indexes on columns that already lead an index or are non-selective.

**Unintended side effect on multi-column joins:** When an inner table has multiple equality terms — at least one unindexed column (`score = 0`, `flag = 1`) that *already* causes SQLite to build an `AUTOMATIC PARTIAL COVERING INDEX`, plus an already-indexed join column (`uid = o.uid`) — `termCanDriveIndex()` rejects `uid = o.uid` because `idx_inner_uid(uid)` already exists (Rule 1 of `columnIsGoodIndexCandidate()`).

SQLite **still builds the automatic index**, but **strips `uid=?` out of its key**:
- **3.46.1:** `SEARCH i USING AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=? AND uid=?)`
- **3.47.0 – 3.56.0 trunk:** `SEARCH i USING AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=?)`

This turns an indexed join lookup into a repeated scan over all `(score = 0, flag = 1)` rows on every outer-loop row — causing a **`450x–471x` slowdown** (`0.070s -> 33.09s`) on the 25-line SQL reproducer in [repro.sql](repro.sql), and **`>= 10x` regressions on `6/146` STATS-CEB queries** (up to `100x–900x`).

---

## Measured Timings (`-O2 -DSQLITE_ENABLE_STAT4`, Linux x86_64)

| Build | `EXPLAIN QUERY PLAN` on `inner_t` | Time | `COUNT(*)` | Single-Column Control (`idx_inner_uid` preserved?) |
|---|---|---:|---:|---|
| **3.46.1** (`f3d536d378`) | `AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=? AND uid=?)` | **`0.0703s`** | `135000` | Yes (`0.0023s`) |
| **3.55.0** (`65ceee7c97`) | `AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=?)` | **`31.6200s`** (**`450x` slower**) | `135000` | Yes (`0.0029s`) |
| **Trunk 3.56.0** (`8a1d77e8ea`) | `AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=?)` | **`33.0851s`** (**`471x` slower**) | `135000` | Yes (`0.0026s`) |

---

## Root Cause
In `src/where.c:termCanDriveIndex()`, when *another* usable equality term on the same cursor (`pSrc->iCursor`) already passes `columnIsGoodIndexCandidate()` (so SQLite is already considering an automatic index for this table), allowing secondary equality terms like `uid = o.uid` to remain eligible for the automatic index key restores the `(score=?, flag=?, uid=?)` plan (`0.0644s` in local testing — **`514x` faster than trunk**) while preserving single-column `18970dac1` protection completely.

---

## Reproduce Locally

```bash
# Run directly in sqlite3 CLI:
sqlite3 < repro.sql

# Or check your local Python sqlite3 library:
python3 verify.py
```
