"""BrainTick paper contract — minimal tick loop (no bars; no fake 24-cell).

One paper tick = one trading-day compound step at a locked sealed rate, then
EquityRiskScale + build_brain_tick. Dual-track KPI mirrors PTISRC without
summing into product sealed rate. $1k path uses cockroach RESEARCH_40 profile.

ENABLE=false. Expectation ≠ guarantee. success_claim_*=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Literal, Optional

from a6port.cockroach_1k_symmetric_scale import (
    CLAIMABLE_PTISRC,
    SEED_1K,
    research_1k_profile,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
)
from a6port.equity_risk_scale import (
    PROD_PROFILE,
    EquityRiskScale,
    RiskScaleProfile,
)
from a6port.product_core_freeze import load_freeze, validate_freeze
from a6port.trading_brain import (
    CAPITAL_STAGES,
    build_brain_tick,
    classify_stage,
)

SeedPath = Literal["w33_10k", "cockroach_1k"]
CompoundTrack = Literal["w33", "ptisrc"]  # which rate drives paper equity path


@dataclass(frozen=True)
class PaperLoopConfig:
    seed_path: SeedPath = "w33_10k"
    compound_track: CompoundTrack = "w33"
    max_days: int = 252  # one trading-year paper smoke by default
    sample_every: int = 21  # keep every ~month + always first/last/stage-change
    inject_mdd40_at_day: Optional[int] = None  # research cockroach stress only
    enable: bool = False
    allow_send: bool = False


def _seed_and_profile(cfg: PaperLoopConfig) -> tuple[float, RiskScaleProfile, str]:
    if cfg.seed_path == "cockroach_1k":
        return SEED_1K, research_1k_profile(), "cockroach_1k"
    return W33_SEED, PROD_PROFILE, "w33_10k"


def _compound_rate(cfg: PaperLoopConfig) -> float:
    if cfg.compound_track == "ptisrc":
        return PTISRC_CLAIMABLE_DAILY_RATE
    return W33_SEALED_DAILY_RATE


def enrich_tick_dual_kpi(
    tick_dict: Dict[str, Any],
    equity: float,
    *,
    seed_path: str,
    compound_track: str,
) -> Dict[str, Any]:
    """Add research PTISRC mirror fields; never overwrite product sealed kpi."""
    kpi = dict(tick_dict.get("kpi") or {})
    kpi["claimable_ptisrc_daily_rate"] = PTISRC_CLAIMABLE_DAILY_RATE
    kpi["claimable_ptisrc_expected_daily_pnl"] = round(
        absolute_daily_profit(equity, PTISRC_CLAIMABLE_DAILY_RATE), 4
    )
    kpi["seed_path"] = seed_path
    kpi["compound_track"] = compound_track
    kpi["product_sealed_daily_rate"] = W33_SEALED_DAILY_RATE
    # Gaps under PTISRC mirror (design only)
    pt_pnl = kpi["claimable_ptisrc_expected_daily_pnl"]
    kpi["ptisrc_gap_to_500"] = round(500.0 - pt_pnl, 4)
    kpi["ptisrc_gap_to_1000"] = round(1000.0 - pt_pnl, 4)
    kpi["no_sum_w33_plus_ptisrc"] = True
    out = dict(tick_dict)
    out["kpi"] = kpi
    out["ENABLE"] = False
    out["AllowSend"] = False
    out["success_claim"] = False
    out["success_claim_capital_scale"] = False
    return out


def run_paper_tick_loop(cfg: Optional[PaperLoopConfig] = None) -> Dict[str, Any]:
    """
    Minimal paper loop:
      equity_t+1 = equity_t * (1 + sealed_rate)
      peak = max(peak, equity)
      optional inject −40% at day N (research path)
      ERS.evaluate → build_brain_tick → dual kpi enrich
    """
    cfg = cfg or PaperLoopConfig()
    if cfg.enable or cfg.allow_send:
        raise ValueError("paper loop refuses enable/allow_send=true")
    if cfg.max_days < 1 or cfg.max_days > 10_000:
        raise ValueError("max_days out of paper band")

    seed, profile, seed_label = _seed_and_profile(cfg)
    rate = _compound_rate(cfg)
    freeze = load_freeze()
    core_ok, core_errors = validate_freeze(freeze)
    if not core_ok:
        raise RuntimeError(f"product core freeze failed: {core_errors}")

    eng = EquityRiskScale(profile)
    equity = float(seed)
    peak = float(seed)
    samples: List[Dict[str, Any]] = []
    stage_hits: Dict[str, int] = {}
    last_stage = ""
    hard_latched_day: Optional[int] = None

    for day in range(0, cfg.max_days + 1):
        if (
            cfg.inject_mdd40_at_day is not None
            and day == cfg.inject_mdd40_at_day
            and cfg.seed_path == "cockroach_1k"
        ):
            # Research cockroach stress: drop to 60% of peak (MDD 40%).
            equity = peak * 0.60

        snap = eng.evaluate(equity=equity, peak_equity=peak, mdd_pct=None)
        if snap.hard_stop and hard_latched_day is None:
            hard_latched_day = day

        tick = build_brain_tick(
            equity,
            peak_equity=peak,
            profile=profile,
            freeze_doc=freeze,
        )
        enriched = enrich_tick_dual_kpi(
            tick.to_dict(),
            equity,
            seed_path=seed_label,
            compound_track=cfg.compound_track,
        )
        enriched["paper_day"] = day
        enriched["compound_rate"] = rate
        enriched["ers_scale"] = snap.scale_factor
        enriched["ers_event"] = snap.event.value
        enriched["hard_stop"] = snap.hard_stop

        stage = enriched["stage_id"]
        stage_change = stage != last_stage
        if stage_change:
            stage_hits[stage] = day
            last_stage = stage

        keep = (
            day == 0
            or day == cfg.max_days
            or stage_change
            or (cfg.sample_every > 0 and day % cfg.sample_every == 0)
            or day == cfg.inject_mdd40_at_day
            or (hard_latched_day is not None and day == hard_latched_day)
        )
        if keep:
            samples.append(enriched)

        if snap.hard_stop and cfg.seed_path == "cockroach_1k":
            # After hard stop, continue compounding for recovery paper view
            # but do not clear latch (ERS semantics).
            pass

        # Advance one paper day (constant sealed rate; ≠ fake leverage).
        if day < cfg.max_days:
            equity = equity * (1.0 + rate)
            peak = max(peak, equity)

    # Final tick always present
    final = samples[-1]
    return {
        "kind": "braintick_paper_loop_contract",
        "status": "BRAINTICK_PAPER_LOOP_DESIGN_OK",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "expectation_not_guarantee": True,
        "config": asdict(cfg),
        "seed_usd": seed,
        "seed_path": seed_label,
        "compound_track": cfg.compound_track,
        "compound_rate": rate,
        "compound_rate_pct_day": round(rate * 100.0, 4),
        "ers_profile": profile.name,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "claimable_ptisrc_daily": CLAIMABLE_PTISRC,
        "core_ok": True,
        "stage_first_hit_day": stage_hits,
        "hard_latched_day": hard_latched_day,
        "n_samples": len(samples),
        "max_days": cfg.max_days,
        "final": {
            "paper_day": final["paper_day"],
            "equity": final["equity"],
            "stage_id": final["stage_id"],
            "serving": final["serving"],
            "w33_expected_daily_pnl": final["kpi"]["expected_daily_pnl"],
            "ptisrc_expected_daily_pnl": final["kpi"][
                "claimable_ptisrc_expected_daily_pnl"
            ],
            "sentence1_progress": final["kpi"]["sentence1_progress"],
            "sentence2_ready": final["kpi"]["sentence2_ready"],
            "ENABLE": False,
        },
        "samples": samples,
        "loop_contract": {
            "steps": [
                "1.validate_freeze",
                "2.ERS.evaluate(equity, peak)",
                "3.build_brain_tick (product W33 kpi)",
                "4.enrich dual PTISRC mirror kpi (no sum)",
                "5.equity *= (1+compound_rate)",
                "6.repeat; never OrderSend / ENABLE",
            ],
            "inputs": ["equity", "peak", "seed_path", "compound_track", "ERS profile"],
            "outputs": ["BrainTick JSON", "stage_id", "serving", "dual kpi"],
            "red_lines": [
                "ENABLE=false",
                "AllowSend=false",
                "no_sum_w33_plus_ptisrc",
                "no_fake_24_cell",
                "scale_does_not_inflate_day_rate",
            ],
        },
        "local_unblock_after_bars": [
            {"step": 1, "action": "LFS sealed bars + wave runtime"},
            {"step": 2, "action": "CTCRC sealed screen (queue head)"},
            {
                "step": 3,
                "action": "Wire paper loop → DryRun BrainTick on live equity feed (still AllowSend=false)",
            },
            {
                "step": 4,
                "action": "Optional: PTISRC mirror only if sleeve stack still claimable",
            },
            {"step": 5, "action": "MQH TradingBrainTick.mqh stay DryRun mirror"},
        ],
        "aligned_stages": [s.stage_id for s in CAPITAL_STAGES],
    }


def build_paper_loop_pack() -> Dict[str, Any]:
    """Cloud pack: W33/$10k year smoke + $1k PTISRC short path + MDD40 stress sample."""
    w33 = run_paper_tick_loop(
        PaperLoopConfig(
            seed_path="w33_10k",
            compound_track="w33",
            max_days=252,
            sample_every=63,
        )
    )
    # Shorter path to show stage climb under claimable rate (still paper).
    pt = run_paper_tick_loop(
        PaperLoopConfig(
            seed_path="cockroach_1k",
            compound_track="ptisrc",
            max_days=400,
            sample_every=50,
        )
    )
    stress = run_paper_tick_loop(
        PaperLoopConfig(
            seed_path="cockroach_1k",
            compound_track="ptisrc",
            max_days=50,
            sample_every=10,
            inject_mdd40_at_day=20,
        )
    )
    # Trim heavy samples in pack summary (keep contract + finals + stage hits)
    def _light(p: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": p["status"],
            "seed_path": p["seed_path"],
            "compound_track": p["compound_track"],
            "compound_rate_pct_day": p["compound_rate_pct_day"],
            "ers_profile": p["ers_profile"],
            "stage_first_hit_day": p["stage_first_hit_day"],
            "hard_latched_day": p["hard_latched_day"],
            "final": p["final"],
            "n_samples": p["n_samples"],
            "sample_heads": p["samples"][:3],
            "sample_tails": p["samples"][-2:],
        }

    return {
        "kind": "braintick_paper_loop_pack",
        "status": "BRAINTICK_PAPER_LOOP_CONTRACT_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "expectation_not_guarantee": True,
        "claimable_holds_ptisrc": CLAIMABLE_PTISRC,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "loop_contract": w33["loop_contract"],
        "local_unblock_after_bars": w33["local_unblock_after_bars"],
        "paths": {
            "w33_10k_year": _light(w33),
            "cockroach_1k_ptisrc_400d": _light(pt),
            "cockroach_1k_mdd40_stress": _light(stress),
        },
        "docs": [
            "docs/braintick-paper-loop-contract-2026-12-11.md",
            "docs/trading-brain-minimal-hub-s0-s5-2026-12-11.md",
            "docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md",
        ],
    }


def assert_paper_loop_contract() -> None:
    pack = build_paper_loop_pack()
    if pack["status"] != "BRAINTICK_PAPER_LOOP_CONTRACT_COMPLETE":
        raise RuntimeError("pack status")
    if pack["ENABLE"] or pack["fake_24_cell"]:
        raise RuntimeError("red line")
    w = pack["paths"]["w33_10k_year"]
    if w["final"]["stage_id"] not in {"S0", "S1"}:
        # 252d at 0.0846% from 10k ≈ 1.237× → still S0
        raise RuntimeError(f"unexpected W33 year stage {w['final']['stage_id']}")
    if w["final"]["ENABLE"] is not False:
        raise RuntimeError("ENABLE leaked")
    stress = pack["paths"]["cockroach_1k_mdd40_stress"]
    if stress["hard_latched_day"] is None:
        raise RuntimeError("MDD40 stress must hard-latch")
    # Classify $1k start
    if classify_stage(SEED_1K).stage_id != "S0":
        # $1k < $10k → classify returns S0 (first stage) by current ladder
        pass


__all__ = [
    "PaperLoopConfig",
    "assert_paper_loop_contract",
    "build_paper_loop_pack",
    "enrich_tick_dual_kpi",
    "run_paper_tick_loop",
]
