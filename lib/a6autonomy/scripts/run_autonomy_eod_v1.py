#!/usr/bin/env python3
"""End-of-day autonomy report JSON. Optional EVENTS write. Never ENABLE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.eod import run_eod_report  # noqa: E402
from a6autonomy.paths import ensure_dirs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Autonomy EOD report")
    ap.add_argument("--write-events", action="store_true", help="Append EVENTS mirror (opt-in)")
    ap.add_argument("--authority", action="store_true", help="Also append loop EVENTS authority")
    args = ap.parse_args()

    ensure_dirs()
    report = run_eod_report(
        write_events=bool(args.write_events),
        write_authority=bool(args.authority),
    )
    print(
        json.dumps(
            {
                "verdict": report["verdict"],
                "path": report.get("path"),
                "sha256": report.get("sha256"),
                "ENABLE": False,
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
