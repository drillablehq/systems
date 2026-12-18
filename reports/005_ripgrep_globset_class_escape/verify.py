#!/usr/bin/env python3
"""Standalone verifier for SYS-005 (ripgrep/globset backslash escape inside bracket classes)."""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

LINES = [r"[a\-z].txt", r"[\]].txt"]
EXPECTED_IGNORED = {
    "a.txt": True,
    "-.txt": True,
    "z.txt": True,
    "m.txt": False,
    "_.txt": False,
    "].txt": True,
    r"\].txt": False,
}
RG_BUGGY_IGNORED = {
    "a.txt": True,
    "-.txt": False,
    "z.txt": True,
    "m.txt": True,
    "_.txt": True,
    "].txt": False,
    r"\].txt": True,
}


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        repo = Path(td)
        subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
        (repo / ".gitignore").write_text("\n".join(LINES) + "\n", encoding="utf-8")
        for fname in EXPECTED_IGNORED:
            (repo / fname).write_text("x", encoding="utf-8")

        p_git = subprocess.run(
            ["git", "-C", str(repo), "check-ignore", "--no-index", "--stdin", "-z"],
            input="\0".join(EXPECTED_IGNORED.keys()) + "\0",
            text=True,
            capture_output=True,
            check=False,
        )
        git_ign = set(x for x in p_git.stdout.split("\0") if x)
        git_map = {k: (k in git_ign) for k in EXPECTED_IGNORED}
        assert git_map == EXPECTED_IGNORED, f"git control mismatch: {git_map} != {EXPECTED_IGNORED}"
        print("git check-ignore control : PASS (7/7 match gitignore(5))")

        rg = shutil.which("rg")
        if rg:
            p_rg = subprocess.run(
                [rg, "--files", "--hidden", "--no-ignore-parent", "--no-ignore-global", "-g", "!.git", "-g", "!.gitignore"],
                cwd=str(repo),
                text=True,
                capture_output=True,
                check=False,
            )
            seen = set(x.strip() for x in p_rg.stdout.splitlines() if x.strip())
            rg_map = {k: (k not in seen) for k in EXPECTED_IGNORED}
            if rg_map == RG_BUGGY_IGNORED:
                print("ripgrep (rg)             : BUG REPRODUCED (hides m.txt/_.txt/\\].txt; fails to ignore -.txt/].txt)")
            elif rg_map == EXPECTED_IGNORED:
                print("ripgrep (rg)             : FIXED (matches gitignore(5))")
            else:
                raise AssertionError(f"Unexpected rg output: {rg_map}")
        else:
            print("ripgrep (rg)             : not installed on this runner (ripgrep 16.0.0 reproduces bug)")


if __name__ == "__main__":
    main()
