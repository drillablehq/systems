# SYS-007: `kewisch/ical.js` Silently Drops `BYWEEKNO` When Combined With `BYMONTH` in `FREQ=YEARLY`

- **Target:** `kewisch/ical.js` `main` (`e6b2e619`, Mozilla Thunderbird's RFC 5545 engine, `lib/ical/recur_iterator.js:1366-1398`)
- **Upstream PR:** [kewisch/ical.js#1125](https://github.com/kewisch/ical.js/pull/1125)
- **Status:** `FIX_PR_OPENED` (2026-12-18)

## Finding

In `RecurIterator#expand_year_days` (`lib/ical/recur_iterator.js:1366-1398`), the legacy `if ("BYMONTH" in parts && "BYWEEKNO" in parts)` guard contained four stacked bugs:

1. **Loop variable clobbering:** The inner loop reused outer loop variable `monthIdx` (`for (monthIdx = first_week; monthIdx < last_week; monthIdx++)`) and excluded `last_week`.
2. **Wrong key lookup:** Validity checked `validWeeks[weekIdx]` (loop counter `0`) instead of `validWeeks[weekno]`, so `valid` always evaluated to `0`.
3. **Out-of-range week rejection:** `if (weekno < 52)` rejected `BYWEEKNO=52`, `53`, and negative week numbers (`-1`, etc.).
4. **Silent part deletion instead of intersection:** Instead of intersecting `BYMONTH` and `BYWEEKNO` per RFC 5545 §3.3.10, it deleted one part (`delete parts.BYMONTH` / `delete parts.BYWEEKNO`). Because `valid` was always `0`, `BYWEEKNO` was silently dropped on every `YEARLY` rule containing `BYMONTH`.

## Measured Verification (`e6b2e619` vs `python-dateutil` & PR `#1125`)

| Rule (`DTSTART`) | RFC 5545 §3.3.10 / `dateutil` | `ical.js@e6b2e619` (buggy) | `ical.js` PR `#1125` |
| :--- | :--- | :--- | :--- |
| `FREQ=YEARLY;BYWEEKNO=1;BYMONTH=1;BYDAY=MO,TU,WE,TH,FR;COUNT=4` (`2019-12-30`) | `2020-01-01, 02, 03, 2021-01-04` | `2020-01-01, 02, 03, 2020-01-06` (Week 2!) | Exact match |
| `FREQ=YEARLY;BYWEEKNO=2;BYMONTH=1;BYDAY=MO;COUNT=3` (`2020-01-01`) | `2020-01-06, 2021-01-11, 2022-01-10` | `2020-01-06, 2020-01-13, 2020-01-20` (all Jan Mondays!) | Exact match |
| `FREQ=YEARLY;BYWEEKNO=52;BYMONTH=12;BYDAY=FR;COUNT=3` (`2020-01-01`) | `2020-12-25, 2021-12-31, 2022-12-30` | `2020-12-04, 2020-12-11, 2020-12-18` (all Dec Fridays!) | Exact match |
| `FREQ=YEARLY;BYWEEKNO=20;BYMONTH=1;BYDAY=MO;UNTIL=20250101T000000Z` (`2020-01-01`) | `[]` (disjoint) | All Jan Mondays 2020–2024 | `[]` |

## Files

- [`repro.js`](repro.js) — Minimal Node.js ES module reproducer runnable against `kewisch/ical.js`.
- [`verify.py`](verify.py) — Standalone RFC 5545 ISO-week × month oracle and reproducer verifier.
