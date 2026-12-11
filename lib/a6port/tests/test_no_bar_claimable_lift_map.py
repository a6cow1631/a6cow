"""Tests: no-bar claimable lift map (ZERO cloud paths; ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.no_bar_claimable_lift_map import (  # noqa: E402
    CLASS_HUB_ONLY_0X,
    CLASS_ISOMORPHIC_SKIP,
    CLASS_NEEDS_LOCAL_BARS,
    CLASS_NEEDS_OTHER_DATA,
    CLASS_PAUSE_FORBIDDEN,
    assert_no_bar_claimable_lift_contract,
    build_no_bar_claimable_lift_map,
    cloud_executable_claimable_lift_paths,
    inventory_candidates,
    probe_cloud_sealed_availability,
)


class TestNoBarClaimableLiftMap(unittest.TestCase):
    def test_contract_zero(self) -> None:
        assert_no_bar_claimable_lift_contract()
        pack = build_no_bar_claimable_lift_map()
        self.assertEqual(pack["verdict"], "ZERO")
        self.assertEqual(pack["cloud_executable_claimable_lift_path_count"], 0)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["success_claim"])
        self.assertFalse(pack["success_claim_3y_100x"])
        self.assertFalse(pack["l5_ops_shell_invented"])
        self.assertFalse(pack["fake_24_cell"])
        self.assertGreaterEqual(pack["gap_x"], 2.0)
        self.assertLessEqual(pack["gap_x"], 2.4)

    def test_cloud_bars_absent(self) -> None:
        avail = probe_cloud_sealed_availability()
        self.assertEqual(avail["bars_present"], 0)
        self.assertFalse(avail["ready_for_ctcrc_local"])
        self.assertFalse(avail["public_csv_dukascopy_substitution_allowed"])

    def test_no_cloud_executable_lift(self) -> None:
        cands = inventory_candidates()
        self.assertEqual(cloud_executable_claimable_lift_paths(cands), [])
        classes = {c["class"] for c in cands}
        for needed in (
            CLASS_NEEDS_LOCAL_BARS,
            CLASS_NEEDS_OTHER_DATA,
            CLASS_HUB_ONLY_0X,
            CLASS_PAUSE_FORBIDDEN,
            CLASS_ISOMORPHIC_SKIP,
        ):
            self.assertIn(needed, classes)
        for c in cands:
            if c["class"] == CLASS_NEEDS_LOCAL_BARS and c.get(
                "can_change_claimable_pct_day"
            ) is True:
                self.assertIs(c["cloud_executable_now"], False)

    def test_hub_only_cannot_mint(self) -> None:
        for c in inventory_candidates():
            if c["class"] == CLASS_HUB_ONLY_0X:
                self.assertIs(c["can_change_claimable_pct_day"], False)
                self.assertEqual(c["claimable_lift_if_cloud_only"], "0×")


if __name__ == "__main__":
    unittest.main()
