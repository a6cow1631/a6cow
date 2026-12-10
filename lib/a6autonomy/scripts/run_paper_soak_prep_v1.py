#!/usr/bin/env python3
"""Prepare 24h paper soak (EA dry-run + a6autonomy health). Never ENABLE.

Examples:
  python run_paper_soak_prep_v1.py
  python run_paper_soak_prep_v1.py --verify-minutes 2
  python run_paper_soak_prep_v1.py --start-session --hours 24
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.paper_soak import (  # noqa: E402
    CLAIM_ID,
    DEFAULT_SOAK_HOURS,
    DEFAULT_TICK_MINUTES,
    run_paper_soak_tick,
    run_short_verify,
    start_session,
)
from a6autonomy.paths import PAPER_SOAK_EVIDENCE, ensure_dirs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper soak prep (ENABLE=false)")
    ap.add_argument("--hours", type=float, default=DEFAULT_SOAK_HOURS, help="Planned soak hours")
    ap.add_argument(
        "--tick-minutes",
        type=int,
        default=DEFAULT_TICK_MINUTES,
        help="Scheduled tick interval minutes",
    )
    ap.add_argument(
        "--start-session",
        action="store_true",
        help="Write 24h session metadata (still no ENABLE)",
    )
    ap.add_argument(
        "--verify-minutes",
        type=float,
        default=0.0,
        help="Run short verify loop for N minutes (0=skip)",
    )
    ap.add_argument(
        "--verify-interval-sec",
        type=float,
        default=30.0,
        help="Short verify tick interval seconds",
    )
    ap.add_argument(
        "--once",
        action="store_true",
        help="Run a single soak tick after prep",
    )
    args = ap.parse_args()

    ensure_dirs()
    out: dict = {
        "claim_id": CLAIM_ID,
        "ENABLE": False,
        "AllowSend": False,
        "ADAPT_ENABLE": False,
        "evidence_dir": str(PAPER_SOAK_EVIDENCE),
        "note": "paper soak prep — never open live positions; never ENABLE",
    }

    if args.verify_minutes and args.verify_minutes > 0:
        summary = run_short_verify(
            minutes=float(args.verify_minutes),
            interval_sec=float(args.verify_interval_sec),
        )
        out["short_verify"] = {
            "verdict": summary.get("verdict"),
            "tick_count": summary.get("tick_count"),
            "path": summary.get("path"),
        }
        out["verdict"] = summary.get("verdict")
    else:
        # Default path: one tick so prep leaves fresh evidence.
        tick = run_paper_soak_tick(write_tick_file=True)
        out["tick"] = {
            "verdict": tick.get("verdict"),
            "health_verdict": tick.get("health_verdict"),
            "tick_path": tick.get("tick_path"),
            "positions": (tick.get("snapshot") or {}).get("positions"),
        }
        out["verdict"] = tick.get("verdict")

    # Always leave a planned 24h session after prep/verify (scheduler is separate).
    session = start_session(
        hours=float(args.hours),
        tick_minutes=int(args.tick_minutes),
        mode="prep_24h",
        note="prep session ready; install_paper_soak_scheduler.ps1 to arm ticks; ENABLE=false",
    )
    out["session"] = session
    if args.start_session:
        out["start_session_requested"] = True

    prep_path = PAPER_SOAK_EVIDENCE / "prep_last.json"
    prep_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    out["path"] = str(prep_path)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out.get("verdict") != "FAIL" else 2


if __name__ == "__main__":
    raise SystemExit(main())
