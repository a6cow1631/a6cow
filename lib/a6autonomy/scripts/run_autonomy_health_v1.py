#!/usr/bin/env python3
"""Run autonomy health check (MT5 / EA / EVENTS / MDD proxy). ENABLE=false."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # C:\workspace\a6cow
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.health import run_health_check  # noqa: E402
from a6autonomy.paths import EVIDENCE_DIR, ensure_dirs  # noqa: E402


def main() -> int:
    ensure_dirs()
    report = run_health_check()
    out = EVIDENCE_DIR / "health_last.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"verdict": report["verdict"], "path": str(out), "ENABLE": False}, ensure_ascii=False))
    return 0 if report["verdict"] != "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
