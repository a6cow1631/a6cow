#!/usr/bin/env python3
"""Adapt long-calibration: propose agg + nb win-rate + APPLY protocol DENY."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6autonomy.adapt_calibration import run_adapt_calibration  # noqa: E402
from a6autonomy.paths import ADAPT_CALIB_EVIDENCE, ensure_dirs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Adapt long-calibration skeleton (APPLY DENY)")
    ap.add_argument("--lookback-hours", type=float, default=24 * 14)
    args = ap.parse_args()

    ensure_dirs()
    report = run_adapt_calibration(lookback_hours=args.lookback_hours, write_files=True)
    print(
        json.dumps(
            {
                "verdict": report["apply_protocol"]["verdict"],
                "fail_gate": report["apply_protocol"]["fail_gate"],
                "propose_n": report["propose_agg"]["propose_n"],
                "reject_n": report["propose_agg"]["reject_n"],
                "nb_win_rate": report["nb_winrate_proxy"]["win_rate"],
                "nb_samples": report["nb_winrate_proxy"]["samples"],
                "apply_allowed": False,
                "ADAPT_ENABLE": False,
                "ENABLE": False,
                "evidence": str(ADAPT_CALIB_EVIDENCE / "adapt_calibration_last.json"),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
