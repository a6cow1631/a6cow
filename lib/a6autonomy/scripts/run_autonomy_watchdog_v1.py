#!/usr/bin/env python3
"""Watchdog: MT5 / scripts presence. ALERT on MT5 down. Never ENABLE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.paths import EVIDENCE_DIR, ensure_dirs  # noqa: E402
from a6autonomy.watchdog import run_watchdog  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Autonomy watchdog")
    ap.add_argument("--alert", action="store_true", help="Write EVENTS mirror ALERT if MT5 down")
    args = ap.parse_args()

    ensure_dirs()
    report = run_watchdog(write_alert=bool(args.alert))
    out = EVIDENCE_DIR / "watchdog_last.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "verdict": report["verdict"],
                "path": str(out),
                "alerted": report.get("alerted"),
                "ENABLE": False,
            },
            ensure_ascii=False,
        )
    )
    return 0 if report["verdict"] != "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
