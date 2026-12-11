"""Unit tests: cockroach/$1k symmetric ERS contract (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.cockroach_1k_symmetric_scale import (  # noqa: E402
    CLAIMABLE_PTISRC,
    SEED_1K,
    assert_symmetric_scale_contract,
    build_contract_pack,
    recovery_trading_days,
    research_1k_profile,
)


class TestCockroach1kContract(unittest.TestCase):
    def test_assert_and_pack(self) -> None:
        assert_symmetric_scale_contract()
        pack = build_contract_pack()
        self.assertEqual(pack["status"], "PAPER_CONTRACT_ALIGNED")
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["fake_leverage_used"])
        self.assertEqual(pack["seed_usd"], 1000.0)
        self.assertAlmostEqual(pack["claimable_holds_ptisrc"], CLAIMABLE_PTISRC)
        self.assertTrue(pack["symmetric_scale"]["does_not_inflate_sealed_day_rate"])
        self.assertAlmostEqual(pack["at_seed_1k"]["ptisrc_daily_pnl_usd"], 2.7823, places=3)
        days = recovery_trading_days()
        self.assertIsNotNone(days)
        assert days is not None
        self.assertGreater(days, 150.0)
        self.assertLess(days, 220.0)
        p = research_1k_profile()
        self.assertEqual(p.seed_equity, SEED_1K)
        self.assertEqual(p.mdd_hard, 0.40)


if __name__ == "__main__":
    unittest.main()
