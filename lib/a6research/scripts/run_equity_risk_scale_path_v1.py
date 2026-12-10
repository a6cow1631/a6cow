#!/usr/bin/env python3
"""Runner: EquityRiskScale path accounting + self-check (ENABLE=false)."""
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

from a6port.equity_gap_accounting import build_accounting_pack, pack_as_markdown_tables
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "equity_risk_scale_path_2026_12_10"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Unit tests first — fail closed.
    loader = unittest.defaultTestLoader
    suite = loader.discover(
        str(ROOT / "a6port" / "tests"),
        pattern="test_equity_risk_scale.py",
        top_level_dir=str(ROOT),
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        print("UNIT_TESTS_FAILED", file=sys.stderr)
        return 1

    pack = build_accounting_pack()
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["profiles"] = {
        "prod": {
            "name": PROD_PROFILE.name,
            "mdd_hard": PROD_PROFILE.mdd_hard,
            "mdd_degrade_start": PROD_PROFILE.mdd_degrade_start,
            "max_scale": PROD_PROFILE.max_scale,
            "base_risk": PROD_PROFILE.base_risk,
        },
        "research_40": {
            "name": RESEARCH_40_PROFILE.name,
            "mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "mdd_degrade_start": RESEARCH_40_PROFILE.mdd_degrade_start,
            "max_scale": RESEARCH_40_PROFILE.max_scale,
            "base_risk": RESEARCH_40_PROFILE.base_risk,
            "note": RESEARCH_40_PROFILE.note,
        },
    }
    pack["unit_tests"] = {
        "ran": True,
        "errors": len(result.errors),
        "failures": len(result.failures),
        "tests_run": result.testsRun,
    }

    out_path = OUT_DIR / "equity_risk_scale_path_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    out_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    out_path.with_suffix(out_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    md = pack_as_markdown_tables(pack)
    (OUT_DIR / "equity_gap_tables.md").write_text(md + "\n", encoding="utf-8")

    handoff = {
        "claim_id": pack["claim_id"],
        "summary_path": str(out_path),
        "sha256": digest,
        "now_daily_pnl_at_10k": pack["now_at_10k"]["expected_daily_pnl_usd"],
        "equity_for_daily_500": pack["capital_requirements_w33"][0]["required_equity_usd"],
        "equity_for_daily_1000": pack["capital_requirements_w33"][1]["required_equity_usd"],
        "trading_days_10k_to_daily_500": pack["compound_path_from_10k_w33"][0]["trading_days"],
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
    }
    handoff_path = OUT_DIR / "equity_risk_scale_path_handoff.json"
    handoff_path.write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(handoff, ensure_ascii=False, indent=2))
    print("OK", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
