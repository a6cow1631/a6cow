"""Unit tests: trading-brain upgrade headroom (no vibes %; ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.brain_upgrade_headroom import (  # noqa: E402
    assert_upgrade_headroom_contract,
    build_upgrade_headroom_pack,
)
from a6port.cockroach_1k_symmetric_scale import research_1k_profile  # noqa: E402
from a6port.trading_brain import build_brain_tick, stage_band_label  # noqa: E402


class TestUpgradeHeadroom(unittest.TestCase):
    def test_pre_s0_band(self) -> None:
        self.assertEqual(stage_band_label(1000.0), "pre_S0_seed")
        self.assertEqual(stage_band_label(10_000.0), "S0")
        tick = build_brain_tick(
            1000.0, peak_equity=1000.0, profile=research_1k_profile()
        )
        self.assertEqual(tick.kpi["stage_band"], "pre_S0_seed")
        self.assertTrue(tick.kpi["seed_band_pre_s0"])
        self.assertEqual(tick.kpi["seed_path"], "cockroach_1k")
        self.assertIsNotNone(tick.hub_ops)
        self.assertIn("dd_ladder", tick.hub_ops)

    def test_pack_contract(self) -> None:
        assert_upgrade_headroom_contract()
        pack = build_upgrade_headroom_pack()
        self.assertEqual(
            pack["status"], "TRADING_BRAIN_UPGRADE_HEADROOM_RESEARCH_COMPLETE"
        )
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["success_claim"])
        self.assertFalse(pack["success_claim_3y_100x"])
        self.assertFalse(pack["hub_only_max_credible"]["can_hub_alone_reach_0p61"])
        self.assertTrue(pack["edge_headroom"]["no_sum_w33_plus_ptisrc"])
        gap = pack["edge_headroom"]["gap_x_claimable_to_0p61"]
        self.assertGreaterEqual(gap, 2.0)
        self.assertLessEqual(gap, 2.4)
        for q in pack["edge_headroom"]["open_queues"]:
            self.assertEqual(q["status"], "BLOCKED_SELF_HOSTED")


if __name__ == "__main__":
    unittest.main()
