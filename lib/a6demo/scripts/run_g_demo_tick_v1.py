#!/usr/bin/env python3
"""G-DEMO ledger tick CLI. Pulls MT5 deals/slippage; never ENABLE / AllowSend."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from a6demo.constants import assert_red_lines  # noqa: E402
from a6demo.ledger import run_ledger_tick  # noqa: E402


def main() -> int:
    assert_red_lines()
    ap = argparse.ArgumentParser(description="G-DEMO ledger tick")
    ap.add_argument(
        "--no-tick-file",
        action="store_true",
        help="skip writing evidence ticks/tick_*.json",
    )
    args = ap.parse_args()
    out = run_ledger_tick(write_tick_file=not args.no_tick_file)
    print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
