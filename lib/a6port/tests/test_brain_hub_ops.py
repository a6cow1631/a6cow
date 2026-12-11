"""Unit tests: brain hub ops shells (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.brain_hub_ops import (  # noqa: E402
    assert_hub_ops_contract,
    build_hub_ops_pack,
    classify_dd_rung,
    cross_market_schedule_shell,
    multi_source_sync,
)
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE  # noqa: E402


class TestBrainHubOps(unittest.TestCase):
    def test_dd_ladder_prod(self) -> None:
        nom = classify_dd_rung(0.05, PROD_PROFILE)
        self.assertEqual(nom["rung"], "nominal")
        deg = classify_dd_rung(0.07, PROD_PROFILE)
        self.assertEqual(deg["rung"], "degrade")
        hard = classify_dd_rung(0.08, PROD_PROFILE)
        self.assertEqual(hard["rung"], "hard_stop")
        self.assertFalse(hard["affects_day_rate"])

    def test_dd_ladder_research(self) -> None:
        hard = classify_dd_rung(0.40, RESEARCH_40_PROFILE)
        self.assertEqual(hard["rung"], "hard_stop")

    def test_schedule_paused(self) -> None:
        s = cross_market_schedule_shell()
        self.assertEqual(s["session_mode"], "SESSION_PAUSED")
        self.assertFalse(s["routing_enabled"])

    def test_sync(self) -> None:
        ok = multi_source_sync(equity=10_000.0, peak_equity=10_000.0)
        self.assertTrue(ok["synced"])
        bad = multi_source_sync(equity=10_000.0, peak_equity=9_000.0)
        self.assertFalse(bad["synced"])

    def test_pack(self) -> None:
        assert_hub_ops_contract()
        pack = build_hub_ops_pack()
        self.assertEqual(pack["status"], "BRAIN_HUB_OPS_SHELLS_COMPLETE")
        self.assertFalse(pack["ENABLE"])
        self.assertTrue(pack["heartbeat_heal"]["heal_intent"])


if __name__ == "__main__":
    unittest.main()
