#!/usr/bin/env python3
"""Runner: three-year 100×–200× capability accounting + self-check (ENABLE=false)."""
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

from a6port.three_year_capability import (  # noqa: E402
    build_capability_pack,
    pack_as_markdown_tables,
)

HK = ZoneInfo("Asia/Hong_Kong")
OUT_DIR = REPO / "research" / "evidence" / "three_year_100x_200x_capability_2026_12_10"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    loader = unittest.defaultTestLoader
    suite = loader.discover(
        str(ROOT / "a6port" / "tests"),
        pattern="test_three_year_capability.py",
        top_level_dir=str(ROOT),
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        print("UNIT_TESTS_FAILED", file=sys.stderr)
        return 1

    pack = build_capability_pack()
    pack["generated_at_hk"] = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S %Z")
    pack["unit_tests"] = {
        "ran": True,
        "errors": len(result.errors),
        "failures": len(result.failures),
        "tests_run": result.testsRun,
    }

    out_path = OUT_DIR / "three_year_capability_summary.json"
    text = json.dumps(pack, ensure_ascii=False, indent=2) + "\n"
    out_path.write_text(text, encoding="utf-8")
    digest = sha256_text(text)
    out_path.with_suffix(out_path.suffix + ".sha256").write_text(
        digest + "\n", encoding="utf-8"
    )

    md = pack_as_markdown_tables(pack)
    (OUT_DIR / "three_year_capability_tables.md").write_text(md + "\n", encoding="utf-8")

    v = pack["verdict"]
    handoff = {
        "claim_id": pack["claim_id"],
        "summary_path": str(out_path),
        "sha256": digest,
        "one_liner_zh": v["one_liner_zh"],
        "current_3y_multiple_at_w33": v["current_3y_multiple_at_w33"],
        "reachable_100x_3y_with_current_core": v["reachable_100x_3y_with_current_core"],
        "reachable_200x_3y_with_current_core": v["reachable_200x_3y_with_current_core"],
        "required_daily_pct_100x": v["rows"][0]["required_daily_rate_pct"],
        "required_daily_pct_200x": v["rows"][1]["required_daily_rate_pct"],
        "edge_lift_100x": v["rows"][0]["edge_lift_vs_w33"],
        "edge_lift_200x": v["rows"][1]["edge_lift_vs_w33"],
        "ENABLE": False,
        "AllowSend": False,
        "success_claim_3y_100x": False,
        "edge_lift_pause": True,
        "fake_leverage_used": False,
    }
    handoff_path = OUT_DIR / "three_year_capability_handoff.json"
    handoff_path.write_text(
        json.dumps(handoff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(json.dumps(handoff, ensure_ascii=False, indent=2))
    print("OK", out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
