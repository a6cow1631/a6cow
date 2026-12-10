#!/usr/bin/env python3
"""G-DEMO status CLI. Honest progress only; never invent PASS / ENABLE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[2]
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from a6demo.constants import assert_red_lines  # noqa: E402
from a6demo.status import read_progress  # noqa: E402


def main() -> int:
    assert_red_lines()
    ap = argparse.ArgumentParser(description="G-DEMO honest status")
    ap.add_argument(
        "--compact",
        action="store_true",
        help="single-line JSON",
    )
    ap.add_argument(
        "--no-write",
        action="store_true",
        help="print only; do not refresh live g_demo_status.json",
    )
    args = ap.parse_args()
    out = read_progress(write_live=not args.no_write)
    if args.compact:
        print(json.dumps(out, ensure_ascii=False, default=str))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
