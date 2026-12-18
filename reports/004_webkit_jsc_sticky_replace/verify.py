#!/usr/bin/env python3
"""Standalone verifier for SYS-004 (WebKit JSC String.prototype.replace sticky /y lastIndex bug)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPRO = HERE / "repro.js"

EXPECTED = {
    "case1_str": ["bX", 2],
    "case2_fn": ["bX", 2],
    "case3_mismatch": ["ba", 0],
    "case4_unicode_sticky": ["bX", 2],
    "control_symbol_replace": ["bX", 2],
}

JSC_BUGGY = {
    "case1_str": ["ba", 1],
    "case2_fn": ["ba", 1],
    "case3_mismatch": ["ba", 1],
    "case4_unicode_sticky": ["ba", 1],
    "control_symbol_replace": ["bX", 2],
}


def find_jsc() -> str | None:
    candidates = [
        shutil.which("jsc"),
        "/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc",
        str(Path.home() / ".esvu" / "bin" / "jsc"),
    ]
    for c in candidates:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def run_engine(cmd: list[str]) -> dict:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True)
    line = proc.stdout.strip().splitlines()[-1]
    return json.loads(line)


def main() -> None:
    ran_any = False

    node = shutil.which("node")
    if node:
        ran_any = True
        got = run_engine([node, str(REPRO)])
        assert got == EXPECTED, f"Node/V8 unexpected output: {got} != {EXPECTED}"
        print(f"Node/V8 control : PASS (matches ECMA-262: {got['case1_str']}, mismatch={got['case3_mismatch']})")

    jsc = find_jsc()
    if jsc:
        ran_any = True
        got = run_engine([jsc, str(REPRO)])
        assert got["control_symbol_replace"] == EXPECTED["control_symbol_replace"], (
            f"JSC Symbol.replace control failed: {got}"
        )
        if got == JSC_BUGGY:
            print(f"JSC ({Path(jsc).name})       : BUG REPRODUCED (replace={got['case1_str']}, mismatch={got['case3_mismatch']}, Symbol.replace={got['control_symbol_replace']})")
        elif got == EXPECTED:
            print(f"JSC ({Path(jsc).name})       : FIXED (matches ECMA-262)")
        else:
            raise AssertionError(f"Unexpected JSC output: {got}")
    else:
        print("JSC             : not installed on this runner (macOS Safari JSC / esvu jsc reproduces bug)")

    assert ran_any, "Neither node nor jsc was found on this host to run repro.js"


if __name__ == "__main__":
    main()
