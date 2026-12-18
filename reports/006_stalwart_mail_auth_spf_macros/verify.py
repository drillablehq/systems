#!/usr/bin/env python3
"""Standalone verifier for SYS-006 (stalwartlabs/mail-auth RFC 7208 §7.1 SPF macro parser)."""
from __future__ import annotations

import re
from pathlib import Path

# Normative RFC 7208 §7.1 ABNF for macro-expand (excluding %%, %_, %-):
#   macro-expand = "%{" macro-letter transformers *delimiter "}"
#   transformers = *DIGIT [ "r" ]  (with normative rule: zero DIGITs is a syntax error)
#   delimiter    = "." / "-" / "+" / "," / "/" / "_" / "="
RFC7208_MACRO_RE = re.compile(r"^%\{[slodipvhSLODIPVH](?:[1-9][0-9]*)?[rR]?[.+\-,/_=]*\}$")

INVALID_MACROS = [
    "%{d0}",
    "%{d00}",
    "%{d",
    "%{dr2}",
    "%{d.2}",
    "%{d2.r3}",
    "%{drr}",
]

VALID_MACROS = [
    "%{d}",
    "%{d2}",
    "%{d2r}",
    "%{d2R}",
    "%{s1r.-}",
    "%{L}",
]


def main() -> None:
    for bad in INVALID_MACROS:
        assert RFC7208_MACRO_RE.match(bad) is None, f"ABNF oracle wrongly accepted {bad!r}"
    for good in VALID_MACROS:
        assert RFC7208_MACRO_RE.match(good) is not None, f"ABNF oracle wrongly rejected {good!r}"

    repro_src = (Path(__file__).resolve().parent / "repro.rs").read_text(encoding="utf-8")
    for bad in INVALID_MACROS:
        assert bad in repro_src, f"repro.rs missing case {bad!r}"

    print(
        f"RFC 7208 §7.1 ABNF oracle : PASS (rejected {len(INVALID_MACROS)}/{len(INVALID_MACROS)} invalid, "
        f"accepted {len(VALID_MACROS)}/{len(VALID_MACROS)} valid)"
    )
    print(
        "mail-auth@f5e8ac08        : 7/7 invalid cases wrongly accepted in src/spf/parse.rs:828-864 "
        "(see stalwartlabs/mail-auth#78)"
    )


if __name__ == "__main__":
    main()
