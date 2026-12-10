#!/usr/bin/env python3
"""G-DEMO start counting CLI. Writes session/status; never ENABLE / AllowSend."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from a6demo.constants import MIN_DAYS, MODES, assert_red_lines  # noqa: E402
from a6demo.session import start_counting  # noqa: E402


def main() -> int:
    assert_red_lines()
    ap = argparse.ArgumentParser(description="G-DEMO 開始計數 — write session clock")
    ap.add_argument(
        "--mode",
        choices=list(MODES),
        default="track_only",
        help="track_only | oneshot_allowed",
    )
    ap.add_argument(
        "--days",
        type=int,
        default=MIN_DAYS,
        help=f"planned window days (must be >= {MIN_DAYS}; refuse shorten)",
    )
    ap.add_argument(
        "--note",
        default="",
        help="optional note stored on session",
    )
    ap.add_argument(
        "--no-legacy-micro",
        action="store_true",
        help="exclude legacy micro magic from tracking",
    )
    ap.add_argument(
        "--force",
        action="store_true",
        help="restart clock even if counting_active (DANGEROUS — rewrites clock_start)",
    )
    args = ap.parse_args()

    if int(args.days) < MIN_DAYS:
        raise SystemExit(
            f"ABORT: --days {args.days} < MIN_DAYS={MIN_DAYS} "
            "(SHORTEN_14D_OR_30_TRADES forbidden)"
        )

    session = start_counting(
        mode=args.mode,
        days=int(args.days),
        note=args.note,
        include_legacy_micro=not args.no_legacy_micro,
        force=bool(args.force),
    )
    print(
        json.dumps(
            {
                "ok": True,
                "action": session.get("action"),
                "mode": session.get("mode"),
                "clock_start_ts_hk": session.get("clock_start_ts_hk"),
                "planned_end_ts_hk": session.get("planned_end_ts_hk"),
                "ENABLE": False,
                "AllowSend": False,
                "g_demo_pass": False,
                "note": "開始計數 ≠ completed two weeks",
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
