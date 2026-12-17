"""Tests: MER sealed contrast + calibration gates."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.mer_sealed_contrast_v1 import (  # noqa: E402
    CLAIMABLE,
    build_mer_sealed_contrast_pack,
    load_claimable_sleeve_dailies,
)


class TestMerSealedContrast(unittest.TestCase):
    def test_calibrated_contrast_redlines(self) -> None:
        pack = build_mer_sealed_contrast_pack(REPO, calibrate=True)
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertFalse(pack["fake_leverage"])
        self.assertFalse(pack["claimable_upgraded"])
        self.assertFalse(pack["lift"])
        self.assertAlmostEqual(pack["claimable_holds_ptisrc"], CLAIMABLE)
        self.assertIn("false_shrink_rate", pack["accuracy"])
        self.assertIn("false_widen_rate", pack["accuracy"])
        self.assertIsNotNone(pack["calibration"])
        # Accuracy bar: calibrated sealed contrast must pass on this fixture.
        self.assertTrue(pack["pass"], pack.get("verdict"))
        self.assertIn(pack["verdict"]["label"], ("PRESERVE_EDGE", "OPTIMIZE_EDGE"))
        self.assertTrue(pack["verdict"]["false_shrink_ok"])
        self.assertTrue(pack["verdict"]["false_widen_ok"])
        self.assertTrue(pack["verdict"]["equity_ok"])
        self.assertTrue(pack["verdict"]["mdd_strict"])
        self.assertFalse(pack["lift"])

    def test_sleeve_source_is_repo_relative(self) -> None:
        book, _days_map, days = load_claimable_sleeve_dailies(REPO)
        self.assertGreaterEqual(len(days), 30)
        for sleeve in book:
            self.assertFalse(sleeve.source.startswith("/"))
            self.assertIn("cand_ptisrc-", sleeve.source)


if __name__ == "__main__":
    unittest.main()
