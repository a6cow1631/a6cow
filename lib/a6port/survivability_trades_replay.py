"""Trades-only survivability reweight smoke (cloud-safe; no bars).

Replays already-committed cand_ptisrc-*_trades.json through B4-style
survivability scale / recovery events. NEVER mints or sums day-rates.
ENABLE=false. Not a sealed 24-cell screen.
"""
from __future__ import annotations

import json
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.braintick_b4_orthogonal_hooks import (
    SurvivabilityProfile,
    mdd_from_equity,
    recovery_streak_met,
    reweight_sleeves,
)
from a6port.equity_gap_accounting import PTISRC_CLAIMABLE_DAILY_RATE

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
DEFAULT_SEED = 10_000.0
RISK_FRAC = 0.01  # paper: 1% equity per 1R — diagnostic only


@dataclass
class TradesReplayConfig:
    seed_equity: float = DEFAULT_SEED
    risk_frac: float = RISK_FRAC
    profile: SurvivabilityProfile = field(default_factory=SurvivabilityProfile)
    enable: bool = False
    allow_send: bool = False

    def __post_init__(self) -> None:
        if self.enable or self.allow_send:
            raise ValueError("survivability trades replay refuses enable/allow_send")


def load_trades_json(path: Path) -> List[Dict[str, Any]]:
    obj = json.loads(path.read_text(encoding="utf-8"))
    trades = obj.get("trades") if isinstance(obj, dict) else obj
    if not isinstance(trades, list):
        raise ValueError(f"bad trades payload: {path}")
    return [t for t in trades if isinstance(t, dict)]


def daily_net_r(trades: Sequence[Dict[str, Any]]) -> List[Tuple[str, float]]:
    """Aggregate r_net_stress by exit_day (stable sort)."""
    buckets: Dict[str, float] = defaultdict(float)
    for t in trades:
        day = str(t.get("exit_day") or t.get("entry_day") or "")
        if not day:
            continue
        r = t.get("r_net_stress", t.get("r_gross", 0.0))
        try:
            buckets[day] += float(r)
        except (TypeError, ValueError):
            continue
    return sorted((d, buckets[d]) for d in buckets)


def replay_equity_path(
    daily: Sequence[Tuple[str, float]],
    cfg: Optional[TradesReplayConfig] = None,
) -> Dict[str, Any]:
    """Walk daily R through survivability scale; no day-rate claim."""
    cfg = cfg or TradesReplayConfig()
    equity = float(cfg.seed_equity)
    peak = equity
    mdd_hist: List[float] = []
    events: List[Dict[str, Any]] = []
    path: List[Dict[str, Any]] = []
    hard_stops = 0
    recoveries = 0
    scale_downs = 0

    for day, r_net in daily:
        mdd = mdd_from_equity(equity, peak)
        mdd_hist.append(mdd)
        rw = reweight_sleeves(
            (
                {"sleeve_id": "ptisrc_session_order", "nominal_weight": 1.0, "kind": "claimable"},
            ),
            equity,
            peak,
            profile=cfg.profile,
            mdd_history=tuple(mdd_hist),
        )
        scale = float(rw["scale"])
        event = str(rw["event"])
        block = bool(rw["block_new_entries"])
        if event == "SURV_HARD_STOP":
            hard_stops += 1
            # Hard stop: no new risk; mark day but do not apply trade R.
            applied_r = 0.0
        else:
            if event == "SURV_SCALE_DOWN":
                scale_downs += 1
            if event == "SURV_RECOVERY":
                recoveries += 1
            applied_r = float(r_net) * scale
            equity = max(1e-9, equity * (1.0 + cfg.risk_frac * applied_r))
            peak = max(peak, equity)
        row = {
            "day": day,
            "r_net": round(float(r_net), 6),
            "applied_r": round(applied_r, 6),
            "equity": round(equity, 4),
            "peak": round(peak, 4),
            "mdd": round(mdd_from_equity(equity, peak), 6),
            "scale": scale,
            "event": event,
            "block_new_entries": block,
        }
        path.append(row)
        if event != "SURV_NOMINAL":
            events.append({"day": day, "event": event, "mdd": row["mdd"], "scale": scale})

    final_mdd = mdd_from_equity(equity, peak)
    alive = equity > 0.0
    return {
        "kind": "survivability_trades_replay",
        "status": "TRADES_REPLAY_SMOKE_OK" if alive else "TRADES_REPLAY_WIPED",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "day_rate_summed": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "seed_equity": cfg.seed_equity,
        "risk_frac_paper": cfg.risk_frac,
        "n_days": len(path),
        "final_equity": round(equity, 4),
        "peak_equity": round(peak, 4),
        "final_mdd": round(final_mdd, 6),
        "alive": alive,
        "hard_stop_days": hard_stops,
        "scale_down_days": scale_downs,
        "recovery_events": recoveries,
        "recovery_streak_capable": recovery_streak_met(tuple(mdd_hist)),
        "n_non_nominal_events": len(events),
        "events_head": events[:12],
        "path_tail": path[-5:],
        "note": (
            "Paper smoke on committed trades only; ≠ sealed 24-cell; "
            "≠ ENABLE; equity path uses risk_frac diagnostic, not broker leverage."
        ),
    }


def default_ptisrc_trades_paths(repo_root: Path) -> List[Path]:
    base = (
        repo_root
        / "research"
        / "evidence"
        / "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10"
    )
    names = (
        "cand_ptisrc-XAUUSD-PTISRCHTF-H1-PtisrcFade-L24-F6-W24-I24-M12-TS48_trades.json",
        "cand_ptisrc-XAUUSD-PTISRCHTF-H1-PtisrcBoth-L24-F6-W24-I24-M12-TS48_trades.json",
    )
    return [base / n for n in names if (base / n).is_file()]


def run_default_smoke(repo_root: Path) -> Dict[str, Any]:
    paths = default_ptisrc_trades_paths(repo_root)
    if not paths:
        return {
            "kind": "survivability_trades_replay",
            "status": "NO_TRADES_JSON",
            "ENABLE": False,
            "screen_ran": False,
            "claimable_holds_ptisrc": CLAIMABLE,
        }
    sleeves: List[Dict[str, Any]] = []
    for p in paths:
        daily = daily_net_r(load_trades_json(p))
        result = replay_equity_path(daily)
        result["source"] = str(p.relative_to(repo_root))
        sleeves.append(result)
    all_alive = all(bool(s.get("alive")) for s in sleeves)
    return {
        "kind": "survivability_trades_replay_pack",
        "status": "TRADES_REPLAY_SMOKE_OK" if all_alive else "TRADES_REPLAY_PARTIAL",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "n_sleeves": len(sleeves),
        "sleeves": sleeves,
        "orthogonal_to": "equity_risk_scale (risk_fraction vs sleeve weights)",
    }


def assert_no_day_rate_mint(pack: Dict[str, Any]) -> None:
    if pack.get("day_rate_minted") or pack.get("day_rate_summed"):
        raise AssertionError("survivability replay must not mint/sum day-rates")
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("ENABLE/AllowSend must stay false")
