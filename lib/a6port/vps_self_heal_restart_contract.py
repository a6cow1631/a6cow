"""VPS self-heal restart contract (VSHC) — L4b cloud scaffold.

Full restart state machine:
  DETECT → DRAIN → RESTART → RECONCILE → RESUME_PAPER

Uptime / restart ops path only. Does NOT mint day-rate.
Never ENABLE / AllowSend / OrderSend.

Orthogonal to:
  - hub self_heal_heartbeat: stale tick → heal_intent flag (rename cousin SKIP'd)
  - KSLD: severity ops halt ladder (WARN→HARD_HALT)
  - MSER: cross-feed $ reconcile → RISK_FREEZE
  - CEBT: S0↔S1 equity-band hysteresis

Cloud: synthetic fault→restart dry-run smoke. ENABLE=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "vps-self-heal-restart-contract-htf"
CODE = "VSHC"

# Heartbeat rename cousin is SKIP'd — VSHC is the full restart contract.
SKIP_HEARTBEAT_RENAME_COUSIN = "self-heal-heartbeat-rename-htf"

PHASES: Sequence[str] = (
    "NOMINAL",
    "DETECT",
    "DRAIN",
    "RESTART",
    "RECONCILE",
    "RESUME_PAPER",
)


@dataclass(frozen=True)
class VshcProfile:
    max_stale_sec: float = 300.0
    require_drain_before_restart: bool = True
    require_reconcile_before_resume: bool = True
    forbid_enable: bool = True
    forbid_order_send: bool = True
    forbid_day_rate_mint: bool = True


@dataclass
class RestartState:
    phase: str = "NOMINAL"
    fault: Optional[str] = None
    drain_complete: bool = False
    restart_complete: bool = False
    reconcile_ok: bool = False
    resume_paper: bool = False
    cycle: int = 0


def _phase_rank(phase: str) -> int:
    try:
        return list(PHASES).index(phase)
    except ValueError:
        return 0


def step_restart_contract(
    *,
    stale_sec: float = 0.0,
    process_alive: bool = True,
    equity_feeds_agree: bool = True,
    clear: bool = False,
    state: Optional[RestartState] = None,
    profile: Optional[VshcProfile] = None,
) -> Dict[str, Any]:
    """One dry-run step of the VPS restart contract.

    Advances NOMINAL→DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER→NOMINAL.
    Never flips ENABLE / AllowSend / OrderSend.
    """
    profile = profile or VshcProfile()
    state = state or RestartState()
    prev = state.phase
    intent = "HOLD"

    if clear and state.phase in {"RESUME_PAPER", "NOMINAL"}:
        state.phase = "NOMINAL"
        state.fault = None
        state.drain_complete = False
        state.restart_complete = False
        state.reconcile_ok = False
        state.resume_paper = False
        intent = "CLEAR_TO_NOMINAL"
    elif state.phase == "NOMINAL":
        fault = None
        if not process_alive:
            fault = "process_dead"
        elif float(stale_sec) > profile.max_stale_sec + 1e-12:
            fault = "stale_heartbeat"
        if fault:
            state.phase = "DETECT"
            state.fault = fault
            state.cycle += 1
            intent = "DETECT_FAULT"
        else:
            intent = "HOLD_NOMINAL"
    elif state.phase == "DETECT":
        state.phase = "DRAIN"
        intent = "BEGIN_DRAIN"
    elif state.phase == "DRAIN":
        state.drain_complete = True
        if profile.require_drain_before_restart:
            state.phase = "RESTART"
            intent = "DRAIN_DONE_RESTART"
        else:
            state.phase = "RESTART"
            intent = "SKIP_DRAIN_RESTART"
    elif state.phase == "RESTART":
        state.restart_complete = True
        state.phase = "RECONCILE"
        intent = "RESTART_DONE_RECONCILE"
    elif state.phase == "RECONCILE":
        if equity_feeds_agree:
            state.reconcile_ok = True
            if profile.require_reconcile_before_resume:
                state.phase = "RESUME_PAPER"
                intent = "RECONCILE_OK_RESUME_PAPER"
            else:
                state.phase = "NOMINAL"
                intent = "RECONCILE_OK_NOMINAL"
        else:
            state.reconcile_ok = False
            intent = "HOLD_RECONCILE_DRIFT"
            # Stay in RECONCILE until feeds agree — no ENABLE bypass
    elif state.phase == "RESUME_PAPER":
        state.resume_paper = True
        state.phase = "NOMINAL"
        intent = "RESUME_PAPER_TO_NOMINAL"
        state.fault = None
        state.drain_complete = False
        state.restart_complete = False
        state.reconcile_ok = False
        state.resume_paper = False

    return {
        "stale_sec": round(float(stale_sec), 3),
        "process_alive": bool(process_alive),
        "equity_feeds_agree": bool(equity_feeds_agree),
        "phase": state.phase,
        "prev_phase": prev,
        "intent": intent,
        "fault": state.fault,
        "cycle": state.cycle,
        "phase_rank": _phase_rank(state.phase),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "affects": "uptime_restart_contract",
        "affects_day_rate": False,
        "day_rate_minted": False,
        "is_heartbeat_rename": False,
    }


def run_restart_path(
    events: Sequence[Dict[str, Any]],
    *,
    profile: Optional[VshcProfile] = None,
) -> Dict[str, Any]:
    """Run a synthetic event path through the restart contract."""
    profile = profile or VshcProfile()
    state = RestartState()
    steps: List[Dict[str, Any]] = []
    for ev in events:
        steps.append(
            step_restart_contract(
                stale_sec=float(ev.get("stale_sec", 0.0)),
                process_alive=bool(ev.get("process_alive", True)),
                equity_feeds_agree=bool(ev.get("equity_feeds_agree", True)),
                clear=bool(ev.get("clear", False)),
                state=state,
                profile=profile,
            )
        )
    phases = [s["phase"] for s in steps]
    intents = [s["intent"] for s in steps]
    return {
        "ok": True,
        "n_steps": len(steps),
        "final_phase": state.phase,
        "cycles": state.cycle,
        "phases": phases,
        "intents": intents,
        "steps": steps,
        "phase_machine": list(PHASES),
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "day_rate_minted": False,
        "is_heartbeat_rename": False,
    }


def assert_vshc_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("VSHC ENABLE/AllowSend must be false")
    if pack.get("order_send"):
        raise AssertionError("VSHC must not OrderSend")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("VSHC must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("VSHC must not fake 24-cell")
    if pack.get("is_heartbeat_rename"):
        raise AssertionError("VSHC must not collapse into heartbeat rename")
    path = pack.get("path") or {}
    for step in path.get("steps") or []:
        if step.get("ENABLE") or step.get("AllowSend") or step.get("order_send"):
            raise AssertionError("VSHC step flipped live flags")
        if step.get("day_rate_minted"):
            raise AssertionError("VSHC step minted day-rate")


def build_vshc_scaffold_pack(
    events: Optional[Sequence[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """Synthetic: stale detect → full restart cycle → resume paper → nominal."""
    if events is None:
        events = (
            {"stale_sec": 10.0, "process_alive": True},  # nominal
            {"stale_sec": 400.0, "process_alive": True},  # DETECT
            {"stale_sec": 400.0},  # DRAIN
            {"stale_sec": 0.0, "process_alive": False},  # RESTART
            {
                "stale_sec": 0.0,
                "process_alive": True,
                "equity_feeds_agree": False,
            },  # enter RECONCILE
            {
                "stale_sec": 0.0,
                "process_alive": True,
                "equity_feeds_agree": False,
            },  # HOLD_RECONCILE_DRIFT
            {
                "stale_sec": 0.0,
                "process_alive": True,
                "equity_feeds_agree": True,
            },  # RESUME_PAPER
            {"stale_sec": 0.0, "process_alive": True},  # back to NOMINAL
        )
    path = run_restart_path(events)
    pack = {
        "kind": "vps_self_heal_restart_contract",
        "family": FAMILY,
        "code": CODE,
        "status": "VSHC_DRYRUN_SMOKE_OK" if path.get("ok") else "VSHC_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_heartbeat": (
            "hub heartbeat = stale→heal_intent flag; "
            "VSHC = DETECT→DRAIN→RESTART→RECONCILE→RESUME_PAPER contract"
        ),
        "vs_ksld": "KSLD=severity halt ladder; VSHC=uptime restart machine",
        "vs_mser": "MSER=cross-feed freeze; VSHC=restart-path reconcile gate",
        "is_heartbeat_rename": False,
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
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
        "blocker_for_live_vps": "BLOCKED_SELF_HOSTED",
        "note": (
            "Dry-run only. Restart contract is uptime/ops — does not mint day-rate; "
            "claimable stays PTISRC ≈0.2782%/day."
        ),
    }
    assert_vshc_redlines(pack)
    return pack
