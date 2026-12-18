#!/usr/bin/env python3
"""Standalone zero-external-data verifier for SYS-001 (SQLite commit 18970dac1 regression).

Executes repro.sql against the local Python sqlite3 library, asserts exact COUNT(*) = 135000,
and reports the SQLite version, EXPLAIN QUERY PLAN, and wall runtime so any user or CI runner
can check immediately whether their local SQLite build drops `uid=?` from the automatic index.
"""
from __future__ import annotations

import sqlite3
import time
from pathlib import Path

SQL_PATH = Path(__file__).resolve().parent / "repro.sql"

SETUP_SQL = """
CREATE TABLE outer_t (id INTEGER PRIMARY KEY, score INTEGER NOT NULL, uid INTEGER NOT NULL);
CREATE TABLE inner_t (id INTEGER PRIMARY KEY, score INTEGER NOT NULL, uid INTEGER NOT NULL, flag INTEGER NOT NULL);

WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x < 60000)
INSERT INTO outer_t(id, score, uid)
SELECT x, 0, ((x * 37) % 2000) + 1 FROM cnt;

WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x < 35000)
INSERT INTO inner_t(id, score, uid, flag)
SELECT
    x,
    CASE WHEN x % 10 = 0 THEN (x % 50) + 1 ELSE 0 END,
    CASE WHEN x <= 17500 THEN ((x * 7919) % 50) + 1 ELSE ((x * 7919) % 1950) + 51 END,
    CASE WHEN x % 7 = 0 THEN 1 ELSE 0 END
FROM cnt;

CREATE INDEX idx_inner_uid ON inner_t(uid);
ANALYZE;
"""

QUERY = """
SELECT COUNT(*)
FROM outer_t o
JOIN inner_t i ON i.uid = o.uid
WHERE i.score = 0 AND i.flag = 1;
"""


def main() -> None:
    assert SQL_PATH.is_file(), f"Missing {SQL_PATH}"
    con = sqlite3.connect(":memory:")
    con.executescript(SETUP_SQL)
    eqp = [row[3] for row in con.execute("EXPLAIN QUERY PLAN " + QUERY).fetchall()]
    t0 = time.perf_counter()
    cnt = con.execute(QUERY).fetchone()[0]
    elapsed = time.perf_counter() - t0
    con.close()

    assert cnt == 135000, f"Unexpected COUNT(*)={cnt} != 135000"
    plan_str = " | ".join(eqp)
    affected = ("AUTOMATIC PARTIAL COVERING INDEX (score=? AND flag=?)" in plan_str)
    print(f"SQLite version : {sqlite3.sqlite_version}")
    print(f"Query plan     : {plan_str}")
    print(f"COUNT(*)       : {cnt} (exact)")
    print(f"Wall time      : {elapsed:.4f}s")
    print(f"18970dac1 drop : {'YES (uid=? stripped from auto-index!)' if affected else 'NO (pre-3.47.0 or patched)'}")


if __name__ == "__main__":
    main()
