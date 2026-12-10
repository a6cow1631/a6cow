#!/usr/bin/env python3
"""Runner: paper seed→multiple tracker vs W33 (ENABLE=false; no edge attack)."""
from __future__ import annotations

import hashlib
import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.paper_multiple_tracker import (  # noqa: E402
    build_paper_multiple_pack,
    pack_as_markdown_tables,
)

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "paper_multiple_tracker_2026_12_10"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    loader = unittest.defaultTestLoader
    suite = loader.discover(
        str(ROOT / "a6port" / "tests"),
        pattern="test_paper_multiple_tracker.py",
        top_level_dir=str(ROOT),
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        print("UNIT_TESTS_FAILED", file=sys.stderr)
        return 1

    pack = build_paper_multiple_pack()
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["unit_tests"] = {
        "ran": True,
        "errors": len(result.errors),
        "failures": len(result.failures),
        "tests_run": result.testsRun,
    }

    out_path = OUT_DIR / "paper_multiple_tracker_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    out_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    out_path.with_suffix(out_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    md = pack_as_markdown_tables(pack)
    (OUT_DIR / "paper_multiple_tracker_tables.md").write_text(
        md + "\n", encoding="utf-8"
    )

    p3 = pack["path_3y_756d"]
    handoff = {
        "claim_id": pack["claim_id"],
        "summary_path": str(out_path),
        "sha256": digest,
        "verdict_zh": pack["verdict_zh"],
        "seed_usd": pack["w33_needle"]["seed_usd"],
        "w33_daily_rate_pct": pack["w33_needle"]["daily_rate_pct"],
        "final_multiple_3y": p3["final_multiple"],
        "hits_100x_in_3y": p3["hits_100x_within_horizon"],
        "hits_200x_in_3y": p3["hits_200x_within_horizon"],
        "years_to_100x": pack["days_to_100x"]["years_trading"],
        "years_to_200x": pack["days_to_200x"]["years_trading"],
        "size_invariant_multiples_match": pack["size_invariant"]["multiples_match"],
        "ENABLE": False,
        "AllowSend": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
        "success_claim_3y_100x": False,
        "no_new_edge_families": True,
    }
    handoff_path = OUT_DIR / "paper_multiple_tracker_handoff.json"
    handoff_path.write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(handoff, ensure_ascii=False, indent=2))
    print("OK", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
