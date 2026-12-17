"""Tests: MER sealed-trades replay + BrainTick DecisionRecord hashes."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
)
from a6port.market_edge_regulator import (  # noqa: E402
    MerPolicy,
    MerSignals,
    default_sealed_book,
    regulate,
    replay_decision_record,
    recompute_decision_id,
)
from a6port.mer_sealed_trades_replay import (  # noqa: E402
    CLAIMABLE,
    LOCKED_POLICY_ID,
    attach_mer_replay_to_brain_tick,
    build_mer_sealed_trades_replay_pack,
    independent_replay_ledger,
    locked_mer_policy,
    verify_sealed_trade_files,
    walk_sealed_mer_replay,
)
from a6port.trading_brain import build_brain_tick  # noqa: E402


class TestMerSealedTradesReplay(unittest.TestCase):
    def test_decision_record_roundtrip_hash(self) -> None:
        book = default_sealed_book()
        sig = MerSignals(
            half_life_days=50.0,
            edsg_action="SUPPRESS_EMIT",
            surv_event="SURV_SCALE_DOWN",
            surv_scale=0.6,
            session="ny",
        )
        step = regulate(book, sig, prior_mult=1.0, step_index=2)
        decision = step["decision"]
        self.assertEqual(recompute_decision_id(decision), step["decision_id"])
        blob = json.loads(json.dumps(decision))
        replayed = replay_decision_record(blob)
        self.assertEqual(replayed["decision_id"], step["decision_id"])

    def test_tampered_decision_hash_breaks(self) -> None:
        book = default_sealed_book()
        step = regulate(
            book,
            MerSignals(half_life_days=8.0, edge_proxy_recent=0.01),
            step_index=0,
        )
        bad = json.loads(json.dumps(step["decision"]))
        bad["outputs"]["weights"] = {"ptisrc_session_order": 1.0}
        self.assertNotEqual(recompute_decision_id(bad), step["decision_id"])

    def test_policy_rejects_leverage_still(self) -> None:
        with self.assertRaises(ValueError):
            MerPolicy(max_budget_mult=1.25)

    def test_sealed_trade_files_hash(self) -> None:
        rows = verify_sealed_trade_files(REPO)
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(len(row["sha256"]), 64)

    def test_brain_tick_overlay_does_not_mint_rate(self) -> None:
        tick = build_brain_tick(10_000.0, peak_equity=10_000.0).to_dict()
        out = attach_mer_replay_to_brain_tick(
            tick,
            decision_id="abc",
            replay_id="def",
            day="2025-07-18",
            edge_budget_mult=0.55,
            weights={"ptisrc_both": 0.5, "ptisrc_fade": 0.5},
            switches={"ptisrc_both": True, "ptisrc_fade": True},
            applied_r=-0.2,
        )
        self.assertFalse(out["ENABLE"])
        self.assertFalse(out["AllowSend"])
        self.assertAlmostEqual(out["kpi"]["sealed_daily_rate"], W33_SEALED_DAILY_RATE)
        self.assertAlmostEqual(
            out["kpi"]["claimable_ptisrc_daily_rate"], PTISRC_CLAIMABLE_DAILY_RATE
        )
        self.assertFalse(out["kpi"]["mer_day_rate_touched"])
        self.assertFalse(out["mer"]["claimable_upgraded"])
        self.assertEqual(out["mer"]["decision_id"], "abc")

    def test_brain_tick_overlay_rejects_leverage(self) -> None:
        tick = build_brain_tick(10_000.0).to_dict()
        with self.assertRaises(AssertionError):
            attach_mer_replay_to_brain_tick(
                tick,
                decision_id="abc",
                replay_id="def",
                day="2025-07-18",
                edge_budget_mult=1.25,
                weights={"ptisrc_both": 1.0},
                switches={"ptisrc_both": True},
                applied_r=0.1,
            )

    def test_sealed_replay_pack_pass(self) -> None:
        pack = build_mer_sealed_trades_replay_pack(REPO)
        self.assertTrue(pack["pass"])
        self.assertFalse(pack["ENABLE"])
        self.assertFalse(pack["AllowSend"])
        self.assertFalse(pack["day_rate_minted"])
        self.assertFalse(pack["fake_leverage"])
        self.assertFalse(pack["claimable_upgraded"])
        self.assertFalse(pack["lift"])
        self.assertAlmostEqual(pack["claimable_holds_ptisrc"], CLAIMABLE)
        self.assertEqual(pack["policy_id"], LOCKED_POLICY_ID)
        self.assertTrue(pack["independent_replay"]["ok"])
        self.assertEqual(pack["n_decisions"], pack["n_days"])
        self.assertEqual(pack["n_replay_ids"], pack["n_days"])
        self.assertEqual(len(pack["decision_ids_head"]), 8)
        self.assertTrue(all(len(x) == 64 for x in pack["decision_ids_head"]))
        for row in pack["trade_files"]:
            self.assertFalse(str(row["path"]).startswith("/"))
        self.assertEqual(pack["contrast"]["label"], "OPTIMIZE_EDGE")
        self.assertTrue(pack["contrast"]["unchanged_vs_mer_v2"])
        self.assertTrue(pack["brain_tick"]["wired"])
        self.assertFalse(pack["brain_tick"]["day_rate_touched"])
        self.assertAlmostEqual(
            pack["brain_tick"]["product_sealed_daily_rate"], W33_SEALED_DAILY_RATE
        )

    def test_independent_replay_matches_walk(self) -> None:
        walk = walk_sealed_mer_replay(REPO, policy=locked_mer_policy())
        replay = independent_replay_ledger(walk)
        self.assertTrue(replay["ok"], replay)
        self.assertEqual(replay["n_replayed"], walk["n_days"])
        self.assertGreaterEqual(walk["n_days"], 30)


if __name__ == "__main__":
    unittest.main()
