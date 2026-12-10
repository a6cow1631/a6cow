#!/usr/bin/env python3
"""Runner: minimal TradingBrain capital-stage ladder (ENABLE=false)."""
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

from a6port.trading_brain import brain_design_pack

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "trading_brain_capital_path_2026_12_10"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    loader = unittest.defaultTestLoader
    suite = loader.loadTestsFromName("a6port.tests.test_trading_brain")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        suite2 = loader.discover(
            str(ROOT / "a6port" / "tests"),
            pattern="test_trading_brain.py",
            top_level_dir=str(ROOT),
        )
        result = unittest.TextTestRunner(verbosity=2).run(suite2)
        if not result.wasSuccessful():
            print("UNIT_TESTS_FAILED", file=sys.stderr)
            return 1

    pack = brain_design_pack()
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["claim_id"] = "trading_brain_capital_path_v1"
    # status comes from brain_design_pack (CAPITAL_SCALE_DESIGN_COMPLETE)
    pack["design_doc"] = (
        "docs/capital-scale-trading-brain-design-2026-12-10.md "
        "(project store; AC-147)"
    )

    summary_path = OUT_DIR / "trading_brain_capital_path_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    summary_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    summary_path.with_suffix(summary_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    handoff = {
        "claim_id": pack["claim_id"],
        "status": pack["status"],
        "recommendation": pack["recommendation"],
        "success_north_star": pack.get("success_north_star"),
        "ENABLE": False,
        "AllowSend": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "EDGE_LIFT_PAUSE": True,
        "sha256": digest,
        "summary": str(summary_path),
        "generated_at_hk": pack["generated_at_hk"],
    }
    (OUT_DIR / "trading_brain_capital_path_handoff.json").write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# TradingBrain capital path — stage ladder",
        "",
        "North star: 細本→大本 + 大本穩出金（期望≠保證；未達標 claim）",
        f"generated_at_hk: {pack['generated_at_hk']}",
        f"recommendation: {pack['recommendation']}",
        f"status: {pack.get('status')}",
        "ENABLE: false | success_claim_capital_scale: false | EDGE_LIFT_PAUSE: true",
        "",
        "| stage | serving | equity | expected_daily | gap→500 | s1 | s2_ready | scale |",
        "|---|---|---:|---:|---:|---:|:---:|---:|",
    ]
    for row in pack["stage_ladder"]:
        lines.append(
            f"| {row['stage_id']} | {row['serving']} | {row['equity']:,.0f} | "
            f"{row['kpi']['expected_daily_pnl']:.2f} | "
            f"{row['kpi']['gap_to_500']:.2f} | "
            f"{row['kpi']['sentence1_progress']:.3f} | "
            f"{row['kpi']['sentence2_ready']} | "
            f"{row['risk']['scale_factor']:.2f} |"
        )
    lines.append("")
    lines.append("No fake leverage. Sealed W33 day-rate only. Expectation ≠ guarantee.")
    (OUT_DIR / "trading_brain_stage_ladder.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print("OK", summary_path)
    print("sha256", digest)
    print("recommendation", pack["recommendation"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
