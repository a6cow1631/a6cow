"""Trading Brain upgrade headroom — first-principles evidence bounds (no vibes %).

Separates:
  (A) Hub / brain-function headroom — orchestration, risk, survival, sync
  (B) Edge / math headroom — claimable day-rate → 0.611%/day gap

Hub cannot mint sealed day-rate. Dual rates never summed.
ENABLE=false. No fake 24-cell. success_claim flags stay false.
"""
from __future__ import annotations

from typing import Any, Dict, List

from a6port.brain_hub_ops import assert_hub_ops_contract, build_hub_ops_pack
from a6port.cockroach_1k_symmetric_scale import (
    SEED_1K,
    assert_symmetric_scale_contract,
    research_1k_profile,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    TARGET_DAILY_100X_PUBLISHED,
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
    compound_multiple,
    equity_for_daily_profit,
)
from a6port.equity_risk_scale import PROD_PROFILE, RESEARCH_40_PROFILE
from a6port.product_core_freeze import load_freeze, validate_freeze
from a6port.trading_brain import (
    BRAIN_VERSION,
    CAPITAL_STAGES,
    EDGE_LIFT_PAUSE,
    build_brain_tick,
    stage_band_label,
)
from a6port.trading_brain_hub_align import build_hub_align_pack

# Open thick-edge queues (NOT_ISOMORPHIC; screens need sealed bars).
OPEN_EDGE_QUEUES: List[Dict[str, Any]] = [
    {
        "code": "CTCRC",
        "family": "close-to-close-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
        "note": "Queue head after LFS; geom NOT_ISOMORPHIC",
    },
    {
        "code": "CTCARC",
        "family": "close-to-close-abs-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
        "note": "After CTCRC",
    },
    {
        "code": "QRSARC",
        "family": "quoted-relative-spread-abs-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
        "note": "Abs lattice; ≠ QRSRC SKIP path",
    },
    {
        "code": "OTCRC",
        "family": "open-to-close-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
    },
    {
        "code": "OTCARC",
        "family": "open-to-close-abs-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
    },
    {
        "code": "CTORC",
        "family": "close-to-open-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
    },
    {
        "code": "CTOARC",
        "family": "close-to-open-abs-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
    },
    {
        "code": "MLPTIS",
        "family": "multi-lag-ptis-return-crosscorr-htf",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "unknown_until_screen",
        "note": "lag≥2 vs lag-1 PTISRC; design locked",
    },
    {
        "code": "HHSO",
        "family": "holding-horizon-cost-wall-stack-opt",
        "status": "BLOCKED_SELF_HOSTED",
        "can_move_needle": "second_order_cost_only",
        "note": "Horizon overlay; ≠ HCW entry reopen; ≠ mint 0.611%",
    },
]

# Sealed PAUSE families that close micro-variant space (non-exhaustive map keys).
PAUSE_FAMILIES_CLOSE_SPACE: List[str] = [
    "THICK_EDGE_CALENDAR_PAUSE",
    "SESSION_RANGE_PAUSE",
    "BAR_PATTERN_PAUSE",
    "MEANREV_STAT_PAUSE",
    "OPENING_GAP_PAUSE",
    "MP_DAYTYPE_PAUSE",
    "BAR_OHLC_GEOM_PAUSE",
    "CALENDAR_OPEN_LIQ_PAUSE",
    "CROSS_RESIDUAL_ISO_PAUSE",
    "HIGHER_MOMENT_JUMP_PAUSE",
    "EDGE_LIFT_PAUSE",
    "IMPACT_SHARE_GEOM_PAUSE",
    "QUOTE_TIMING_PAUSE",
    "TRADE_DURATION_PAUSE",
    "TRADE_SIZE_PAUSE",
    "LARGE_TRADE_SHARE_PAUSE",
    "TRADE_SIZE_DISPERSION_PAUSE",
    "TRADE_SIZE_SKEW_PAUSE",
    "TRADE_SIZE_MOMENT_PAUSE",
    "TRADE_ARRIVAL_INTENSITY_PAUSE",
    "VOLUME_ARRIVAL_INTENSITY_PAUSE",
    "SIGNED_VOLUME_ARRIVAL_INTENSITY_PAUSE",
    "SIGNED_TRADE_ARRIVAL_INTENSITY_PAUSE",
    "TRADE_SIGN_AUTOCORR_PAUSE",
    "SIGNED_VOLUME_AUTOCORR_PAUSE",
    "UNSIGNED_VOLUME_AUTOCORR_PAUSE",
    "VOLUME_SIGN_RETURN_CROSSCORR_PAUSE",
    "TRADE_ARRIVAL_FLAG_RETURN_CROSSCORR_PAUSE",
    "QUOTE_FLAG_INTENSITY_RETURN_CROSSCORR_PAUSE",
    "QUOTE_REVISION_RETURN_CROSSCORR_LATTICE_PAUSE",
    "SPREAD_RETURN_CROSSCORR_PAUSE",
    "KYLE_OFI_RETURN_CROSSCORR_LATTICE_PAUSE",
    "VPIN_RETURN_CROSSCORR_LATTICE_PAUSE",
]


def _gap_x(num: float, den: float) -> float:
    if den <= 0:
        return float("inf")
    return round(float(num) / float(den), 4)


def hub_inventory() -> Dict[str, Any]:
    """What the brain already has (S0–S5, B1–B5, ERS, cockroach, gates)."""
    return {
        "brain_version": BRAIN_VERSION,
        "EDGE_LIFT_PAUSE": EDGE_LIFT_PAUSE,
        "s0_s5": {
            "stages": [
                {
                    "stage_id": s.stage_id,
                    "target_equity": s.target_equity,
                    "serves": s.serves,
                }
                for s in CAPITAL_STAGES
            ],
            "pre_s0_rule": "equity < S0=$10k → stage_band=pre_S0_seed; CAPITAL_STAGES table unchanged",
        },
        "b1_b5": {
            "B1": "PaperEquityFeed / LocalAccountEquityFeed scaffold",
            "B2": "MQH BrainTick mirror (no OrderSend)",
            "B3": "PTISRC claimable mirror gate ≈0.2782%/day",
            "B4": "survivability reweight + HHSO horizon (no day-rate write/sum)",
            "B5": "ENABLE/AllowSend/OrderSend hard latch",
            "skeleton": "BRAINTICK_B1B5_SKELETON_COMPLETE",
        },
        "ers": {
            "prod_mdd_hard": PROD_PROFILE.mdd_hard,
            "research_mdd_hard": RESEARCH_40_PROFILE.mdd_hard,
            "model": "risk_fraction × equity × scale; ≠ broker leverage; ≠ day-rate inflate",
            "max_scale": PROD_PROFILE.max_scale,
        },
        "cockroach_1k": {
            "seed_usd": SEED_1K,
            "profile": research_1k_profile().name,
            "ptisrc_daily_pnl_at_seed": round(
                absolute_daily_profit(SEED_1K, PTISRC_CLAIMABLE_DAILY_RATE), 4
            ),
        },
        "ptisrc_gate": "B3 mirror emit/suppress; product W33 sealed untouched",
        "orthogonal_hooks": "B4 sleeve weights + HHSO time_stop; SURV_RECOVERY paper path",
        "enable_latch": "B5 hard false; parent_signed ≠ live open",
    }


def hub_headroom_table() -> List[Dict[str, Any]]:
    """Evidence bounds for hub levers — physical/math limits, not vibes %."""
    return [
        {
            "lever": "regime_budget",
            "state": "shell_CORE_ONLY",
            "bound": "3 frozen symbols only; no fourth market; no vol-budget day-rate",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0× (shell)",
            "cloud_safe_now": True,
        },
        {
            "lever": "dd_ladder",
            "state": "ERS prod 6→8% / research 30→40%",
            "bound": "scale ∈ [0.5, 3.0]; HARD_STOP blocks entries; scale ≠ day-rate",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0× day-rate; risk_budget up to ×3",
            "cloud_safe_now": True,
        },
        {
            "lever": "cross_market_schedule",
            "state": "SESSION_PAUSED shell",
            "bound": "routing_enabled=false until unpause; cannot diversify live",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0× while paused",
            "cloud_safe_now": True,
        },
        {
            "lever": "self_heal_heartbeat",
            "state": "dry-run heal intent",
            "bound": "stale>300s → heal_intent; never OrderSend",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0× (uptime only)",
            "cloud_safe_now": True,
        },
        {
            "lever": "multi_source_sync",
            "state": "freeze/ERS/equity contract",
            "bound": "desync → issues[]; does not invent pnl",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0×",
            "cloud_safe_now": True,
        },
        {
            "lever": "feature_interaction_weights",
            "state": "design locked; needs CTC screen",
            "bound": "PTIS×CTC only after CTC PASS; barred from inventing rates",
            "moves_day_rate": "only_if_edge_screen_passes",
            "credible_lift_on_claimable": "unknown; BLOCKED_SELF_HOSTED",
            "cloud_safe_now": False,
        },
        {
            "lever": "holding_horizon_stack_HHSO",
            "state": "B4 overlay + scaffold; 24-cell blocked",
            "bound": "Tight/Base/Wide time_stop only; ≠ HCW entry reopen",
            "moves_day_rate": "second_order_cost_only",
            "credible_lift_on_claimable": "≪2.20×; no sealed claim",
            "cloud_safe_now": "partial_overlay_yes_screen_no",
        },
        {
            "lever": "survivability_reweight",
            "state": "B4 weights + SURV_RECOVERY paper path",
            "bound": "MDD 30→40% scale; hard@40%; recovery prefers stable sleeves",
            "moves_day_rate": False,
            "credible_lift_on_claimable": "0× mint; preserves path under DD",
            "cloud_safe_now": True,
        },
    ]


def edge_headroom_table() -> Dict[str, Any]:
    gap = _gap_x(TARGET_DAILY_100X, PTISRC_CLAIMABLE_DAILY_RATE)
    gap_pub = _gap_x(TARGET_DAILY_100X_PUBLISHED, PTISRC_CLAIMABLE_DAILY_RATE)
    return {
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "product_w33_pct_day": round(W33_SEALED_DAILY_RATE * 100.0, 4),
        "claimable_ptisrc_daily": PTISRC_CLAIMABLE_DAILY_RATE,
        "claimable_ptisrc_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4),
        "target_0p61_daily": TARGET_DAILY_100X,
        "target_0p61_published": TARGET_DAILY_100X_PUBLISHED,
        "gap_x_claimable_to_0p61": gap,
        "gap_x_published": gap_pub,
        "no_sum_w33_plus_ptisrc": True,
        "w33_3y_multiple": round(compound_multiple(W33_SEALED_DAILY_RATE), 4),
        "ptisrc_3y_multiple": round(compound_multiple(PTISRC_CLAIMABLE_DAILY_RATE), 4),
        "open_queues": OPEN_EDGE_QUEUES,
        "pause_families_close_space": PAUSE_FAMILIES_CLOSE_SPACE,
        "note": (
            "Only a sealed edge lift (new OOS day-rate under gates) can close "
            f"the ≈{gap}× gap. Hub scale/survivability/HHSO cannot."
        ),
    }


def hub_only_max_credible() -> Dict[str, Any]:
    """Explicit: brain alone cannot mint 0.611%/day under current claimable."""
    eq_500_pt = equity_for_daily_profit(500.0, PTISRC_CLAIMABLE_DAILY_RATE)
    eq_1000_pt = equity_for_daily_profit(1000.0, PTISRC_CLAIMABLE_DAILY_RATE)
    return {
        "max_credible_claimable_daily_rate": PTISRC_CLAIMABLE_DAILY_RATE,
        "max_credible_claimable_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4),
        "can_hub_alone_reach_0p61": False,
        "reason": (
            "Hub levers change risk_budget$, sleeve weights, horizons, sync, "
            "and uptime — none rewrite sealed/claimable day-rate. "
            "ERS max_scale=3 amplifies dollar risk, not %/day."
        ),
        "hub_only_under_claimable": {
            "at_w33_seed_10k_daily_pnl": round(
                absolute_daily_profit(W33_SEED, PTISRC_CLAIMABLE_DAILY_RATE), 4
            ),
            "at_cockroach_1k_daily_pnl": round(
                absolute_daily_profit(SEED_1K, PTISRC_CLAIMABLE_DAILY_RATE), 4
            ),
            "equity_for_500_daily": None if eq_500_pt is None else round(eq_500_pt, 2),
            "equity_for_1000_daily": None if eq_1000_pt is None else round(eq_1000_pt, 2),
            "3y_multiple": round(compound_multiple(PTISRC_CLAIMABLE_DAILY_RATE), 4),
            "vs_100x_gap": _gap_x(100.0, compound_multiple(PTISRC_CLAIMABLE_DAILY_RATE)),
        },
        "second_order_caveat": (
            "HHSO may trim cost drag after sealed screen — still not a path to "
            "mint 0.611%/day without edge lift."
        ),
    }


def remaining_brain_eng() -> Dict[str, Any]:
    """Concrete remaining items — cloud-done vs BLOCKED_SELF_HOSTED."""
    return {
        "cloud_done_this_pack": [
            "pre_S0 / seed_band labeling on BrainTick",
            "DD ladder + regime/schedule/heartbeat/sync hub_ops shells",
            "SURV_RECOVERY paper path on B4 (no bars)",
            "first-principles headroom evidence pack (no vibes %)",
            "B1–B5 skeleton already complete upstream",
        ],
        "cloud_safe_remaining_optional": [
            "LocalAccountEquityFeed bind to real AccountInfo (needs local terminal)",
            "paper soak 24h heartbeat soak against PORT_EA events (local)",
            "survivability trades JSON replay without new bars (optional smoke)",
        ],
        "blocked_self_hosted": [
            q["code"] + " 24-cell screen" for q in OPEN_EDGE_QUEUES
        ],
        "do_not": [
            "fake 24-cell",
            "sum W33+PTISRC",
            "ERS scale as day-rate leverage",
            "reopen PAUSE families",
            "ENABLE from BrainTick",
        ],
    }


def ordered_next_build() -> List[Dict[str, Any]]:
    return [
        {
            "order": 1,
            "item": "Ship hub_ops + headroom pack + pre_S0 (this PR)",
            "where": "cloud",
            "status": "DONE_IN_PACK",
        },
        {
            "order": 2,
            "item": "Local LFS sealed Exness M5 100k + wave runtime",
            "where": "self_hosted",
            "status": "BLOCKED_SELF_HOSTED",
        },
        {
            "order": 3,
            "item": "CTCRC true 24-cell screen",
            "where": "self_hosted",
            "status": "BLOCKED_SELF_HOSTED",
        },
        {
            "order": 4,
            "item": "CTCARC → QRSARC → OTC/CTO lattice",
            "where": "self_hosted",
            "status": "BLOCKED_SELF_HOSTED",
        },
        {
            "order": 5,
            "item": "MLPTIS / survivability trades replay / HHSO 24-cell",
            "where": "self_hosted",
            "status": "BLOCKED_SELF_HOSTED",
        },
        {
            "order": 6,
            "item": "Replace PaperEquityFeed with LocalAccountEquityFeed",
            "where": "self_hosted",
            "status": "BLOCKED_SELF_HOSTED",
        },
        {
            "order": 7,
            "item": "Parent sign-off path outside B5 latch (still AllowSend=false until signed)",
            "where": "human",
            "status": "WAITING_PARENT",
        },
    ]


def build_upgrade_headroom_pack() -> Dict[str, Any]:
    assert_symmetric_scale_contract()
    assert_hub_ops_contract()
    doc = load_freeze()
    core_ok, core_errors = validate_freeze(doc)
    hub_align = build_hub_align_pack()
    hub_ops = build_hub_ops_pack()

    # Smoke: pre-S0 band + hub annotate
    tick_1k = build_brain_tick(
        SEED_1K, peak_equity=SEED_1K, profile=research_1k_profile(), seed_path="cockroach_1k"
    )
    tick_10k = build_brain_tick(W33_SEED, seed_path="w33_10k")

    edge = edge_headroom_table()
    hub_max = hub_only_max_credible()

    return {
        "kind": "trading_brain_upgrade_headroom_deep_research",
        "status": "TRADING_BRAIN_UPGRADE_HEADROOM_RESEARCH_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "success_claim_3y_100x": False,
        "expectation_not_guarantee": True,
        "verdict": {
            "brain_function": "optimistic_on_orchestration",
            "brain_function_zh": (
                "大腦中樞工程已近收口：S0–S5／B1–B5／ERS／$1k／閘／閂齊；"
                "剩餘多係殼補齊同本機 feed——唔係再發明邊。"
            ),
            "edge": "pessimistic_on_0p61_without_sealed_lift",
            "edge_zh": (
                f"可宣稱針仍≈{edge['claimable_ptisrc_pct_day']}%/日，"
                f"距0.61%約{edge['gap_x_claimable_to_0p61']}×；"
                "大腦單獨唔可以印呢個缺口。"
            ),
            "plain": (
                "中樞功能空間樂觀（編排／風控／存活／對賬可雲端收口）；"
                "邊／數學空間悲觀——要真屏抬邊先有機會去到0.61%/日。"
            ),
        },
        "inventory": hub_inventory(),
        "hub_headroom": hub_headroom_table(),
        "edge_headroom": edge,
        "hub_only_max_credible": hub_max,
        "remaining_brain_eng": remaining_brain_eng(),
        "ordered_next_build": ordered_next_build(),
        "smoke": {
            "core_ok": core_ok,
            "core_errors": core_errors,
            "pre_s0_1k_band": stage_band_label(SEED_1K),
            "tick_1k_stage_band": tick_1k.kpi.get("stage_band"),
            "tick_1k_seed_path": tick_1k.kpi.get("seed_path"),
            "tick_10k_stage_band": tick_10k.kpi.get("stage_band"),
            "hub_align_status": hub_align.get("status"),
            "hub_ops_status": hub_ops.get("status"),
        },
        "dual_rate_lock": {
            "w33": W33_SEALED_DAILY_RATE,
            "ptisrc": PTISRC_CLAIMABLE_DAILY_RATE,
            "target_0p61": TARGET_DAILY_100X,
            "no_sum": True,
        },
    }


def assert_upgrade_headroom_contract() -> None:
    pack = build_upgrade_headroom_pack()
    assert pack["status"] == "TRADING_BRAIN_UPGRADE_HEADROOM_RESEARCH_COMPLETE"
    assert pack["ENABLE"] is False
    assert pack["success_claim"] is False
    assert pack["success_claim_3y_100x"] is False
    assert pack["hub_only_max_credible"]["can_hub_alone_reach_0p61"] is False
    assert pack["edge_headroom"]["no_sum_w33_plus_ptisrc"] is True
    assert pack["smoke"]["pre_s0_1k_band"] == "pre_S0_seed"
    gap = pack["edge_headroom"]["gap_x_claimable_to_0p61"]
    assert 2.0 <= gap <= 2.4
    for q in pack["edge_headroom"]["open_queues"]:
        assert q["status"] == "BLOCKED_SELF_HOSTED"
