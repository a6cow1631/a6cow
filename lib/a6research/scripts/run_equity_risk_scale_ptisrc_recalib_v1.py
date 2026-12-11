#!/usr/bin/env python3
"""Runner: EquityRiskScale recalib with PTISRC claimable rate (ENABLE=false).

Does NOT run CTC 24-cell. Uses sealed W33 core + claimable PTISRC sleeve stack.
"""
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

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
    build_ptisrc_recalib_pack,
)
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE  # noqa: E402

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "equity_risk_scale_ptisrc_recalib_2026_12_11"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    loader = unittest.defaultTestLoader
    suite = loader.discover(
        str(ROOT / "a6port" / "tests"),
        pattern="test_equity_risk_scale.py",
        top_level_dir=str(ROOT),
    )
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if not result.wasSuccessful():
        print("UNIT_TESTS_FAILED", file=sys.stderr)
        return 1

    pack = build_ptisrc_recalib_pack()
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["profiles"] = {
        "prod": {
            "name": PROD_PROFILE.name,
            "mdd_hard": PROD_PROFILE.mdd_hard,
            "mdd_degrade_start": PROD_PROFILE.mdd_degrade_start,
        },
        "research_40": {
            "name": RESEARCH_40_PROFILE.name,
            "mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "mdd_degrade_start": RESEARCH_40_PROFILE.mdd_degrade_start,
        },
    }
    pack["unit_tests"] = {
        "ran": True,
        "errors": len(result.errors),
        "failures": len(result.failures),
        "tests_run": result.testsRun,
    }

    # Sanity: PTISRC > W33; gap vs 0.61 ≈ 2.2×
    assert PTISRC_CLAIMABLE_DAILY_RATE > W33_SEALED_DAILY_RATE
    gap100 = pack["three_year_capability"]["gap_ptisrc_vs_100x"]["gap_x"]
    assert 2.15 <= gap100 <= 2.25, gap100

    out_path = OUT_DIR / "equity_risk_scale_ptisrc_recalib_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    out_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    out_path.with_suffix(out_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    now = pack["now_at_10k"]
    cap_pt = pack["capital_requirements"]["ptisrc"]
    cap_w33 = pack["capital_requirements"]["w33"]
    handoff = {
        "claim_id": pack["claim_id"],
        "summary_path": str(out_path),
        "sha256": digest,
        "w33_daily_pct": W33_SEALED_DAILY_RATE * 100.0,
        "ptisrc_daily_pct": PTISRC_CLAIMABLE_DAILY_RATE * 100.0,
        "now_daily_pnl_at_10k_w33": now["w33_expected_daily_pnl_usd"],
        "now_daily_pnl_at_10k_ptisrc": now["ptisrc_expected_daily_pnl_usd"],
        "equity_for_daily_500_w33": cap_w33[0]["required_equity_usd"],
        "equity_for_daily_1000_w33": cap_w33[1]["required_equity_usd"],
        "equity_for_daily_500_ptisrc": cap_pt[0]["required_equity_usd"],
        "equity_for_daily_1000_ptisrc": cap_pt[1]["required_equity_usd"],
        "ptisrc_gap_x_vs_0p61": pack["three_year_capability"]["gap_ptisrc_vs_100x"][
            "gap_x"
        ],
        "ptisrc_3y_multiple": pack["three_year_capability"]["ptisrc_multiple"],
        "w33_3y_multiple": pack["three_year_capability"]["w33_multiple"],
        "local_next_layer_queue": pack["local_next_layer_queue"],
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "fake_leverage_used": False,
        "ctc_blocked_self_hosted": True,
    }
    handoff_path = OUT_DIR / "equity_risk_scale_ptisrc_recalib_handoff.json"
    htext = json.dumps(handoff, ensure_ascii=False, indent=2) + "\n"
    handoff_path.write_text(htext, encoding="utf-8")
    handoff_path.with_suffix(handoff_path.suffix + ".sha256").write_text(
        sha256_text(htext) + "\n", encoding="utf-8"
    )

    print(json.dumps(handoff, ensure_ascii=False, indent=2))
    print("OK", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
