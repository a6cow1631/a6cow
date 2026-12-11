"""Unit tests: B3 PTISRC gate (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_b3_ptisrc_gate import (  # noqa: E402
    B3GateConfig,
    CLAIMABLE_PCT_DAY,
    PtisrcClaimState,
    apply_b3_gate,
    assert_b3_ptisrc_gate_contract,
    build_b3_ptisrc_gate_pack,
)
from a6port.equity_gap_accounting import PTISRC_CLAIMABLE_DAILY_RATE, W33_SEALED_DAILY_RATE
from a6port.trading_brain import build_brain_tick


class TestB3Gate(unittest.TestCase):
    def test_emit_and_suppress(self) -> None:
        self.assertAlmostEqual(CLAIMABLE_PCT_DAY, 0.2782, places=4)
        on = apply_b3_gate(build_brain_tick(1000.0).to_dict(), 1000.0)
        self.assertTrue(on.mirror_emit)
        assert on.tick is not None
        self.assertAlmostEqual(
            on.tick["kpi"]["claimable_ptisrc_daily_rate"],
            PTISRC_CLAIMABLE_DAILY_RATE,
        )
        self.assertAlmostEqual(on.tick["kpi"]["sealed_daily_rate"], W33_SEALED_DAILY_RATE)
        off = apply_b3_gate(
            build_brain_tick(1000.0).to_dict(),
            1000.0,
            B3GateConfig(claim=PtisrcClaimState(still_claimable=False)),
        )
        self.assertTrue(off.suppressed)
        assert off.tick is not None
        self.assertNotIn("claimable_ptisrc_daily_rate", off.tick["kpi"])

    def test_pack(self) -> None:
        assert_b3_ptisrc_gate_contract()
        pack = build_b3_ptisrc_gate_pack()
        self.assertEqual(pack["status"], "BRAINTICK_B3_PTISRC_GATE_COMPLETE")
        self.assertTrue(pack["paper_emit_path"]["all_emit"])
        self.assertTrue(pack["paper_suppress_path"]["all_suppressed"])
        repo = Path(ROOT).parent
        self.assertTrue((repo / pack["mqh_b3_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
