#!/usr/bin/env python3
"""One paper-soak tick: EA dry-run ledger + autonomy health. ENABLE=false."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # C:\workspace\a6cow
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.paper_soak import run_paper_soak_tick  # noqa: E402
from a6autonomy.paths import ensure_dirs  # noqa: E402


def main() -> int:
    ensure_dirs()
    report = run_paper_soak_tick(write_tick_file=True)
    print(
        json.dumps(
            {
                "verdict": report["verdict"],
                "health_verdict": report.get("health_verdict"),
                "watchdog_verdict": report.get("watchdog_verdict"),
                "positions": (report.get("snapshot") or {}).get("positions"),
                "dryrun_tags": report.get("dryrun_tag_counts_24h"),
                "tick_path": report.get("tick_path"),
                "ENABLE": False,
                "AllowSend": False,
            },
            ensure_ascii=False,
        )
    )
    return 0 if report["verdict"] != "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
