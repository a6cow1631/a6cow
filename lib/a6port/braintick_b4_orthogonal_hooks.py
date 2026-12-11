"""B4 orthogonal hooks — survivability reweight + HHSO horizon.

May adjust sleeve weights / holding horizon metadata.
NEVER write or sum day-rates (W33 / PTISRC / ERS).
ENABLE=false. No fake thick-edge 24-cell.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
)
from a6port.paper_equity_feed import PaperEquityFeed, PaperEquityFeedConfig
from a6port.trading_brain import build_brain_tick

CLAIMABLE_PCT_DAY = round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4)
MQH_B4_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickB4OrthogonalHooks.mqh"
)

# Align docs/pass-below-sleeve-reweight-survivability-htf-2026-12-11.md
SURV_DEGRADE_START = 0.30
SURV_HARD = 0.40
SURV_MIN_SCALE = 0.50
SURV_CORR_MAX = 0.45
SURV_RECOVERY_STREAK = 3  # consecutive MDD declines → SURV_RECOVERY

# Align HHSO scaffold (≠ HCW entry reopen)
HHSO_MODES = ("HhsoTight", "HhsoBase", "HhsoWide")
HHSO_BASE_TS_H1 = 48
HHSO_TIGHT_MULT = 0.50
HHSO_WIDE_MULT = 1.50
HHSO_BASE_SLEEVE = "perm-temp-impact-share-return-crosscorr-htf"
HHSO_FORBIDDEN_ENTRY = "holding-cost-wall-htf"

DEFAULT_SLEEVES: Tuple[Dict[str, Any], ...] = (
    {"sleeve_id": "ptisrc_session_order", "nominal_weight": 0.50, "kind": "claimable"},
    {"sleeve_id": "ortho_ar_base", "nominal_weight": 0.25, "kind": "research"},
    {"sleeve_id": "w33_product_core", "nominal_weight": 0.25, "kind": "product"},
)


@dataclass(frozen=True)
class SurvivabilityProfile:
    degrade_start: float = SURV_DEGRADE_START
    hard: float = SURV_HARD
    min_scale: float = SURV_MIN_SCALE
    corr_max: float = SURV_CORR_MAX
    recovery_streak: int = SURV_RECOVERY_STREAK


@dataclass
class B4HooksConfig:
    survivability_enabled: bool = True
    hhso_enabled: bool = True
    hhso_mode: str = "HhsoBase"
    surv_profile: SurvivabilityProfile = field(default_factory=SurvivabilityProfile)
    sleeves: Tuple[Dict[str, Any], ...] = DEFAULT_SLEEVES
    # Optional MDD history (oldest→newest). Used for SURV_RECOVERY only.
    mdd_history: Optional[Tuple[float, ...]] = None
    enable: bool = False
    allow_send: bool = False

    def __post_init__(self) -> None:
        if self.enable or self.allow_send:
            raise ValueError("B4 refuses enable/allow_send=true")
        if self.hhso_mode not in HHSO_MODES:
            raise ValueError(f"hhso_mode must be one of {HHSO_MODES}")


@dataclass
class B4HooksResult:
    step: str = "B4"
    ok: bool = True
    day_rate_touched: bool = False
    day_rate_summed: bool = False
    sealed_rate_untouched: bool = True
    survivability: Optional[Dict[str, Any]] = None
    hhso: Optional[Dict[str, Any]] = None
    hooks: List[Dict[str, Any]] = field(default_factory=list)
    ENABLE: bool = False
    AllowSend: bool = False
    tick: Optional[Dict[str, Any]] = None
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def mdd_from_equity(equity: float, peak_equity: float) -> float:
    peak = max(float(peak_equity), float(equity), 1e-12)
    return max(0.0, 1.0 - float(equity) / peak)


def survivability_scale(mdd: float, profile: SurvivabilityProfile) -> Tuple[float, str, bool]:
    """Return (scale, event, block_new_entries). Never a day-rate."""
    if mdd >= profile.hard:
        return 0.0, "SURV_HARD_STOP", True
    if mdd < profile.degrade_start:
        return 1.0, "SURV_NOMINAL", False
    # Linear degrade: degrade_start → 1.0 ; hard → min_scale
    span = profile.hard - profile.degrade_start
    t = (mdd - profile.degrade_start) / span if span > 0 else 1.0
    scale = 1.0 + t * (profile.min_scale - 1.0)
    return float(scale), "SURV_SCALE_DOWN", False


def recovery_streak_met(
    mdd_history: Optional[Sequence[float]],
    streak: int = SURV_RECOVERY_STREAK,
) -> bool:
    """True when MDD declines for `streak` consecutive steps (paper path)."""
    if not mdd_history or len(mdd_history) < streak + 1:
        return False
    tail = list(mdd_history[-(streak + 1) :])
    return all(tail[i + 1] < tail[i] - 1e-12 for i in range(streak))


def _prefer_stable_sleeves(
    sleeves: Tuple[Dict[str, Any], ...],
    scale: float,
) -> Dict[str, float]:
    """Recovery bias: overweight claimable/product, underweight research."""
    scored: List[Tuple[str, float, float]] = []
    for s in sleeves:
        sid = str(s["sleeve_id"])
        nw = float(s.get("nominal_weight", 0.0))
        kind = str(s.get("kind", "research"))
        bias = 1.25 if kind in ("claimable", "product") else 0.75
        scored.append((sid, nw * bias, nw))
    total = sum(x[1] for x in scored) or 1.0
    weights: Dict[str, float] = {}
    for sid, biased, _nw in scored:
        weights[sid] = round((biased / total) * scale, 6)
    return weights


def reweight_sleeves(
    sleeves: Tuple[Dict[str, Any], ...],
    equity: float,
    peak_equity: float,
    profile: Optional[SurvivabilityProfile] = None,
    mdd_history: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    profile = profile or SurvivabilityProfile()
    mdd = mdd_from_equity(equity, peak_equity)
    scale, event, block = survivability_scale(mdd, profile)
    recovery = False
    if (
        not block
        and mdd > 0.0
        and recovery_streak_met(mdd_history, profile.recovery_streak)
    ):
        event = "SURV_RECOVERY"
        recovery = True
        weights = _prefer_stable_sleeves(sleeves, scale)
    else:
        weights = {}
        for s in sleeves:
            sid = str(s["sleeve_id"])
            nw = float(s.get("nominal_weight", 0.0))
            weights[sid] = round(nw * scale, 6)
    return {
        "kind": "survivability_reweight",
        "applied": True,
        "day_rate_touched": False,
        "mdd": round(mdd, 6),
        "scale": round(scale, 6),
        "event": event,
        "block_new_entries": block,
        "recovery": recovery,
        "weights": weights,
        "profile": asdict(profile),
        "orthogonal_to": "equity_risk_scale (risk_fraction vs sleeve weights)",
        "detail": (
            "sleeve weights; ≠ day-rate; ≠ ERS risk_budget"
            + ("; recovery prefers stable sleeves" if recovery else "")
        ),
    }


def hhso_horizon_bars(base_ts: int, mode: str) -> int:
    if mode == "HhsoTight":
        return max(1, int(round(base_ts * HHSO_TIGHT_MULT)))
    if mode == "HhsoWide":
        return max(1, int(round(base_ts * HHSO_WIDE_MULT)))
    return int(base_ts)


def build_hhso_overlay(mode: str = "HhsoBase") -> Dict[str, Any]:
    if mode not in HHSO_MODES:
        raise ValueError(f"hhso_mode must be one of {HHSO_MODES}")
    ts = hhso_horizon_bars(HHSO_BASE_TS_H1, mode)
    return {
        "kind": "hhso_horizon",
        "applied": True,
        "day_rate_touched": False,
        "mode": mode,
        "base_ts_h1": HHSO_BASE_TS_H1,
        "time_stop_bars": ts,
        "base_sleeve": HHSO_BASE_SLEEVE,
        "forbidden_entry_family": HHSO_FORBIDDEN_ENTRY,
        "not_hcw_entry_reopen": True,
        "detail": "holding-horizon stack-opt; ≠ day-rate; ≠ HCW entry reopen",
    }


def assert_no_day_rate_mutation(
    before_kpi: Dict[str, Any],
    after_kpi: Dict[str, Any],
) -> None:
    sealed_b = float(before_kpi.get("sealed_daily_rate", W33_SEALED_DAILY_RATE))
    sealed_a = float(after_kpi.get("sealed_daily_rate", W33_SEALED_DAILY_RATE))
    if abs(sealed_a - sealed_b) > 1e-12:
        raise RuntimeError("B4 must not mutate sealed_daily_rate")
    if abs(sealed_a - W33_SEALED_DAILY_RATE) > 1e-9:
        raise RuntimeError("B4 must leave product W33 sealed rate")
    # Forbid inventing a summed rate field
    for bad in (
        "summed_w33_ptisrc",
        "summed_day_rate",
        "day_rate_sum",
        "b4_inflated_daily_rate",
    ):
        if after_kpi.get(bad):
            raise RuntimeError(f"B4 forbids {bad}")


def apply_b4_hooks(
    tick_dict: Dict[str, Any],
    equity: float,
    peak_equity: float,
    cfg: Optional[B4HooksConfig] = None,
) -> B4HooksResult:
    """Annotate tick with orthogonal hook metadata; never rewrite day-rate."""
    cfg = cfg or B4HooksConfig()
    out = deepcopy(tick_dict)
    kpi_before = dict(out.get("kpi") or {})
    kpi = dict(kpi_before)

    hooks: List[Dict[str, Any]] = []
    surv: Optional[Dict[str, Any]] = None
    hhso: Optional[Dict[str, Any]] = None

    if cfg.survivability_enabled:
        surv = reweight_sleeves(
            cfg.sleeves,
            equity,
            peak_equity,
            cfg.surv_profile,
            mdd_history=cfg.mdd_history,
        )
        hooks.append(
            {
                "name": "survivability_reweight",
                "kind": "survivability_reweight",
                "applied": True,
                "day_rate_touched": False,
                "detail": surv["detail"],
                "event": surv["event"],
                "scale": surv["scale"],
                "recovery": surv.get("recovery", False),
            }
        )
        kpi["b4_surv_event"] = surv["event"]
        kpi["b4_surv_scale"] = surv["scale"]
        kpi["b4_surv_mdd"] = surv["mdd"]
        kpi["b4_surv_block_new"] = surv["block_new_entries"]
        kpi["b4_surv_weights"] = surv["weights"]
        kpi["b4_surv_recovery"] = bool(surv.get("recovery"))
    else:
        hooks.append(
            {
                "name": "survivability_reweight",
                "kind": "survivability_reweight",
                "applied": False,
                "day_rate_touched": False,
                "detail": "disabled",
            }
        )

    if cfg.hhso_enabled:
        hhso = build_hhso_overlay(cfg.hhso_mode)
        hooks.append(
            {
                "name": "hhso_horizon",
                "kind": "hhso_horizon",
                "applied": True,
                "day_rate_touched": False,
                "detail": hhso["detail"],
                "mode": hhso["mode"],
                "time_stop_bars": hhso["time_stop_bars"],
            }
        )
        kpi["b4_hhso_mode"] = hhso["mode"]
        kpi["b4_hhso_time_stop_bars"] = hhso["time_stop_bars"]
        kpi["b4_hhso_base_sleeve"] = hhso["base_sleeve"]
        kpi["b4_hhso_not_hcw_entry"] = True
    else:
        hooks.append(
            {
                "name": "hhso_horizon",
                "kind": "hhso_horizon",
                "applied": False,
                "day_rate_touched": False,
                "detail": "disabled",
            }
        )

    kpi["b4_day_rate_touched"] = False
    kpi["b4_day_rate_summed"] = False
    kpi["b4_orthogonal"] = True
    # Preserve product sealed
    kpi["sealed_daily_rate"] = float(
        kpi_before.get("sealed_daily_rate") or W33_SEALED_DAILY_RATE
    )
    if abs(kpi["sealed_daily_rate"] - W33_SEALED_DAILY_RATE) > 1e-9:
        kpi["sealed_daily_rate"] = W33_SEALED_DAILY_RATE
    kpi["product_sealed_daily_rate"] = W33_SEALED_DAILY_RATE

    assert_no_day_rate_mutation(kpi_before, kpi)

    out["kpi"] = kpi
    out["ENABLE"] = False
    out["AllowSend"] = False
    out["success_claim"] = False
    out["success_claim_capital_scale"] = False
    out["b4"] = {
        "survivability": surv,
        "hhso": hhso,
        "day_rate_touched": False,
        "day_rate_summed": False,
    }

    if any(h.get("day_rate_touched") for h in hooks):
        raise RuntimeError("B4 hooks must not touch day-rate")

    return B4HooksResult(
        day_rate_touched=False,
        day_rate_summed=False,
        sealed_rate_untouched=True,
        survivability=surv,
        hhso=hhso,
        hooks=hooks,
        tick=out,
        note="Orthogonal weights/horizon only; sealed day-rate untouched; no rate sum",
    )


def run_b4_on_paper_feed(
    *,
    max_days: int = 42,
    sample_every: int = 21,
    hhso_mode: str = "HhsoBase",
) -> Dict[str, Any]:
    """PaperEquityFeed samples through B4 (cloud; no bars; no 24-cell)."""
    cfg = B4HooksConfig(hhso_mode=hhso_mode)
    feed = PaperEquityFeed(
        PaperEquityFeedConfig(
            seed_usd=1000.0,
            daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            max_days=max_days,
            sample_every=sample_every,
            use_cockroach_ers=True,
        )
    )
    samples: List[Dict[str, Any]] = []
    while True:
        rec = feed.step()
        day = rec["paper_day"]
        keep = (
            day == 0
            or day == feed.cfg.max_days
            or (sample_every > 0 and day % sample_every == 0)
        )
        if keep:
            brain = build_brain_tick(
                rec["equity"], peak_equity=rec["peak_equity"], profile=feed.profile
            ).to_dict()
            sealed_before = brain["kpi"]["sealed_daily_rate"]
            gated = apply_b4_hooks(
                brain, rec["equity"], rec["peak_equity"], cfg
            )
            assert gated.tick is not None
            samples.append(
                {
                    "paper_day": day,
                    "equity": rec["equity"],
                    "mdd": gated.survivability["mdd"] if gated.survivability else None,
                    "surv_event": gated.survivability["event"]
                    if gated.survivability
                    else None,
                    "surv_scale": gated.survivability["scale"]
                    if gated.survivability
                    else None,
                    "hhso_mode": gated.hhso["mode"] if gated.hhso else None,
                    "hhso_ts": gated.hhso["time_stop_bars"] if gated.hhso else None,
                    "sealed_before": sealed_before,
                    "sealed_after": gated.tick["kpi"]["sealed_daily_rate"],
                    "day_rate_touched": gated.day_rate_touched,
                    "ENABLE": False,
                }
            )
        if day >= feed.cfg.max_days:
            break
    return {
        "n_samples": len(samples),
        "samples": samples,
        "all_sealed_untouched": all(
            abs(s["sealed_before"] - s["sealed_after"]) < 1e-12 for s in samples
        ),
        "all_no_day_rate": all(not s["day_rate_touched"] for s in samples),
        "claimable_pct_day": CLAIMABLE_PCT_DAY,
    }


def build_b4_orthogonal_hooks_pack() -> Dict[str, Any]:
    path = run_b4_on_paper_feed(max_days=42, sample_every=21)
    # MDD40 stress: force peak high so scale hits hard stop
    tick = build_brain_tick(600.0, peak_equity=1000.0).to_dict()
    hard = apply_b4_hooks(tick, 600.0, 1000.0)
    assert hard.survivability is not None
    # Nominal path
    tick_ok = build_brain_tick(1000.0, peak_equity=1000.0).to_dict()
    nom = apply_b4_hooks(tick_ok, 1000.0, 1000.0)
    # SURV_RECOVERY paper path: declining MDD streak while still underwater
    # equity=850 peak=1000 → mdd=0.15 < degrade_start; history declines
    hist = (0.28, 0.24, 0.20, 0.15)
    tick_rec = build_brain_tick(850.0, peak_equity=1000.0).to_dict()
    rec = apply_b4_hooks(
        tick_rec,
        850.0,
        1000.0,
        B4HooksConfig(mdd_history=hist),
    )
    assert rec.survivability is not None
    # HHSO modes distinct
    modes = {m: hhso_horizon_bars(HHSO_BASE_TS_H1, m) for m in HHSO_MODES}
    return {
        "kind": "braintick_b4_orthogonal_hooks_pack",
        "status": "BRAINTICK_B4_ORTHOGONAL_HOOKS_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "connect_real_account": False,
        "gate_relaxed": False,
        "success_claim": False,
        "expectation_not_guarantee": True,
        "day_rate_touched": False,
        "day_rate_summed": False,
        "claimable_ptisrc_pct_day": CLAIMABLE_PCT_DAY,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "oneshot_nominal": {
            "event": nom.survivability["event"] if nom.survivability else None,
            "scale": nom.survivability["scale"] if nom.survivability else None,
            "hhso_ts": nom.hhso["time_stop_bars"] if nom.hhso else None,
            "sealed": nom.tick["kpi"]["sealed_daily_rate"] if nom.tick else None,
        },
        "oneshot_mdd40": {
            "event": hard.survivability["event"],
            "scale": hard.survivability["scale"],
            "block_new": hard.survivability["block_new_entries"],
            "mdd": hard.survivability["mdd"],
        },
        "oneshot_recovery": {
            "event": rec.survivability["event"],
            "recovery": rec.survivability.get("recovery"),
            "mdd": rec.survivability["mdd"],
            "weights": rec.survivability["weights"],
            "sealed": rec.tick["kpi"]["sealed_daily_rate"] if rec.tick else None,
        },
        "hhso_modes_h1": modes,
        "paper_path": {
            "n_samples": path["n_samples"],
            "head": path["samples"][:1],
            "tail": path["samples"][-1:],
            "all_sealed_untouched": path["all_sealed_untouched"],
            "all_no_day_rate": path["all_no_day_rate"],
        },
        "mqh_b4_path": MQH_B4_PATH,
        "red_lines": {
            "no_day_rate_write": True,
            "no_day_rate_sum": True,
            "no_overwrite_w33_sealed": True,
            "ENABLE": False,
            "no_fake_24_cell": True,
            "not_hcw_entry_reopen": True,
        },
        "docs": [
            "docs/braintick-b4-orthogonal-hooks-2026-12-11.md",
            "docs/pass-below-sleeve-reweight-survivability-htf-2026-12-11.md",
            "docs/holding-horizon-cost-wall-stack-opt-htf-2026-12-11.md",
            "docs/braintick-b3-ptisrc-gate-2026-12-11.md",
        ],
    }


def assert_b4_orthogonal_hooks_contract() -> None:
    try:
        B4HooksConfig(enable=True)
        raise RuntimeError("must refuse enable")
    except ValueError:
        pass
    tick = build_brain_tick(1000.0).to_dict()
    sealed0 = tick["kpi"]["sealed_daily_rate"]
    r = apply_b4_hooks(tick, 1000.0, 1000.0)
    assert r.tick is not None
    if r.day_rate_touched or r.day_rate_summed:
        raise RuntimeError("day-rate mutation")
    if abs(r.tick["kpi"]["sealed_daily_rate"] - sealed0) > 1e-12:
        raise RuntimeError("sealed mutated")
    if abs(r.tick["kpi"]["sealed_daily_rate"] - W33_SEALED_DAILY_RATE) > 1e-12:
        raise RuntimeError("sealed not W33")
    # Recovery path must not touch day-rate
    hist = (0.28, 0.24, 0.20, 0.15)
    r2 = apply_b4_hooks(
        build_brain_tick(850.0, peak_equity=1000.0).to_dict(),
        850.0,
        1000.0,
        B4HooksConfig(mdd_history=hist),
    )
    assert r2.survivability is not None
    if r2.survivability["event"] != "SURV_RECOVERY":
        raise RuntimeError("expected SURV_RECOVERY")
    if r2.day_rate_touched:
        raise RuntimeError("recovery touched day-rate")
    # hard stop
    hard = apply_b4_hooks(
        build_brain_tick(600.0, peak_equity=1000.0).to_dict(), 600.0, 1000.0
    )
    assert hard.survivability is not None
    if hard.survivability["event"] != "SURV_HARD_STOP":
        raise RuntimeError("expected SURV_HARD_STOP at MDD40")
    if hard.survivability["scale"] != 0.0:
        raise RuntimeError("hard scale must be 0")
    # HHSO order
    t = hhso_horizon_bars(HHSO_BASE_TS_H1, "HhsoTight")
    b = hhso_horizon_bars(HHSO_BASE_TS_H1, "HhsoBase")
    w = hhso_horizon_bars(HHSO_BASE_TS_H1, "HhsoWide")
    if not (t < b < w):
        raise RuntimeError(f"HHSO order {t},{b},{w}")
    pack = build_b4_orthogonal_hooks_pack()
    if pack["status"] != "BRAINTICK_B4_ORTHOGONAL_HOOKS_COMPLETE":
        raise RuntimeError("pack")
    if not pack["paper_path"]["all_sealed_untouched"]:
        raise RuntimeError("paper sealed")
    if not pack["paper_path"]["all_no_day_rate"]:
        raise RuntimeError("paper day-rate")


__all__ = [
    "B4HooksConfig",
    "B4HooksResult",
    "SurvivabilityProfile",
    "apply_b4_hooks",
    "assert_b4_orthogonal_hooks_contract",
    "build_b4_orthogonal_hooks_pack",
    "build_hhso_overlay",
    "hhso_horizon_bars",
    "reweight_sleeves",
    "run_b4_on_paper_feed",
]
