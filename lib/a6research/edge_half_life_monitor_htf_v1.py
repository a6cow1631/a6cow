"""
RESEARCH_ONLY — edge-half-life-monitor-htf sealed 24-cell diagnostic.

Measures rolling edge half-life on committed passer trades.
NEVER mints/upgrades claimable day-rate from half-life alone.
ENABLE=false.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6research.edge_half_life_monitor_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_edge_half_life_monitor_geometry,
    declare_24_cell_books,
)
from a6research.pass_below_sleeve_reweight_survivability_htf_v1 import (  # noqa: E402
    RISK_FRAC,
    _sleeve_pack,
    _union_daily,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
NEXT_FAMILY = "execution-cost-wall-adaptive-htf"
NEXT_FAMILY_NOTE = (
    "Next after EHL (edge decay diagnostic): "
    "execution-cost-wall-adaptive-htf — adaptive cost wall (!= HCW entry; "
    "!= HHSO horizon; sealed fills when ready)."
)
OUT_DIR = (
    REPO_ROOT / "research" / "evidence" / "thick_edge_edge_half_life_monitor_htf_2026_12_11"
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


def _half_life_exp(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win + 5:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    # Rolling mean of signed R; fit exp decay of |mu| autocorrelation lag-1..win/2
    x = np.asarray(series[-win:], dtype=np.float64)
    mu = float(np.mean(x))
    # lag-1 autocorr of demeaned series as persistence proxy
    if len(x) < 3:
        return {"ok": False, "reason": "short_window", "half_life_days": None}
    xd = x - mu
    num = float(np.dot(xd[1:], xd[:-1]))
    den = float(np.dot(xd[:-1], xd[:-1]))
    rho = num / den if den > 1e-18 else 0.0
    rho = max(min(rho, 0.999), -0.999)
    if rho <= 0:
        hl = 0.0
    else:
        hl = float(math.log(0.5) / math.log(rho)) if rho > 0 else 0.0
    return {
        "ok": True,
        "half_life_days": round(hl, 4),
        "rho_lag1": round(rho, 6),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _half_life_linear(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = np.asarray(series[-win:], dtype=np.float64)
    t = np.arange(len(x), dtype=np.float64)
    # slope of cumulative sum — time to halve cumulative mean edge
    c = np.cumsum(x)
    # linear fit c ≈ a + b t
    b = float(np.polyfit(t, c, 1)[0])
    mu = float(np.mean(x))
    if abs(mu) <= 1e-12 or b * mu <= 0:
        hl = 0.0
    else:
        # days for cumulative to grow by |0.5 * mu * win|
        target = 0.5 * abs(mu) * win
        hl = float(target / abs(b)) if abs(b) > 1e-18 else float("inf")
    return {
        "ok": True,
        "half_life_days": round(hl, 4) if math.isfinite(hl) else None,
        "slope": round(b, 6),
        "mean_r": round(mu, 6),
        "day_rate_proxy_diag": round(mu * RISK_FRAC, 8),
    }


def _half_life_sign(series: Sequence[float], win: int) -> Dict[str, Any]:
    if len(series) < win:
        return {"ok": False, "reason": "short_series", "half_life_days": None}
    x = np.asarray(series[-win:], dtype=np.float64)
    signs = np.sign(x)
    # mean run length of same sign
    runs = []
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


def _measure(model: str, series: Sequence[float], win: int) -> Dict[str, Any]:
    if model == "ExpDecay":
        return _half_life_exp(series, win)
    if model == "LinearSlope":
        return _half_life_linear(series, win)
    return _half_life_sign(series, win)


def _gate(meas: Dict[str, Any]) -> Dict[str, Any]:
    reasons: List[str] = []
    if not meas.get("ok"):
        reasons.append(str(meas.get("reason") or "measure_fail"))
    else:
        hl = meas.get("half_life_days")
        if hl is None or not math.isfinite(float(hl)):
            reasons.append("half_life_undefined")
        elif float(hl) < 0:
            reasons.append("half_life_negative")
        # Diagnostic pass: finite non-negative half-life; NEVER upgrades claimable
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    win = int(p["window"])
    model = str(p["model"])
    subset = str(p["sleeve_subset"])
    try:
        series = _portfolio_daily(subset)
        meas = _measure(model, series, win)
        gate = _gate(meas)
        evidence = {
            "kind": "edge_half_life_monitor_htf_CELL",
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "code": CODE,
            "params": p,
            "measure": meas,
            "gate": gate,
            "ENABLE": False,
            "day_rate_minted": False,
            "claimable_holds_ptisrc": CLAIMABLE,
            "ts_hk": now_hk(),
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "window": win,
            "model": model,
            "sleeve_subset": subset,
            "scanned": True,
            "is_stable_pass": bool(gate["pass"]),
            "fail_reasons": gate["fail_reasons"],
            "half_life_days": meas.get("half_life_days"),
            "day_rate_proxy_diag": meas.get("day_rate_proxy_diag"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
        }
    except Exception as exc:
        return {
            "cell_id": book["cell_id"],
            "scanned": False,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
        }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    assert_edge_half_life_monitor_geometry()
    books = declare_24_cell_books()
    write_json(
        OUT_DIR / "thick_edge_edge_half_life_monitor_htf_scope.json",
        {
            "seal": "THICK_EDGE_EHL",
            "family": FAMILY,
            "code": CODE,
            "declared_n": 24,
            "ENABLE": False,
            "forbid_day_rate_mint": True,
            "claimable_holds_ptisrc": CLAIMABLE,
            "ts_hk_declared": now_hk(),
        },
    )
    print(f"THICK_EDGE_EHL books n={len(books)}", flush=True)
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(book)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} hl={row.get('half_life_days')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    # EHL never upgrades claimable from diagnostic alone
    claimable_upgraded = False
    family_pass = len(passers) >= 1
    status = (
        "THICK_EDGE_EHLHTF_PASS_DIAGNOSTIC_NO_CLAIMABLE_LIFT"
        if family_pass
        else "THICK_EDGE_EHLHTF_FAMILY_EXHAUSTED"
    )
    distance_zh = (
        f"族 {FAMILY}：診斷過閘 {len(passers)}／{len(scanned)}；"
        f"半生期診斷唔 mint 日率；claimable 維持 ≈{CLAIMABLE*100:.4f}%/日。"
        f"ENABLE=false。※ 下一＝`{NEXT_FAMILY}`。"
    )
    summary = {
        "kind": "edge_half_life_monitor_htf",
        "status": status,
        "family": FAMILY,
        "code": CODE,
        "screen_ran": True,
        "geom_verdict": "NOT_ISOMORPHIC",
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "AllowSend": False,
        "no_fake_leverage": True,
        "day_rate_minted": False,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": 24,
        "primary_oos_day_rate": 0.0,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": False,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "passers": [
            {
                "cell_id": r["cell_id"],
                "half_life_days": r.get("half_life_days"),
                "window": r.get("window"),
                "model": r.get("model"),
            }
            for r in passers
        ],
        "rows": rows,
        "headline_zh": distance_zh,
        "distance_zh": distance_zh,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    summary_path = OUT_DIR / "thick_edge_edge_half_life_monitor_htf_summary.json"
    write_json(summary_path, summary)
    write_json(
        OUT_DIR / "thick_edge_edge_half_life_monitor_htf_handoff.json",
        {
            "status": status,
            "family": FAMILY,
            "code": CODE,
            "screen_ran": True,
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "claimable_upgraded": False,
            "claimable": 0.2782,
            "ENABLE": False,
            "next_family": NEXT_FAMILY,
            "distance_zh": distance_zh,
            "summary_path": str(summary_path),
            "ts_hk": now_hk(),
        },
    )
    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"claimable_upgraded=false",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
