"""Cockroach equity band transition S0↔S1 (CEBT) — L3 dry-run scaffold.

Hysteresis protocol when paper equity crosses locked CAPITAL_STAGES S0↔S1.
Orthogonal to:
  - cockroach_1k_symmetric_scale: ERS seed=$1k ladders (risk_budget$ only)
  - stage_band_label / classify_stage: instantaneous labels (no hysteresis)
  - CEBT: enter/exit buffers + dry-run intents; never ENABLE / AllowSend

Cloud: synthetic equity path smoke. ENABLE=false. Never mints day-rate.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEED,
)
from a6port.trading_brain import CAPITAL_STAGES, classify_stage, stage_band_label

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "cockroach-equity-band-transition-s0-s1-htf"
CODE = "CEBT"

S0_EQUITY = float(CAPITAL_STAGES[0].target_equity)  # 10_000
S1_EQUITY = float(CAPITAL_STAGES[1].target_equity)  # 50_000


@dataclass(frozen=True)
class CebtProfile:
    # Hysteresis buffers as fraction of stage gap (S1−S0).
    enter_s1_buffer: float = 0.02  # need equity ≥ S1*(1+buf) to enter S1
    exit_s1_buffer: float = 0.02  # drop to S0 only if equity < S1*(1−buf)
    seed_pre_s0: float = 1_000.0  # cockroach seed band
    forbid_enable: bool = True
    forbid_day_rate_mint: bool = True


@dataclass
class BandState:
    band: str  # pre_S0_seed | S0 | S1
    last_transition: Optional[str] = None


def instantaneous_band(equity: float) -> str:
    """Instant label (no hysteresis) — for diagnostics only."""
    return stage_band_label(float(equity))


def transition_step(
    equity: float,
    state: BandState,
    profile: Optional[CebtProfile] = None,
) -> Dict[str, Any]:
    """One dry-run step with hysteresis S0↔S1. pre_S0 uses instant label."""
    profile = profile or CebtProfile()
    eq = float(equity)
    prev = state.band
    intent = "HOLD"
    # pre_S0: below locked S0 seed — no S1 hysteresis yet
    if eq + 1e-9 < S0_EQUITY:
        new_band = "pre_S0_seed"
        if prev != new_band:
            intent = "ENTER_PRE_S0" if prev != "pre_S0_seed" else "HOLD"
            if prev in {"S0", "S1"}:
                intent = "EXIT_TO_PRE_S0"
    else:
        enter_thr = S1_EQUITY * (1.0 + profile.enter_s1_buffer)
        exit_thr = S1_EQUITY * (1.0 - profile.exit_s1_buffer)
        if prev == "S1":
            if eq < exit_thr:
                new_band = "S0"
                intent = "EXIT_S1_TO_S0"
            else:
                new_band = "S1"
                intent = "HOLD_S1"
        else:
            # From pre_S0 or S0
            if eq >= enter_thr:
                new_band = "S1"
                intent = "ENTER_S1"
            else:
                new_band = "S0"
                intent = "ENTER_S0" if prev == "pre_S0_seed" else "HOLD_S0"

    state.band = new_band
    if intent.startswith("ENTER") or intent.startswith("EXIT"):
        state.last_transition = intent
    return {
        "equity": round(eq, 4),
        "band": new_band,
        "instant_band": instantaneous_band(eq),
        "stage_id_locked": classify_stage(eq).stage_id,
        "intent": intent,
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
    }


def run_band_path(
    equities: Sequence[float],
    profile: Optional[CebtProfile] = None,
    start_band: Optional[str] = None,
) -> Dict[str, Any]:
    profile = profile or CebtProfile()
    if not equities:
        return {"ok": False, "reason": "empty_path", "steps": []}
    init = start_band or instantaneous_band(float(equities[0]))
    state = BandState(band=init)
    steps: List[Dict[str, Any]] = []
    for eq in equities:
        steps.append(transition_step(eq, state, profile))
    transitions = [s for s in steps if str(s["intent"]).startswith(("ENTER", "EXIT"))]
    return {
        "ok": True,
        "n_steps": len(steps),
        "n_transitions": len(transitions),
        "final_band": state.band,
        "last_transition": state.last_transition,
        "steps": steps,
        "profile": asdict(profile),
        "s0_equity": S0_EQUITY,
        "s1_equity": S1_EQUITY,
        "w33_seed": W33_SEED,
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
    }


def assert_cebt_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("CEBT ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("CEBT must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("CEBT must not fake 24-cell")
    if pack.get("success_claim") or pack.get("success_claim_3y_100x"):
        raise AssertionError("CEBT must not claim success")


def build_cebt_scaffold_pack(
    equities: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Synthetic cockroach climb: $1k → chatter around S1 → settle S1 → drop."""
    if equities is None:
        equities = (
            1_000.0,
            8_000.0,
            10_000.0,
            40_000.0,
            49_000.0,  # still S0 under enter buffer
            51_500.0,  # enter S1 (≥50k*1.02)
            49_500.0,  # hold S1 (above exit 50k*0.98=49k)
            48_500.0,  # exit to S0
            52_000.0,  # re-enter S1
        )
    path = run_band_path(equities)
    pack = {
        "kind": "cockroach_equity_band_transition",
        "family": FAMILY,
        "code": CODE,
        "status": "CEBT_DRYRUN_SMOKE_OK" if path.get("ok") else "CEBT_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_cockroach_1k_ers": "1k ERS=risk_budget$ ladders; CEBT=S0↔S1 hysteresis intents",
        "vs_stage_band_label": "instant label ≠ buffered transition protocol",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "path": path,
        "blocker_for_live_account_feed": "BLOCKED_SELF_HOSTED",
        "note": (
            "Dry-run only. Band transitions do not mint day-rate; claimable "
            "stays PTISRC ≈0.2782%/day."
        ),
    }
    assert_cebt_redlines(pack)
    return pack
