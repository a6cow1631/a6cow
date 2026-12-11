"""Unit tests: B1 PaperEquityFeed cycle (ENABLE=false; no real account)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.paper_equity_feed import (  # noqa: E402
    PaperEquityFeed,
    PaperEquityFeedConfig,
    assert_paper_equity_feed_contract,
    build_paper_equity_feed_pack,
)


class TestPaperEquityFeed(unittest.TestCase):
    def test_refuse_real_and_enable(self) -> None:
        with self.assertRaises(ValueError):
            PaperEquityFeed(PaperEquityFeedConfig(connect_real_account=True))
        with self.assertRaises(ValueError):
            PaperEquityFeed(PaperEquityFeedConfig(allow_send=True))

    def test_pack(self) -> None:
        assert_paper_equity_feed_contract()
        pack = build_paper_equity_feed_pack()
        self.assertEqual(pack["status"], "PAPER_EQUITY_FEED_B1_COMPLETE")
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["connect_real_account"])
        self.assertAlmostEqual(pack["claimable_ptisrc_pct_day"], 0.2782, places=4)
        p = pack["paths"]["b1_1k_ptisrc_252d"]
        self.assertGreater(p["final"]["equity"], 1800.0)
        self.assertFalse(p["wire_tail"]["ENABLE"])


if __name__ == "__main__":
    unittest.main()
