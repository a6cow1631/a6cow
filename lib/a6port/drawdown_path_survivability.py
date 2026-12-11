"""Drawdown-path survivability (DPS) — duration×depth path metrics.

Extends peak-only MDD with time-under-water / recovery half-life diagnostics.
≠ new σ; ≠ reopening PAUSE microstruct; ≠ day-rate mint.
Cloud: trades-path smoke. Sealed multi-scenario 24-book → BLOCKED_SELF_HOSTED.
ENABLE=false.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.equity_gap_accounting import PTISRC_CLAIMABLE_DAILY_RATE
from a6port.survivability_trades_replay import (
    TradesReplayConfig,
    daily_net_r,
    default_ptisrc_trades_paths,
    load_trades_json,
    replay_equity_path,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
FAMILY = "drawdown-path-survivability-htf"
CODE = "DPS"


@dataclass(frozen=True)
class DpsThresholds:
    deep_mdd: float = 0.20
    severe_mdd: float = 0.30
    hard_mdd: float = 0.40


def path_metrics_from_equity(
    equity_path: Sequence[float],
    thresholds: Optional[DpsThresholds] = None,
) -> Dict[str, Any]:
    thr = thresholds or DpsThresholds()
    if not equity_path:
        return {"ok": False, "reason": "empty_path"}
    peak = float(equity_path[0])
    max_mdd = 0.0
    tuw = 0  # time under water (days with equity < peak)
    deep_days = 0
    severe_days = 0
    hard_days = 0
    longest_tuw = 0
    cur_tuw = 0
    recovery_runs: List[int] = []
    in_dd = False
    dd_start_i = 0
    for i, eq in enumerate(equity_path):
        e = float(eq)
        peak = max(peak, e)
        mdd = max(0.0, 1.0 - e / peak) if peak > 0 else 0.0
        max_mdd = max(max_mdd, mdd)
        if e + 1e-12 < peak:
            tuw += 1
            cur_tuw += 1
            longest_tuw = max(longest_tuw, cur_tuw)
            if not in_dd:
                in_dd = True
                dd_start_i = i
            if mdd >= thr.deep_mdd:
                deep_days += 1
            if mdd >= thr.severe_mdd:
                severe_days += 1
            if mdd >= thr.hard_mdd:
                hard_days += 1
        else:
            if in_dd:
                recovery_runs.append(i - dd_start_i)
                in_dd = False
            cur_tuw = 0
    if in_dd:
        recovery_runs.append(len(equity_path) - dd_start_i)
    median_rec = (
        sorted(recovery_runs)[len(recovery_runs) // 2] if recovery_runs else 0
    )
    return {
        "ok": True,
        "n_steps": len(equity_path),
        "max_mdd": round(max_mdd, 6),
        "time_under_water_days": tuw,
        "longest_tuw_days": longest_tuw,
        "deep_mdd_days": deep_days,
        "severe_mdd_days": severe_days,
        "hard_mdd_days": hard_days,
        "n_drawdown_episodes": len(recovery_runs),
        "median_recovery_days": median_rec,
        "final_equity": round(float(equity_path[-1]), 4),
        "alive": float(equity_path[-1]) > 0.0,
        "thresholds": {
            "deep_mdd": thr.deep_mdd,
            "severe_mdd": thr.severe_mdd,
            "hard_mdd": thr.hard_mdd,
        },
    }


def build_dps_from_replay(replay: Dict[str, Any]) -> Dict[str, Any]:
    """Extract equity series from survivability replay path_tail is insufficient —
    rebuild from sleeve path if present; else empty.
    """
    # Prefer full path if caller attached it.
    full = replay.get("path_full")
    if isinstance(full, list) and full:
        eqs = [float(r["equity"]) for r in full if "equity" in r]
    else:
        # Reconstruct approximate from seed + events is unavailable; use tail only
        # as weak smoke — pack runner will attach path_full.
        eqs = [float(r["equity"]) for r in replay.get("path_tail", []) if "equity" in r]
    metrics = path_metrics_from_equity(eqs)
    return {
        "kind": "drawdown_path_survivability",
        "family": FAMILY,
        "code": CODE,
        "status": "DPS_TRADES_SMOKE_OK" if metrics.get("alive") else "DPS_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_peak_only_mdd": "adds duration×depth / recovery half-life diagnostics",
        "vs_pause": "≠ microstruct PAUSE reopen; path metric only",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "metrics": metrics,
        "blocker_for_24_scenario_book": "BLOCKED_SELF_HOSTED",
        "note": (
            "Paper path metrics from committed trades; sealed 24-scenario book "
            "awaits local bars / multi-sleeve passers."
        ),
    }


def replay_with_full_path(
    daily: Sequence[Tuple[str, float]],
    cfg: Optional[TradesReplayConfig] = None,
) -> Dict[str, Any]:
    """Like replay_equity_path but retains full path for DPS metrics."""
    # Inline thin wrapper: call replay then re-walk for full path attachment.
    from a6port.braintick_b4_orthogonal_hooks import (
        mdd_from_equity,
        reweight_sleeves,
    )

    cfg = cfg or TradesReplayConfig()
    equity = float(cfg.seed_equity)
    peak = equity
    mdd_hist: List[float] = []
    path: List[Dict[str, Any]] = []
    for day, r_net in daily:
        mdd = mdd_from_equity(equity, peak)
        mdd_hist.append(mdd)
        rw = reweight_sleeves(
            (
                {
                    "sleeve_id": "ptisrc_session_order",
                    "nominal_weight": 1.0,
                    "kind": "claimable",
                },
            ),
            equity,
            peak,
            profile=cfg.profile,
            mdd_history=tuple(mdd_hist),
        )
        scale = float(rw["scale"])
        event = str(rw["event"])
        if event == "SURV_HARD_STOP":
            applied_r = 0.0
        else:
            applied_r = float(r_net) * scale
            equity = max(1e-9, equity * (1.0 + cfg.risk_frac * applied_r))
            peak = max(peak, equity)
        path.append(
            {
                "day": day,
                "equity": round(equity, 4),
                "peak": round(peak, 4),
                "mdd": round(mdd_from_equity(equity, peak), 6),
                "event": event,
                "scale": scale,
            }
        )
    base = replay_equity_path(daily, cfg)
    base["path_full"] = path
    return base


def run_dps_smoke(repo_root) -> Dict[str, Any]:
    paths = default_ptisrc_trades_paths(repo_root)
    if not paths:
        return {
            "kind": "drawdown_path_survivability",
            "family": FAMILY,
            "status": "NO_TRADES_JSON",
            "ENABLE": False,
            "claimable_holds_ptisrc": CLAIMABLE,
        }
    rows: List[Dict[str, Any]] = []
    for p in paths:
        daily = daily_net_r(load_trades_json(p))
        replay = replay_with_full_path(daily)
        dps = build_dps_from_replay(replay)
        dps["source"] = str(p.relative_to(repo_root))
        dps["replay_status"] = replay.get("status")
        dps["final_equity"] = replay.get("final_equity")
        rows.append(dps)
    alive = all(bool(r.get("metrics", {}).get("alive")) for r in rows)
    return {
        "kind": "drawdown_path_survivability_pack",
        "family": FAMILY,
        "code": CODE,
        "status": "DPS_TRADES_SMOKE_OK" if alive else "DPS_TRADES_SMOKE_PARTIAL",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "n_sleeves": len(rows),
        "sleeves": rows,
        "blocker_for_24_scenario_book": "BLOCKED_SELF_HOSTED",
    }
