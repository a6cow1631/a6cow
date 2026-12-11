"""Unit tests: B4 orthogonal hooks (ENABLE=false; no day-rate)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_b4_orthogonal_hooks import (  # noqa: E402
    B4HooksConfig,
    apply_b4_hooks,
    assert_b4_orthogonal_hooks_contract,
    build_b4_orthogonal_hooks_pack,
    hhso_horizon_bars,
)
from a6port.equity_gap_accounting import W33_SEALED_DAILY_RATE
from a6port.trading_brain import build_brain_tick


class TestB4Hooks(unittest.TestCase):
    def test_nominal_and_hard(self) -> None:
        nom = apply_b4_hooks(build_brain_tick(1000.0).to_dict(), 1000.0, 1000.0)
        self.assertFalse(nom.day_rate_touched)
        self.assertFalse(nom.day_rate_summed)
        assert nom.survivability is not None
        self.assertEqual(nom.survivability["event"], "SURV_NOMINAL")
        assert nom.tick is not None
        self.assertAlmostEqual(
            nom.tick["kpi"]["sealed_daily_rate"], W33_SEALED_DAILY_RATE
        )
        hard = apply_b4_hooks(
            build_brain_tick(600.0, peak_equity=1000.0).to_dict(), 600.0, 1000.0
        )
        assert hard.survivability is not None
        self.assertEqual(hard.survivability["event"], "SURV_HARD_STOP")
        self.assertEqual(hard.survivability["scale"], 0.0)

    def test_hhso_order(self) -> None:
        t = hhso_horizon_bars(48, "HhsoTight")
        b = hhso_horizon_bars(48, "HhsoBase")
        w = hhso_horizon_bars(48, "HhsoWide")
        self.assertLess(t, b)
        self.assertLess(b, w)

    def test_refuse_enable(self) -> None:
        with self.assertRaises(ValueError):
            B4HooksConfig(enable=True)

    def test_pack(self) -> None:
        assert_b4_orthogonal_hooks_contract()
        pack = build_b4_orthogonal_hooks_pack()
        self.assertEqual(pack["status"], "BRAINTICK_B4_ORTHOGONAL_HOOKS_COMPLETE")
        self.assertTrue(pack["paper_path"]["all_sealed_untouched"])
        self.assertTrue(pack["paper_path"]["all_no_day_rate"])
        repo = Path(ROOT).parent
        self.assertTrue((repo / pack["mqh_b4_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
