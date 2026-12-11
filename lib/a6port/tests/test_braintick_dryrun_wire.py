"""Unit tests: BrainTick B1–B5 DryRun wire (ENABLE=false)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_dryrun_wire import (  # noqa: E402
    DryRunWireConfig,
    PaperEquityFeed,
    assert_dryrun_wire_contract,
    build_dryrun_wire_pack,
    run_dryrun_wire,
)


class TestDryRunWire(unittest.TestCase):
    def test_refuses_enable(self) -> None:
        with self.assertRaises(ValueError):
            run_dryrun_wire(
                PaperEquityFeed(10_000.0, 10_000.0),
                DryRunWireConfig(enable=True),
            )

    def test_pack(self) -> None:
        assert_dryrun_wire_contract()
        pack = build_dryrun_wire_pack()
        self.assertEqual(pack["status"], "BRAINTICK_DRYRUN_WIRE_SCAFFOLD_COMPLETE")
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["fake_24_cell"])
        self.assertTrue(pack["wire_paper_feed"]["steps"]["B2"]["ok"])
        self.assertEqual(len(pack["landing_when_bars"]), 5)
        repo = Path(ROOT).parent  # ROOT=lib → repo root
        self.assertTrue((repo / pack["mqh"]["wire_header"]).is_file())
        self.assertTrue((repo / pack["mqh"]["path"]).is_file())
        self.assertTrue((repo / pack["mqh"]["b2_mirror"]).is_file())
        self.assertIn("events_json", pack["wire_paper_feed"]["steps"]["B2"])


if __name__ == "__main__":
    unittest.main()
