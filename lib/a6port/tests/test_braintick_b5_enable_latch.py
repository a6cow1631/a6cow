"""Unit tests: B5 ENABLE latch (never live open)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_b5_enable_latch import (  # noqa: E402
    B5LatchConfig,
    apply_b5_latch,
    assert_b5_enable_latch_contract,
    build_b5_enable_latch_pack,
    refuse_enable_request,
)
from a6port.trading_brain import build_brain_tick


class TestB5Latch(unittest.TestCase):
    def test_force_false_on_unlock(self) -> None:
        dirty = build_brain_tick(1000.0).to_dict()
        dirty["ENABLE"] = True
        dirty["AllowSend"] = True
        dirty["exec"] = {"dry_run": False, "allow_send": True, "order_send": True}
        r = apply_b5_latch(dirty)
        self.assertTrue(r.unlock_attempt_rejected)
        assert r.tick is not None
        self.assertFalse(r.tick["ENABLE"])
        self.assertFalse(r.tick["AllowSend"])
        self.assertFalse(r.tick["exec"]["order_send"])
        self.assertTrue(r.tick["exec"]["dry_run"])
        self.assertFalse(r.live_trading_opened)

    def test_parent_signed_no_auto_open(self) -> None:
        r = apply_b5_latch(
            build_brain_tick(1000.0).to_dict(), B5LatchConfig(parent_signed=True)
        )
        self.assertTrue(r.parent_signed)
        self.assertFalse(r.live_trading_opened)
        assert r.tick is not None
        self.assertFalse(r.tick["ENABLE"])

    def test_refuse(self) -> None:
        with self.assertRaises(ValueError):
            B5LatchConfig(enable=True)
        with self.assertRaises(ValueError):
            refuse_enable_request(order_send=True)

    def test_pack(self) -> None:
        assert_b5_enable_latch_contract()
        pack = build_b5_enable_latch_pack()
        self.assertEqual(pack["status"], "BRAINTICK_B5_ENABLE_LATCH_COMPLETE")
        self.assertEqual(
            pack["skeleton"]["status"], "BRAINTICK_B1B5_SKELETON_COMPLETE"
        )
        self.assertTrue(pack["paper_path"]["all_enable_false"])
        repo = Path(ROOT).parent
        self.assertTrue((repo / pack["mqh_b5_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
