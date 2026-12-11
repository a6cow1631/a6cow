"""Trading-brain hub ops — cloud-safe shells (no bars; no fake 24-cell).

Closes remaining brain-engineering gaps that do NOT need sealed M5 bars:
  - DD ladder annotation (from ERS knobs; ≠ day-rate inflate)
  - Cross-market schedule shell (SESSION_PAUSED slots frozen)
  - Self-heal heartbeat dry-run (restart intent; ≠ ENABLE)
  - Multi-source sync contract (freeze / ERS / equity clocks)

ENABLE=false. AllowSend=false. Expectation ≠ guarantee.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_risk_scale import (
    PROD_PROFILE,
    RESEARCH_40_PROFILE,
    RiskScaleProfile,
    RiskScaleSnapshot,
)
from a6port.product_core_freeze import REQUIRED_SYMBOLS, freeze_summary, load_freeze, validate_freeze

HK = timezone(timedelta(hours=8))

# Cross-market schedule shell — reserved slots; all paused under EDGE_LIFT_PAUSE.
CROSS_MARKET_SLOTS: Sequence[Dict[str, Any]] = (
    {"slot_id": "asia", "symbols": ["XAUUSD", "XAGUSD"], "status": "SESSION_PAUSED"},
    {"slot_id": "london", "symbols": ["EURUSD", "XAUUSD"], "status": "SESSION_PAUSED"},
    {"slot_id": "ny", "symbols": ["EURUSD", "XAUUSD", "XAGUSD"], "status": "SESSION_PAUSED"},
)

HEARTBEAT_MAX_STALE_SEC = 300  # design: 5 min without tick → heal intent


@dataclass(frozen=True)
class DdLadderRung:
    name: str
    mdd_lo: float
    mdd_hi: float
    action: str  # nominal | degrade | hard_stop


def dd_ladder_for_profile(profile: RiskScaleProfile) -> List[Dict[str, Any]]:
    """Physical MDD rungs from ERS profile — risk budget only, never day-rate."""
    rungs = [
        DdLadderRung("nominal", 0.0, float(profile.mdd_degrade_start), "nominal"),
        DdLadderRung(
            "degrade",
            float(profile.mdd_degrade_start),
            float(profile.mdd_hard),
            "degrade_to_min_scale",
        ),
        DdLadderRung("hard_stop", float(profile.mdd_hard), 1.0, "block_new_entries"),
    ]
    return [
        {
            "name": r.name,
            "mdd_lo": r.mdd_lo,
            "mdd_hi": r.mdd_hi,
            "action": r.action,
            "affects": "risk_budget_money",
            "affects_day_rate": False,
        }
        for r in rungs
    ]


def classify_dd_rung(mdd_pct: float, profile: RiskScaleProfile) -> Dict[str, Any]:
    mdd = max(0.0, float(mdd_pct))
    ladder = dd_ladder_for_profile(profile)
    chosen = ladder[0]
    for rung in ladder:
        if mdd + 1e-12 >= float(rung["mdd_lo"]):
            chosen = rung
        else:
            break
    return {
        "mdd_pct": round(mdd, 6),
        "rung": chosen["name"],
        "action": chosen["action"],
        "ladder": ladder,
        "profile": profile.name,
        "affects_day_rate": False,
    }


def cross_market_schedule_shell(
    symbols: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """SESSION_PAUSED schedule shell — no live session routing until unpause."""
    syms = list(symbols or REQUIRED_SYMBOLS)
    slots = []
    for s in CROSS_MARKET_SLOTS:
        slots.append(
            {
                **s,
                "active_symbols": [x for x in s["symbols"] if x in syms],
                "routing_enabled": False,
            }
        )
    return {
        "kind": "cross_market_schedule_shell",
        "session_mode": "SESSION_PAUSED",
        "routing_enabled": False,
        "slots": slots,
        "note": "Shell only; EDGE_LIFT_PAUSE keeps session routing off",
        "affects_day_rate": False,
    }


@dataclass
class HeartbeatState:
    last_tick_ts_utc: Optional[str] = None
    last_tick_source: str = "none"
    consecutive_misses: int = 0
    heal_intents: int = 0
    ENABLE: bool = False
    AllowSend: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def record_heartbeat(
    state: Optional[HeartbeatState] = None,
    *,
    source: str = "brain_tick",
    now: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Dry-run self-heal heartbeat. Heal intent ≠ OrderSend / ENABLE."""
    state = state or HeartbeatState()
    if state.ENABLE or state.AllowSend:
        raise ValueError("heartbeat refuses enable/allow_send=true")
    now = now or datetime.now(timezone.utc)
    stale = False
    if state.last_tick_ts_utc:
        try:
            prev = datetime.fromisoformat(state.last_tick_ts_utc.replace("Z", "+00:00"))
            age = (now - prev).total_seconds()
            stale = age > HEARTBEAT_MAX_STALE_SEC
        except ValueError:
            stale = True
            age = None
    else:
        age = None
        stale = state.last_tick_source == "none"

    heal = False
    if stale and state.last_tick_source != "none":
        state.consecutive_misses += 1
        state.heal_intents += 1
        heal = True
    else:
        state.consecutive_misses = 0

    state.last_tick_ts_utc = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state.last_tick_source = source
    return {
        "kind": "self_heal_heartbeat",
        "ok": True,
        "stale_before_tick": stale,
        "heal_intent": heal,
        "age_sec_before": age,
        "max_stale_sec": HEARTBEAT_MAX_STALE_SEC,
        "state": state.to_dict(),
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "note": "Heal intent = restart/reconcile dry-run; never live open",
        "affects_day_rate": False,
    }


def multi_source_sync(
    *,
    equity: float,
    peak_equity: float,
    risk: Optional[Dict[str, Any]] = None,
    freeze_doc: Optional[Dict[str, Any]] = None,
    paper_day: Optional[int] = None,
) -> Dict[str, Any]:
    """Check freeze / ERS / equity sources agree enough for one BrainTick."""
    doc = freeze_doc if freeze_doc is not None else load_freeze()
    core_ok, core_errors = validate_freeze(doc)
    summary = freeze_summary(doc)
    risk = dict(risk or {})
    issues: List[str] = []
    if not core_ok:
        issues.append("freeze_invalid")
    if equity <= 0 or peak_equity <= 0:
        issues.append("equity_nonpositive")
    if peak_equity + 1e-12 < equity:
        issues.append("peak_below_equity")
    if risk:
        if abs(float(risk.get("equity", equity)) - float(equity)) > 1e-6:
            issues.append("ers_equity_desync")
        if abs(float(risk.get("peak_equity", peak_equity)) - float(peak_equity)) > 1e-6:
            issues.append("ers_peak_desync")
    synced = len(issues) == 0
    return {
        "kind": "multi_source_sync",
        "synced": synced,
        "issues": issues,
        "sources": {
            "product_core_freeze": {
                "ok": core_ok,
                "errors": core_errors,
                "symbols": summary.get("symbols"),
                "status": summary.get("status"),
            },
            "equity_feed": {
                "equity": round(float(equity), 4),
                "peak_equity": round(float(peak_equity), 4),
                "paper_day": paper_day,
            },
            "equity_risk_scale": {
                "present": bool(risk),
                "profile": risk.get("profile"),
                "hard_stop": risk.get("hard_stop"),
                "event": risk.get("event"),
            },
        },
        "ENABLE": False,
        "note": "Sync contract only; desync → serving=neither recommended by hub",
        "affects_day_rate": False,
    }


def annotate_hub_ops(
    tick_dict: Dict[str, Any],
    *,
    profile: RiskScaleProfile,
    paper_day: Optional[int] = None,
    heartbeat_state: Optional[HeartbeatState] = None,
) -> Dict[str, Any]:
    """Attach hub-ops shells to a BrainTick dict. Never mutates day-rate."""
    out = dict(tick_dict)
    kpi = dict(out.get("kpi") or {})
    sealed = float(kpi.get("sealed_daily_rate") or 0.0)
    risk = dict(out.get("risk") or {})
    mdd = float(out.get("mdd_pct") or risk.get("mdd_pct") or 0.0)
    dd = classify_dd_rung(mdd, profile)
    schedule = cross_market_schedule_shell(out.get("core_symbols"))
    sync = multi_source_sync(
        equity=float(out.get("equity") or 0.0),
        peak_equity=float(out.get("peak_equity") or 0.0),
        risk=risk,
        paper_day=paper_day,
    )
    hb = record_heartbeat(heartbeat_state, source="annotate_hub_ops")

    hub = {
        "dd_ladder": dd,
        "cross_market_schedule": schedule,
        "self_heal_heartbeat": hb,
        "multi_source_sync": sync,
        "regime_budget": {
            "mode": out.get("regime_mode") or "CORE_ONLY",
            "shell_only": True,
            "budget_symbols": list(out.get("core_symbols") or list(REQUIRED_SYMBOLS)),
            "affects_day_rate": False,
            "note": "Regime shell CORE_ONLY; no fourth market; no vol-budget inflate",
        },
    }
    out["hub_ops"] = hub
    kpi["hub_dd_rung"] = dd["rung"]
    kpi["hub_sync_ok"] = sync["synced"]
    kpi["hub_session_paused"] = True
    kpi["hub_heartbeat_heal_intent"] = hb["heal_intent"]
    # Preserve sealed rate
    if sealed:
        kpi["sealed_daily_rate"] = sealed
    out["kpi"] = kpi
    out["ENABLE"] = False
    out["AllowSend"] = False
    out["success_claim"] = False
    out["success_claim_capital_scale"] = False
    return out


def build_hub_ops_pack() -> Dict[str, Any]:
    """Cloud evidence pack for hub ops shells."""
    prod_ladder = dd_ladder_for_profile(PROD_PROFILE)
    research_ladder = dd_ladder_for_profile(RESEARCH_40_PROFILE)
    sched = cross_market_schedule_shell()
    # Fresh heartbeat then stale-heal path
    st = HeartbeatState()
    hb1 = record_heartbeat(st, source="pack_init")
    # Force stale by rewriting timestamp 10 min ago
    past = (datetime.now(timezone.utc) - timedelta(seconds=HEARTBEAT_MAX_STALE_SEC + 60))
    st.last_tick_ts_utc = past.strftime("%Y-%m-%dT%H:%M:%SZ")
    hb2 = record_heartbeat(st, source="pack_heal")
    sync_ok = multi_source_sync(equity=10_000.0, peak_equity=10_000.0)
    sync_bad = multi_source_sync(equity=10_000.0, peak_equity=9_000.0)

    return {
        "kind": "brain_hub_ops_pack",
        "status": "BRAIN_HUB_OPS_SHELLS_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "prod_dd_ladder": prod_ladder,
        "research_dd_ladder": research_ladder,
        "cross_market_schedule": sched,
        "heartbeat_fresh": hb1,
        "heartbeat_heal": hb2,
        "sync_ok": sync_ok,
        "sync_peak_desync": sync_bad,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "order_send": False,
            "affects_day_rate": False,
            "no_fake_24_cell": True,
        },
        "expectation_not_guarantee": True,
    }


def assert_hub_ops_contract() -> None:
    pack = build_hub_ops_pack()
    assert pack["status"] == "BRAIN_HUB_OPS_SHELLS_COMPLETE"
    assert pack["ENABLE"] is False
    assert pack["heartbeat_heal"]["heal_intent"] is True
    assert pack["sync_ok"]["synced"] is True
    assert pack["sync_peak_desync"]["synced"] is False
    assert pack["cross_market_schedule"]["routing_enabled"] is False
    for rung in pack["prod_dd_ladder"]:
        assert rung["affects_day_rate"] is False
