"""Tests: next-mechanism cloud scaffolds (ENABLE=false; no day-rate mint)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.drawdown_path_survivability import (  # noqa: E402
    path_metrics_from_equity,
    run_dps_smoke,
)
from a6port.orthogonal_sleeve_stack_opt import (  # noqa: E402
    SleeveSeries,
    assert_osso_redlines,
    build_osso_scaffold_pack,
    corr_gated_weights,
)
from a6port.survivability_trades_replay import (  # noqa: E402
    assert_no_day_rate_mint,
    daily_net_r,
    replay_equity_path,
    run_default_smoke,
)


class TestNextMechanismCloud(unittest.TestCase):
    def test_osso_drops_high_corr_cousin(self) -> None:
        pack = build_osso_scaffold_pack()
        assert_osso_redlines(pack)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["day_rates_summed"])
        self.assertFalse(pack["stacked_day_rate_claim"])
        kept = pack["gated"]["kept"]
        self.assertIn("ptisrc_session_order", kept)
        self.assertNotIn("synthetic_high_corr_cousin", kept)

    def test_osso_refuse_sum_claim(self) -> None:
        bad = build_osso_scaffold_pack()
        bad["stacked_day_rate_claim"] = 0.01
        with self.assertRaises(AssertionError):
            assert_osso_redlines(bad)

    def test_dps_path_metrics(self) -> None:
        # Peak 100 → 70 → 90 → 100
        m = path_metrics_from_equity([100.0, 70.0, 90.0, 100.0])
        self.assertTrue(m["ok"])
        self.assertGreaterEqual(m["max_mdd"], 0.29)
        self.assertGreaterEqual(m["time_under_water_days"], 2)
        self.assertTrue(m["alive"])

    def test_surv_replay_smoke(self) -> None:
        # Tiny synthetic daily path
        daily = [("2025-01-01", 0.5), ("2025-01-02", -0.2), ("2025-01-03", 0.1)]
        out = replay_equity_path(daily)
        self.assertFalse(out["ENABLE"])
        self.assertFalse(out["day_rate_minted"])
        self.assertTrue(out["alive"])
        assert_no_day_rate_mint(out)

    def test_pack_smoke_if_trades_present(self) -> None:
        surv = run_default_smoke(REPO)
        self.assertFalse(surv.get("ENABLE"))
        if surv.get("status") != "NO_TRADES_JSON":
            assert_no_day_rate_mint(surv)
            self.assertGreaterEqual(surv.get("n_sleeves", 0), 1)
        dps = run_dps_smoke(REPO)
        self.assertFalse(dps.get("ENABLE"))
        self.assertAlmostEqual(float(dps.get("claimable_holds_ptisrc")), 0.002782, places=6)

    def test_corr_gate_single(self) -> None:
        g = corr_gated_weights(
            [
                SleeveSeries("a", "claimable", (0.1, 0.2, -0.1, 0.05, 0.0, 0.1, 0.2, -0.05)),
            ]
        )
        self.assertEqual(g["weights"]["a"], 1.0)


if __name__ == "__main__":
    unittest.main()
