#!/usr/bin/env python3
"""Zero-Trust Verifier (`verify_all.py`) for `github.com/drillablehq/systems`."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGISTRY_PATH = ROOT / "registry.json"
RECEIPT_PATH = ROOT / "VERIFICATION_RECEIPT.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    reports = reg.get("reports", [])

    leak_patterns = [
        r"/Users/", r"/root/", r"\brd-lab\b", r"\brd-engine\b",
        r"\bzone3_", r"\bloop_state\.json\b", r"\bStage-[45]\b", r"\bMAJOR_REVISION\b",
    ]
    leaks = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.name in ("verify_all.py", "VERIFICATION_RECEIPT.json") or "__pycache__" in p.parts:
            continue
        if p.suffix.lower() not in (".md", ".json", ".py", ".sql", ".yml"):
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for pat in leak_patterns:
            if re.search(pat, txt):
                leaks.append(f"{p.relative_to(ROOT)} matched {pat}")

    print(f"[Hygiene] passed={len(leaks) == 0} (leaks={len(leaks)})")
    for lk in leaks:
        print(f"  LEAK: {lk}")

    all_ok = len(leaks) == 0
    results = []
    for r in reports:
        rid = r["id"]
        script = ROOT / r["verify_script"]
        t0 = time.time()
        p = subprocess.run([sys.executable, str(script)], text=True, capture_output=True, timeout=180, cwd=str(script.parent))
        ok = p.returncode == 0
        all_ok = all_ok and ok
        print(f"[{rid}] {script.relative_to(ROOT)} -> passed={ok} ({time.time()-t0:.2f}s)")
        if p.stdout:
            for ln in p.stdout.strip().splitlines():
                print(f"  {ln}")
        if not ok and p.stderr:
            print(p.stderr[-400:])
        results.append({
            "id": rid,
            "slug": r["slug"],
            "passed": ok,
            "sha256": sha256_file(script),
            "elapsed_s": round(time.time() - t0, 2),
        })

    RECEIPT_PATH.write_text(json.dumps({
        "schema_version": "1.0.0",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "all_passed": all_ok,
        "total_reports": len(reports),
        "reports": results,
    }, indent=2) + "\n", encoding="utf-8")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
