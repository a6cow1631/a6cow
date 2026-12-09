#!/usr/bin/env python3
"""Drift monitor → ALERT only. Never ENABLE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.drift import run_drift_monitor  # noqa: E402
from a6autonomy.paths import EVIDENCE_DIR, ensure_dirs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Autonomy drift monitor (ALERT only)")
    ap.add_argument("--no-alert-events", action="store_true", help="Do not append EVENTS on threshold")
    ap.add_argument("--authority", action="store_true", help="Also append loop EVENTS authority")
    args = ap.parse_args()

    ensure_dirs()
    report = run_drift_monitor(
        write_alert_events=not args.no_alert_events,
        write_authority=bool(args.authority),
    )
    out = EVIDENCE_DIR / "drift_last.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        json.dumps(
            {
                "verdict": report["verdict"],
                "alerted": report["alerted"],
                "path": str(out),
                "ENABLE": False,
                "auto_enable": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
