"""Trading-brain minimal hub S0→S5 alignment pack (design; no fake 24-cell).

Aligns locked CAPITAL_STAGES + W33 freeze + PTISRC claimable + ERS + $1k cockroach.
ENABLE=false. Expectation ≠ guarantee. Does not inflate sealed day-rate.
"""
from __future__ import annotations

from typing import Any, Dict, List

from a6port.cockroach_1k_symmetric_scale import (
    CLAIMABLE_PTISRC,
    SEED_1K,
    assert_symmetric_scale_contract,
    recovery_trading_days,
    research_1k_profile,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
    equity_for_daily_profit,
)
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE
from a6port.product_core_freeze import freeze_summary, load_freeze, validate_freeze
from a6port.trading_brain import (
    BRAIN_VERSION,
    CAPITAL_STAGES,
    EDGE_LIFT_PAUSE,
    S3_LARGE_BAND_FLOOR,
    S4_STABLE_500_EQUITY,
    S5_STABLE_1000_EQUITY,
    SUCCESS_NORTH_STAR,
    brain_design_pack,
    classify_stage,
)


def _stage_dual_rows() -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for st in CAPITAL_STAGES:
        eq = float(st.target_equity)
        rows.append(
            {
                "stage_id": st.stage_id,
                "name": st.name,
                "target_equity": eq,
                "serves": st.serves,
                "w33_expected_daily_pnl": round(
                    absolute_daily_profit(eq, W33_SEALED_DAILY_RATE), 4
                ),
                "ptisrc_expected_daily_pnl": round(
                    absolute_daily_profit(eq, PTISRC_CLAIMABLE_DAILY_RATE), 4
                ),
                "classified": classify_stage(eq).stage_id,
            }
        )
    return rows


def build_hub_align_pack() -> Dict[str, Any]:
    """Cloud-runnable design pack; no bars; no 24-cell screen."""
    assert_symmetric_scale_contract()
    doc = load_freeze()
    core_ok, core_errors = validate_freeze(doc)
    freeze = freeze_summary(doc)
    base = brain_design_pack(PROD_PROFILE)
    days_rec = recovery_trading_days()
    eq_500_pt = equity_for_daily_profit(500.0, PTISRC_CLAIMABLE_DAILY_RATE)
    eq_1000_pt = equity_for_daily_profit(1000.0, PTISRC_CLAIMABLE_DAILY_RATE)
    eq_500_w = equity_for_daily_profit(500.0, W33_SEALED_DAILY_RATE)
    eq_1000_w = equity_for_daily_profit(1000.0, W33_SEALED_DAILY_RATE)

    return {
        "kind": "trading_brain_minimal_hub_s0_s5_align",
        "status": "TRADING_BRAIN_MINIMAL_HUB_ALIGNED",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "expectation_not_guarantee": True,
        "EDGE_LIFT_PAUSE": EDGE_LIFT_PAUSE,
        "brain_version_runtime": BRAIN_VERSION,
        "success_north_star": list(SUCCESS_NORTH_STAR),
        "success_north_star_zh": ["細本可變成大本", "大本要穩定輸出資金"],
        "dual_rate": {
            "product_w33_daily": W33_SEALED_DAILY_RATE,
            "product_w33_pct_day": round(W33_SEALED_DAILY_RATE * 100.0, 4),
            "claimable_ptisrc_daily": PTISRC_CLAIMABLE_DAILY_RATE,
            "claimable_ptisrc_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4),
            "target_0p61_daily": TARGET_DAILY_100X,
            "gap_x_ptisrc_to_0p61": round(TARGET_DAILY_100X / PTISRC_CLAIMABLE_DAILY_RATE, 2),
            "note": "Do not sum W33+PTISRC; BrainTick product kpi stays W33 until signed change.",
        },
        "product_core_freeze": {
            "ok": core_ok,
            "errors": core_errors,
            "symbols": freeze.get("symbols"),
            "cell_ids": freeze.get("cell_ids"),
            "sealed_smooth_daily_rate": freeze.get("sealed_smooth_daily_rate"),
            "status": freeze.get("status"),
        },
        "capital_stages_locked": [dict(r) for r in _stage_dual_rows()],
        "stage_needles": {
            "s3_large_band_floor": S3_LARGE_BAND_FLOOR,
            "s4_w33_equity_for_500": S4_STABLE_500_EQUITY,
            "s5_w33_equity_for_1000": S5_STABLE_1000_EQUITY,
            "s4_ptisrc_equity_for_500": None if eq_500_pt is None else round(eq_500_pt, 2),
            "s5_ptisrc_equity_for_1000": None if eq_1000_pt is None else round(eq_1000_pt, 2),
            "s4_w33_check": None if eq_500_w is None else round(eq_500_w, 2),
            "s5_w33_check": None if eq_1000_w is None else round(eq_1000_w, 2),
        },
        "seed_paths": {
            "w33_10k": {
                "seed_usd": W33_SEED,
                "ers_profile": PROD_PROFILE.name,
                "stage_at_seed": classify_stage(W33_SEED).stage_id,
                "w33_daily_pnl": round(absolute_daily_profit(W33_SEED, W33_SEALED_DAILY_RATE), 4),
                "ptisrc_daily_pnl": round(
                    absolute_daily_profit(W33_SEED, PTISRC_CLAIMABLE_DAILY_RATE), 4
                ),
            },
            "cockroach_1k": {
                "seed_usd": SEED_1K,
                "ers_profile": research_1k_profile().name,
                "research_mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
                "stage_label_note": "absolute equity <$10k → still below locked S0 band; report pre-S0/seed_1k",
                "ptisrc_daily_pnl": round(
                    absolute_daily_profit(SEED_1K, CLAIMABLE_PTISRC), 4
                ),
                "recovery_trading_days_after_mdd40": (
                    None if days_rec is None else round(days_rec, 1)
                ),
                "contract_doc": "docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md",
            },
        },
        "orthogonal_layers": {
            "ers": "risk_fraction × equity × scale",
            "survivability_reweight": "sleeve weights (≠ ERS)",
            "hhso": "holding-horizon stack-opt (≠ HCW entry reopen)",
            "thick_edge_queue": "CTCRC first after local bars; PXC frozen until CTC",
        },
        "local_unblock_shortest_order": [
            {
                "step": 1,
                "action": "Verify sealed M5 100k sha + wave runtime (LFS checklist)",
            },
            {"step": 2, "action": "Pack once + upload LFS/Release"},
            {"step": 3, "action": "Run CTCRC sealed 24-cell (PR#336 queue head)"},
            {"step": 4, "action": "If CTC passes → unfreeze PXC; else record PASS_BELOW"},
            {
                "step": 5,
                "action": "Optional: MLPTIS → survivability trades replay → HHSO",
            },
            {
                "step": 6,
                "action": "BrainTick paper ladder W33 + optional PTISRC mirror + $1k profile",
            },
            {
                "step": 7,
                "action": "Keep AllowSend=false; ENABLE never opened by brain",
            },
        ],
        "aligned_docs": [
            "docs/trading-brain-minimal-hub-s0-s5-2026-12-11.md",
            "docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md",
            "docs/equity-risk-scale-small-capital-paper-2026-12-11.md",
            "docs/sealed-bar-lfs-pack-checklist-2026-12-11.md",
            "docs/cloud-nonbar-first-principles-map-2026-12-11.md",
        ],
        "runtime_brain_pack_status": base.get("status"),
        "red_lines": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard_sim_only": 0.40,
            "oil_mass": 0,
            "no_new_edge_families": True,
            "no_sum_w33_plus_ptisrc": True,
            "no_fake_24_cell": True,
        },
    }


__all__ = ["build_hub_align_pack"]
