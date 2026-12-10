#!/usr/bin/env python3
"""Runner: freeze product M5 core + paper EquityRiskScale equity path (ENABLE=false)."""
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

from a6port.paper_equity_sim import build_paper_equity_pack, gap_tracking_markdown
from a6port.product_core_freeze import freeze_summary, load_freeze, validate_freeze

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "product_core_freeze_paper_equity_2026_12_10"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ok, errors = validate_freeze()
    if not ok:
        print("PRODUCT_CORE_FREEZE_INVALID", errors, file=sys.stderr)
        return 1

    loader = unittest.defaultTestLoader
    suite = unittest.TestSuite()
    suite.addTests(
        loader.loadTestsFromName("a6port.tests.test_equity_risk_scale")
    )
    suite.addTests(loader.loadTestsFromName("a6port.tests.test_paper_equity_sim"))
    # Discover also works when package import path is ROOT=lib
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        # Fallback discover if dotted names fail under some layouts
        suite2 = loader.discover(
            str(ROOT / "a6port" / "tests"),
            pattern="test_*.py",
            top_level_dir=str(ROOT),
        )
        result = unittest.TextTestRunner(verbosity=2).run(suite2)
        if not result.wasSuccessful():
            print("UNIT_TESTS_FAILED", file=sys.stderr)
            return 1

    freeze = load_freeze()
    freeze_sum = freeze_summary(freeze)
    pack = build_paper_equity_pack(horizon_days=252)
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["product_core_freeze"] = freeze_sum
    pack["product_core_freeze_path"] = str(
        REPO / "research" / "product" / "product_core_freeze_2026_12_10.json"
    )

    summary_path = OUT_DIR / "product_core_freeze_paper_equity_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    summary_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    summary_path.with_suffix(summary_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    md = gap_tracking_markdown(pack)
    (OUT_DIR / "paper_equity_gap_tables.md").write_text(md + "\n", encoding="utf-8")

    freeze_copy = OUT_DIR / "product_core_freeze_snapshot.json"
    freeze_copy.write_text(
        json.dumps(freeze, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    handoff = {
        "claim_id": pack["claim_id"],
        "summary_path": str(summary_path),
        "sha256": digest,
        "product_core_symbols": freeze_sum["symbols"],
        "product_core_cells": freeze_sum["cell_ids"],
        "now_daily_pnl_at_10k": pack["now_at_seed"]["expected_daily_pnl_usd"],
        "gap_to_daily_500": pack["now_at_seed"]["gap_to_daily_500_usd"],
        "gap_to_daily_1000": pack["now_at_seed"]["gap_to_daily_1000_usd"],
        "equity_for_daily_500": pack["prod_mdd8_smooth_long"][
            "required_equity_for_daily_500"
        ],
        "equity_for_daily_1000": pack["prod_mdd8_smooth_long"][
            "required_equity_for_daily_1000"
        ],
        "days_10k_to_daily_500": pack["prod_mdd8_smooth_long"][
            "days_until_hit_500_at_constant_rate"
        ],
        "mdd_prod_hard_at_8": pack["mdd_binding_proof"]["prod_at_8pct"][
            "final_hard_stop"
        ],
        "mdd_research40_hard_at_8": pack["mdd_binding_proof"]["research40_at_8pct"][
            "final_hard_stop"
        ],
        "mdd_research40_hard_at_40": pack["mdd_binding_proof"]["research40_at_40pct"][
            "final_hard_stop"
        ],
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "edge_lift_pause": True,
        "no_new_edge_families": True,
        "unit_tests_run": result.testsRun,
        "unit_tests_ok": result.wasSuccessful(),
    }
    handoff_path = OUT_DIR / "product_core_freeze_paper_equity_handoff.json"
    handoff_path.write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(handoff, ensure_ascii=False, indent=2))
    print("OK", summary_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
