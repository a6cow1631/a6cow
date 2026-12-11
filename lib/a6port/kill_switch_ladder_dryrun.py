"""Kill-switch ladder dry-run (KSLD) — L4 cloud scaffold.

Ops halt ladder: WARN → FREEZE_NEW → FLATTEN_PAPER → HARD_HALT.
Intents only; never ENABLE / AllowSend / OrderSend. Does NOT mint day-rate.

Orthogonal to:
  - hub_ops dd_ladder / ERS MDD rungs: degrade risk_budget$ scale (not ops halt)
  - CEBT: S0↔S1 equity-band hysteresis (stage protocol)
  - EDSG: edge-staleness suppress emit (not kill ladder)

Cloud: synthetic severity path smoke. ENABLE=false.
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
FAMILY = "kill-switch-ladder-dryrun-htf"
CODE = "KSLD"

# Treating ERS DD ladder as kill-switch is SKIP'd isomorphic cousin.
SKIP_DD_LADDER_COUSIN = "ers-dd-ladder-as-kill-switch-htf"

LADDER: Sequence[Dict[str, Any]] = (
    {"rung": "nominal", "severity_lo": 0.0, "severity_hi": 0.25, "intent": "HOLD"},
    {"rung": "warn", "severity_lo": 0.25, "severity_hi": 0.50, "intent": "WARN"},
    {
        "rung": "freeze_new",
        "severity_lo": 0.50,
        "severity_hi": 0.75,
        "intent": "FREEZE_NEW",
    },
    {
        "rung": "flatten_paper",
        "severity_lo": 0.75,
        "severity_hi": 0.90,
        "intent": "FLATTEN_PAPER",
    },
    {"rung": "hard_halt", "severity_lo": 0.90, "severity_hi": 1.01, "intent": "HARD_HALT"},
)


@dataclass(frozen=True)
class KsldProfile:
    sticky_escalate: bool = True  # never auto-downgrade without clear
    forbid_enable: bool = True
    forbid_order_send: bool = True
    forbid_day_rate_mint: bool = True


@dataclass
class KillState:
    rung: str = "nominal"
    last_intent: str = "HOLD"
    clears: int = 0


def _rung_for_severity(severity: float) -> Dict[str, Any]:
    s = max(0.0, min(1.0, float(severity)))
    chosen = LADDER[0]
    for rung in LADDER:
        if s + 1e-12 >= float(rung["severity_lo"]):
            chosen = rung
        else:
            break
    return dict(chosen)


def _rank(rung_name: str) -> int:
    for i, r in enumerate(LADDER):
        if r["rung"] == rung_name:
            return i
    return 0


def step_kill_ladder(
    severity: float,
    state: KillState,
    *,
    clear: bool = False,
    profile: Optional[KsldProfile] = None,
) -> Dict[str, Any]:
    """One dry-run step. Escalates by severity; downgrade only on clear."""
    profile = profile or KsldProfile()
    target = _rung_for_severity(severity)
    prev = state.rung
    if clear:
        state.rung = "nominal"
        state.last_intent = "CLEAR_TO_NOMINAL"
        state.clears += 1
    elif profile.sticky_escalate and _rank(target["rung"]) < _rank(prev):
        # Sticky: stay elevated until clear
        state.last_intent = f"HOLD_{prev.upper()}"
    else:
        state.rung = target["rung"]
        state.last_intent = target["intent"]

    return {
        "severity": round(float(severity), 6),
        "rung": state.rung,
        "intent": state.last_intent,
        "prev_rung": prev,
        "target_rung_from_severity": target["rung"],
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "affects": "ops_halt_intents",
        "affects_day_rate": False,
        "affects_ers_scale": False,
        "day_rate_minted": False,
    }


def run_kill_path(
    severities: Sequence[float],
    *,
    clear_at: Optional[Sequence[int]] = None,
    profile: Optional[KsldProfile] = None,
) -> Dict[str, Any]:
    profile = profile or KsldProfile()
    clear_set = set(clear_at or ())
    state = KillState()
    steps: List[Dict[str, Any]] = []
    for i, sev in enumerate(severities):
        steps.append(step_kill_ladder(sev, state, clear=(i in clear_set), profile=profile))
    intents = [s["intent"] for s in steps]
    return {
        "ok": True,
        "n_steps": len(steps),
        "final_rung": state.rung,
        "final_intent": state.last_intent,
        "clears": state.clears,
        "intents": intents,
        "steps": steps,
        "ladder": [dict(r) for r in LADDER],
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "day_rate_minted": False,
    }


def assert_ksld_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("KSLD ENABLE/AllowSend must be false")
    if pack.get("order_send"):
        raise AssertionError("KSLD must not OrderSend")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("KSLD must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("KSLD must not fake 24-cell")
    if pack.get("is_ers_dd_ladder") or pack.get("affects_ers_scale"):
        raise AssertionError("KSLD must not collapse into ERS DD ladder")


def build_ksld_scaffold_pack(
    severities: Optional[Sequence[float]] = None,
) -> Dict[str, Any]:
    """Synthetic severity climb + sticky hold + clear."""
    if severities is None:
        severities = (0.10, 0.30, 0.55, 0.80, 0.95, 0.40, 0.20)
    path = run_kill_path(severities, clear_at=(6,))
    pack = {
        "kind": "kill_switch_ladder_dryrun",
        "family": FAMILY,
        "code": CODE,
        "status": "KSLD_DRYRUN_SMOKE_OK" if path.get("ok") else "KSLD_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_ers_dd_ladder": (
            "ERS/hub DD ladder degrades risk_budget$ scale; KSLD=ops halt intents"
        ),
        "vs_cebt": "CEBT=S0↔S1 equity band; KSLD=severity halt ladder",
        "is_ers_dd_ladder": False,
        "affects_ers_scale": False,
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
        "blocker_for_live_ops": "BLOCKED_SELF_HOSTED",
        "note": (
            "Dry-run only. Kill intents do not mint day-rate; claimable stays "
            "PTISRC ≈0.2782%/day."
        ),
    }
    assert_ksld_redlines(pack)
    return pack
