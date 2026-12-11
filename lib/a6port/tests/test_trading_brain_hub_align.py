"""Unit test: trading-brain hub alignment pack (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.trading_brain_hub_align import build_hub_align_pack  # noqa: E402


class TestHubAlign(unittest.TestCase):
    def test_pack(self) -> None:
        pack = build_hub_align_pack()
        self.assertEqual(pack["status"], "TRADING_BRAIN_MINIMAL_HUB_ALIGNED")
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["fake_24_cell"])
        self.assertTrue(pack["product_core_freeze"]["ok"])
        self.assertEqual(len(pack["capital_stages_locked"]), 6)
        self.assertEqual(pack["capital_stages_locked"][0]["stage_id"], "S0")
        self.assertEqual(pack["capital_stages_locked"][-1]["stage_id"], "S5")
        self.assertAlmostEqual(pack["dual_rate"]["claimable_ptisrc_pct_day"], 0.2782, places=4)
        self.assertEqual(pack["seed_paths"]["cockroach_1k"]["seed_usd"], 1000.0)
        self.assertEqual(len(pack["local_unblock_shortest_order"]), 7)
        self.assertTrue(pack["red_lines"]["no_sum_w33_plus_ptisrc"])


if __name__ == "__main__":
    unittest.main()
