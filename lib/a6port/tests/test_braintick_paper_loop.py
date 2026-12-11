"""Unit tests: BrainTick paper loop (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_paper_loop import (  # noqa: E402
    PaperLoopConfig,
    assert_paper_loop_contract,
    build_paper_loop_pack,
    run_paper_tick_loop,
)


class TestPaperLoop(unittest.TestCase):
    def test_refuses_enable(self) -> None:
        with self.assertRaises(ValueError):
            run_paper_tick_loop(PaperLoopConfig(enable=True))

    def test_pack_and_assert(self) -> None:
        assert_paper_loop_contract()
        pack = build_paper_loop_pack()
        self.assertEqual(pack["status"], "BRAINTICK_PAPER_LOOP_CONTRACT_COMPLETE")
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["fake_24_cell"])
        self.assertIn("w33_10k_year", pack["paths"])
        self.assertFalse(pack["paths"]["w33_10k_year"]["final"]["ENABLE"])
        stress = pack["paths"]["cockroach_1k_mdd40_stress"]
        self.assertIsNotNone(stress["hard_latched_day"])
        # Dual kpi present on samples
        head = stress["sample_heads"][0]
        self.assertIn("claimable_ptisrc_daily_rate", head["kpi"])
        self.assertTrue(head["kpi"]["no_sum_w33_plus_ptisrc"])
        self.assertEqual(len(pack["local_unblock_after_bars"]), 5)


if __name__ == "__main__":
    unittest.main()
