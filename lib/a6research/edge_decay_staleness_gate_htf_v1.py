"""
RESEARCH_ONLY — edge-decay-staleness-gate-htf sealed 24-cell screen.

Actionable WARN/SUPPRESS on rolling edge half-life. ≠ calendar PAUSE;
≠ EHL diagnostic-only; ≠ ECWA fills. ENABLE=false.
Never mints day-rate; suppress never upgrades claimable.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.edge_decay_staleness_gate import (  # noqa: E402
    EdsgProfile,
    assert_edsg_redlines,
    decide_staleness_gate,
    estimate_edge_half_life_days,
)
from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6research.edge_decay_staleness_gate_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_edge_decay_staleness_gate_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.pass_below_sleeve_reweight_survivability_htf_v1 import (  # noqa: E402
    RISK_FRAC,
    _sleeve_pack,
    _union_daily,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

ENABLE = False
ALLOW_SEND = False
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
NEXT_FAMILY = "portfolio-risk-budget-allocator-htf"
NEXT_FAMILY_NOTE = (
    "Next after EDSG (actionable staleness gate): "
    "portfolio-risk-budget-allocator-htf — concentration hard cap + diversity "
    "soft floor (!= ERS/RVB/OSSO; != EDSG suppress; != ECWA fills)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_edge_decay_staleness_gate_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"


def _portfolio_daily(subset: str) -> List[float]:
    sleeves = _sleeve_pack(subset)
    pack = [(s["sleeve_id"], s["daily"], float(s["nominal_weight"])) for s in sleeves]
    cal = _union_daily(pack)
    out: List[float] = []
    for _day, row in cal:
        r = 0.0
        for s in sleeves:
            r += float(s["nominal_weight"]) * float(row.get(s["sleeve_id"], 0.0))
        out.append(r)
    return out


def _hl_exp(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win + 5:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = np.asarray(series[-win:], dtype=np.float64)
    mu = float(np.mean(x))
    xd = x - mu
    num = float(np.dot(xd[1:], xd[:-1]))
    den = float(np.dot(xd[:-1], xd[:-1]))
    rho = num / den if den > 1e-18 else 0.0
    rho = max(min(rho, 0.999), -0.999)
    if rho <= 0:
        hl = 0.0
    else:
        hl = float(math.log(0.5) / math.log(rho))
    return {
        "ok": True,
        "half_life_days": round(hl, 4),
        "rho_lag1": round(rho, 6),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _hl_linear(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = np.asarray(series[-win:], dtype=np.float64)
    t = np.arange(len(x), dtype=np.float64)
    c = np.cumsum(x)
    b = float(np.polyfit(t, c, 1)[0])
    mu = float(np.mean(x))
    if abs(mu) <= 1e-12 or b * mu <= 0:
        hl = 0.0
    else:
        target = 0.5 * abs(mu) * win
        hl = float(target / abs(b)) if abs(b) > 1e-18 else float("inf")
    return {
        "ok": True,
        "half_life_days": round(hl, 4) if math.isfinite(hl) else None,
        "slope": round(b, 6),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _hl_sign(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = np.asarray(series[-win:], dtype=np.float64)
    signs = np.sign(x)
    runs: List[int] = []
    cur = 1
    for i in range(1, len(signs)):
        if signs[i] == signs[i - 1] and signs[i] != 0:
            cur += 1
        else:
            runs.append(cur)
            cur = 1
    runs.append(cur)
    hl = float(np.mean(runs)) if runs else 0.0
    mu = float(np.mean(x))
    return {
        "ok": True,
        "half_life_days": round(hl, 4),
        "mean_run": round(hl, 4),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _hl_peak(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < max(win, 8):
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = [float(v) for v in series[-win:]]
    est = estimate_edge_half_life_days(x)
    mu = float(np.mean(np.asarray(x, dtype=np.float64)))
    return {
        "ok": bool(est.get("ok")),
        "reason": est.get("reason"),
        "half_life_days": est.get("half_life_days"),
        "half_life_infinite": est.get("half_life_infinite"),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _measure(model: str, series: Sequence[float], win: int) -> Dict[str, Any]:
    if model == "ExpDecay":
        return _hl_exp(series, win)
    if model == "LinearSlope":
        return _hl_linear(series, win)
    if model == "SignPersist":
        return _hl_sign(series, win)
    return _hl_peak(series, win)


def _screen_gate(
    meas: Dict[str, Any],
    decision: Dict[str, Any],
) -> Dict[str, Any]:
    reasons: List[str] = []
    if not meas.get("ok"):
        reasons.append(str(meas.get("reason") or "measure_fail"))
    else:
        hl = meas.get("half_life_days")
        # Infinite half-life is allowed → decide_staleness_gate handles None/inf
        if hl is not None and math.isfinite(float(hl)) and float(hl) < 0:
            reasons.append("half_life_negative")
    action = str(decision.get("action") or "")
    if action not in ("PASS_THROUGH", "WARN", "SUPPRESS_EMIT"):
        reasons.append("bad_gate_action")
    if decision.get("calendar_seasonality_entry"):
        reasons.append("calendar_entry_reopen")
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    win = int(p["window"])
    model = str(p["hl_model"])
    subset = str(p["sleeve_subset"])
    profile = EdsgProfile(
        half_life_warn_days=float(p["half_life_warn_days"]),
        half_life_suppress_days=float(p["half_life_suppress_days"]),
        min_obs=int(p["min_obs"]),
        forbid_calendar_seasonality_entry=True,
        forbid_day_rate_mint=True,
    )
    series = _portfolio_daily(subset)
    meas = _measure(model, series, win)
    hl: Optional[float] = None
    if meas.get("ok"):
        raw = meas.get("half_life_days")
        if raw is None:
            hl = None
        else:
            try:
                hl = float(raw)
                if not math.isfinite(hl):
                    hl = None
            except (TypeError, ValueError):
                hl = None
    decision = decide_staleness_gate(hl, profile)
    gate = _screen_gate(meas, decision)

    # Effective day-rate diagnostic: suppress → 0 emission; else underlying proxy
    underlying = float(meas.get("day_rate_proxy_diag") or 0.0)
    if decision.get("emit_claimable"):
        eff_rate = underlying
    else:
        eff_rate = 0.0

    # Claimable upgrade only if emit path beats claimable (honest) — suppress never lifts
    lifts = bool(
        gate["pass"]
        and bool(decision.get("emit_claimable"))
        and eff_rate > CLAIMABLE + 1e-12
    )

    evidence = {
        "kind": "edge_decay_staleness_gate_htf_CELL",
        "cell_id": book["cell_id"],
        "family": FAMILY,
        "code": CODE,
        "params": p,
        "measure": meas,
        "decision": {
            "action": decision.get("action"),
            "emit_claimable": decision.get("emit_claimable"),
            "reason": decision.get("reason"),
            "half_life_days": decision.get("half_life_days", hl),
        },
        "gate": gate,
        "verdict": "PASS" if gate["pass"] else "FAIL",
        "day_rate_proxy_diag": round(underlying, 10),
        "effective_emit_day_rate": round(eff_rate, 10),
        "claimable_upgrade_candidate": lifts,
        "claimable_holds_ptisrc": CLAIMABLE,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "calendar_seasonality_entry": False,
        "reopens_thick_edge_calendar_pause": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "ts_hk": now_hk(),
    }
    assert_edsg_redlines(evidence)
    return evidence


def run_screen() -> Dict[str, Any]:
    assert_edge_decay_staleness_gate_geometry()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    books = declare_24_cell_books()
    cells: List[Dict[str, Any]] = []
    n_pass = 0
    n_fail = 0
    emit_rates: List[float] = []
    any_lift = False
    for book in books:
        ev = run_book(book)
        cells.append(
            {
                "cell_id": ev["cell_id"],
                "verdict": ev["verdict"],
                "fail_reasons": ev["gate"]["fail_reasons"],
                "action": ev["decision"]["action"],
                "emit_claimable": ev["decision"]["emit_claimable"],
                "half_life_days": ev["decision"].get("half_life_days"),
                "day_rate_proxy_diag": ev["day_rate_proxy_diag"],
                "effective_emit_day_rate": ev["effective_emit_day_rate"],
                "claimable_upgrade_candidate": ev["claimable_upgrade_candidate"],
                "hl_model": ev["params"]["hl_model"],
                "profile_name": ev["params"]["profile_name"],
                "sleeve_subset": ev["params"]["sleeve_subset"],
            }
        )
        write_json(LINES_DIR / f"{ev['cell_id']}_evidence.json", ev)
        if ev["verdict"] == "PASS":
            n_pass += 1
        else:
            n_fail += 1
        if ev["decision"].get("emit_claimable"):
            emit_rates.append(float(ev["effective_emit_day_rate"]))
        if ev["claimable_upgrade_candidate"]:
            any_lift = True

    best_emit = max(emit_rates) if emit_rates else 0.0
    claimable_out = float(best_emit) if any_lift else CLAIMABLE
    gap_x = round(TARGET / claimable_out, 2) if claimable_out > 0 else None

    if any_lift:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；emit 日率抬邊→claimable "
            f"≈{claimable_out*100:.4f}%/日。ENABLE=false。"
        )
        status = "EDSG_SEALED_LIFT"
    else:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；emit 日率≈{best_emit*100:.4f}%/日 "
            f"≪ claimable ≈{CLAIMABLE*100:.4f}%/日；唔升級。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
        status = "EDSG_SEALED_NO_LIFT"

    summary = {
        "kind": "edge_decay_staleness_gate_htf_SUMMARY",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "n_declared": 24,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "best_emit_day_rate": best_emit,
        "claimable_upgrade": any_lift,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "target_0p61": TARGET,
        "gap_x": gap_x,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "calendar_seasonality_entry": False,
        "reopens_thick_edge_calendar_pause": False,
        "grid": grid_summary(),
        "cells": cells,
        "headline_zh": headline,
        "distance_zh": headline,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_edge_decay_staleness_gate_htf_summary.json", summary)
    write_json(
        OUT_DIR / "thick_edge_edge_decay_staleness_gate_htf_handoff.json",
        {
            "kind": "edge_decay_staleness_gate_htf_HANDOFF",
            "family": FAMILY,
            "code": CODE,
            "status": status,
            "n_pass": n_pass,
            "n_fail": n_fail,
            "best_emit_day_rate": best_emit,
            "claimable_upgrade": any_lift,
            "claimable_holds_ptisrc": CLAIMABLE,
            "claimable_out": claimable_out,
            "gap_x": gap_x,
            "ENABLE": False,
            "next_family": NEXT_FAMILY,
            "distance_zh": headline,
            "ts_hk": now_hk(),
        },
    )
    pack = {
        "kind": "edge_decay_staleness_gate",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "screen_ran": True,
        "fake_24_cell": False,
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "calendar_seasonality_entry": False,
        "reopens_thick_edge_calendar_pause": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "n_pass": n_pass,
        "n_fail": n_fail,
    }
    assert_edsg_redlines(pack)
    return summary


def main() -> int:
    s = run_screen()
    print(
        json.dumps(
            {
                "n_pass": s["n_pass"],
                "n_fail": s["n_fail"],
                "best_emit": s["best_emit_day_rate"],
                "lift": s["claimable_upgrade"],
                "claimable_out": s["claimable_out"],
                "next": s["next_family"],
                "status": s["status"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
