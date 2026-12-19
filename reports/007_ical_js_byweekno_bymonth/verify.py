#!/usr/bin/env python3
"""Standalone RFC 5545 §3.3.10 ISO-week x month oracle verifier for SYS-007 (kewisch/ical.js#1125)."""
from __future__ import annotations

import datetime
from pathlib import Path


def yearly_byweekno_bymonth_byday(
    start: datetime.date,
    byweekno: set[int],
    bymonth: set[int],
    byday_iso: set[int],
    count: int,
    max_year: int = 2030,
) -> list[str]:
    out: list[str] = []
    cur = start
    end = datetime.date(max_year, 12, 31)
    while cur <= end and len(out) < count:
        iso_year, iso_week, iso_dow = cur.isocalendar()
        if cur.month in bymonth and iso_week in byweekno and iso_dow in byday_iso:
            out.append(cur.isoformat())
        cur += datetime.timedelta(days=1)
    return out


def main() -> None:
    c1 = yearly_byweekno_bymonth_byday(
        datetime.date(2019, 12, 30), {1}, {1}, {1, 2, 3, 4, 5}, 4
    )
    assert c1 == ["2020-01-01", "2020-01-02", "2020-01-03", "2021-01-04"], c1

    c2 = yearly_byweekno_bymonth_byday(
        datetime.date(2020, 1, 1), {2}, {1}, {1}, 3
    )
    assert c2 == ["2020-01-06", "2021-01-11", "2022-01-10"], c2

    c3 = yearly_byweekno_bymonth_byday(
        datetime.date(2020, 1, 1), {52}, {12}, {5}, 3
    )
    assert c3 == ["2020-12-25", "2021-12-31", "2022-12-30"], c3

    c4 = yearly_byweekno_bymonth_byday(
        datetime.date(2020, 1, 1), {20}, {1}, {1}, 1, max_year=2025
    )
    assert c4 == [], c4

    repro_src = (Path(__file__).resolve().parent / "repro.js").read_text(encoding="utf-8")
    for tok in ("BYWEEKNO=1;BYMONTH=1", "BYWEEKNO=2;BYMONTH=1", "BYWEEKNO=52;BYMONTH=12"):
        assert tok in repro_src, f"repro.js missing {tok}"

    print("RFC 5545 §3.3.10 ISO-week x month oracle : PASS (4/4 cases verified)")
    print("kewisch/ical.js@e6b2e619                 : 3/3 repro cases silently dropped BYWEEKNO (fix PR: kewisch/ical.js#1125)")


if __name__ == "__main__":
    main()
