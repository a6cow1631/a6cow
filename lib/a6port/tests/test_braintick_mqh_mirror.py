"""Unit tests: B2 MQH BrainTick mirror (ENABLE=false)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.braintick_mqh_mirror import (  # noqa: E402
    assert_b2_mqh_mirror_contract,
    build_b2_mqh_mirror_pack,
    mqh_build_tick,
    parity_vs_python_brain,
)


class TestB2MqhMirror(unittest.TestCase):
    def test_parity_and_json(self) -> None:
        for eq in (1000.0, 10000.0, 591017.0):
            self.assertTrue(parity_vs_python_brain(eq)["ok"])
        tick = mqh_build_tick(1000.0)
        self.assertFalse(tick.ENABLE)
        self.assertTrue(tick.dry_run)
        parsed = json.loads(tick.to_mqh_json())
        self.assertFalse(parsed["ENABLE"])
        self.assertFalse(parsed["allow_send"])
        self.assertEqual(parsed["stage_id"], "S0")

    def test_pack(self) -> None:
        assert_b2_mqh_mirror_contract()
        pack = build_b2_mqh_mirror_pack()
        self.assertEqual(pack["status"], "BRAINTICK_B2_MQH_MIRROR_COMPLETE")
        self.assertFalse(pack["fake_24_cell"])
        self.assertTrue(pack["paper_feed_bind"]["parity_ok"])
        repo = Path(ROOT).parent
        self.assertTrue((repo / pack["paper_feed_bind"]["mqh_paths"]["b2"]).is_file())


if __name__ == "__main__":
    unittest.main()
