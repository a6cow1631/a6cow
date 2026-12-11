"""
RESEARCH_ONLY — drawdown-path-survivability-htf sealed 24-scenario screen.

Path duration×depth / recovery metrics on committed passer trades + shocks.
≠ SURV weights (uses baseline scale=1 path + optional SURV overlay for compare);
≠ day-rate mint; ≠ PAUSE reopen.
ENABLE=false.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.drawdown_path_survivability import path_metrics_from_equity  # noqa: E402
from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6research.drawdown_path_survivability_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_drawdown_path_survivability_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.pass_below_sleeve_reweight_survivability_htf_v1 import (  # noqa: E402
    RISK_FRAC,
    SEED,
    _inject_shock,
    _replay_cell,
    _scheme_sleeves,
    _sleeve_pack,
    _union_daily,
)
from a6port.braintick_b4_orthogonal_hooks import (  # noqa: E402
    SurvivabilityProfile,
    mdd_from_equity,
    reweight_sleeves,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
NEXT_FAMILY = "edge-half-life-monitor-htf"
NEXT_FAMILY_NOTE = (
    "Next after DPS (path TUW/recovery metrics): "
    "edge-half-life-monitor-htf — edge decay diagnostic (!= day-rate mint; "
    "!= calendar PAUSE reopen; post-seal monitor)."
)

OUT_DIR = (
    REPO_ROOT / "research" / "evidence" / "thick_edge_drawdown_path_survivability_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"


def _gate_dps(focus: str, metrics: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    reasons: List[str] = []
    if not metrics.get("alive"):
        reasons.append("wiped")
    n = max(int(metrics.get("n_steps") or 0), 1)
    if focus == "MaxMddCap":
        if float(metrics.get("max_mdd") or 1.0) > float(params["max_mdd_cap"]) + 1e-12:
            reasons.append(
                f"max_mdd>{params['max_mdd_cap']} ({metrics.get('max_mdd')})"
            )
    elif focus == "TuWCap":
        longest = float(metrics.get("longest_tuw_days") or 0)
        if longest / n > float(params["tuw_frac_cap"]) + 1e-12:
            reasons.append(
                f"tuw_frac>{params['tuw_frac_cap']} ({longest}/{n})"
            )
    else:  # RecoveryHalfLife
        med = float(metrics.get("median_recovery_days") or 0)
        if med > float(params["recovery_median_cap"]) + 1e-12:
            reasons.append(
                f"median_recovery>{params['recovery_median_cap']} ({med})"
            )
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    focus = str(p["metric_focus"])
    scen = str(p["dd_scenario"])
    subset = str(p["sleeve_subset"])
    profile = SurvivabilityProfile()
    try:
        base_sleeves = _sleeve_pack(subset)
        sleeve_defs = _scheme_sleeves("NominalScale", base_sleeves)
        pack = [
            (s["sleeve_id"], s["daily"], float(s["nominal_weight"])) for s in base_sleeves
        ]
        calendar = _inject_shock(_union_daily(pack), float(p.get("shock_frac") or 0.0))
        # DPS measures path under SURV overlay (cockroach path) vs caps
        surv = _replay_cell("NominalScale", calendar, sleeve_defs, profile, apply_surv=True)
        equity = SEED
        peak = SEED
        eqs: List[float] = []
        for _day, row in calendar:
            rw = reweight_sleeves(
                sleeve_defs, equity, peak, profile=profile, mdd_history=None
            )
            event = str(rw["event"])
            weights = rw["weights"]
            if event == "SURV_HARD_STOP" or rw["block_new_entries"]:
                applied_r = 0.0
            else:
                applied_r = sum(
                    float(weights.get(sid, 0.0)) * float(r) for sid, r in row.items()
                )
                equity = max(1e-9, equity * (1.0 + RISK_FRAC * applied_r))
                peak = max(peak, equity)
            eqs.append(equity)
        metrics = path_metrics_from_equity(eqs)
        gate = _gate_dps(focus, metrics, p)
        evidence = {
            "kind": "drawdown_path_survivability_htf_CELL",
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "code": CODE,
            "params": p,
            "metrics": metrics,
            "gate": gate,
            "surv_summary": {
                "final_equity": surv.get("final_equity"),
                "max_mdd": surv.get("max_mdd"),
                "day_rate_proxy": surv.get("day_rate_proxy"),
            },
            "ENABLE": False,
            "AllowSend": False,
            "day_rate_minted": False,
            "claimable_holds_ptisrc": CLAIMABLE,
            "ts_hk": now_hk(),
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "metric_focus": focus,
            "dd_scenario": scen,
            "sleeve_subset": subset,
            "scanned": True,
            "is_stable_pass": bool(gate["pass"]),
            "fail_reasons": gate["fail_reasons"],
            "metrics": metrics,
            "day_rate_proxy": float(surv.get("day_rate_proxy") or 0.0),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
        }
    except Exception as exc:
        return {
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "metric_focus": focus,
            "dd_scenario": scen,
            "sleeve_subset": subset,
            "scanned": False,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "day_rate_proxy": 0.0,
        }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    assert_drawdown_path_survivability_geometry()
    books = declare_24_cell_books()
    scope = {
        "seal": "THICK_EDGE_DPS",
        "family": FAMILY,
        "code": CODE,
        "declared_n": 24,
        "grid": grid_summary(),
        "ENABLE": False,
        "AllowSend": False,
        "no_fake_leverage": True,
        "forbid_day_rate_mint": True,
        "claimable_holds_ptisrc": CLAIMABLE,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "thick_edge_drawdown_path_survivability_htf_scope.json"
    write_json(scope_path, scope)

    print(f"THICK_EDGE_DPS books n={len(books)}", flush=True)
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(book)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        m = row.get("metrics") or {}
        print(
            f"    {flag} alive={m.get('alive')} max_mdd={m.get('max_mdd')} "
            f"tuw={m.get('longest_tuw_days')} med_rec={m.get('median_recovery_days')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    hist = [r for r in passers if r.get("dd_scenario") == "HistPath"]
    best_hist = max((float(r.get("day_rate_proxy") or 0.0) for r in hist), default=0.0)
    primary = best_hist if hist else 0.0
    claimable_upgraded = bool(hist) and primary > CLAIMABLE + 1e-12
    new_claimable = primary if claimable_upgraded else CLAIMABLE
    hit = primary >= TARGET
    family_pass = len(passers) >= 1

    if hit and claimable_upgraded:
        status = "THICK_EDGE_DPSHTF_HIT_0P61"
    elif family_pass and claimable_upgraded:
        status = "THICK_EDGE_DPSHTF_PASS_BELOW_0P61"
    elif family_pass:
        status = "THICK_EDGE_DPSHTF_PASS_PATH_NO_CLAIMABLE_LIFT"
    else:
        status = "THICK_EDGE_DPSHTF_FAMILY_EXHAUSTED"

    next_family = None if (hit and claimable_upgraded) else NEXT_FAMILY
    if family_pass and not claimable_upgraded:
        distance_zh = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}；"
            f"路徑指標過閘但 HistPath 日率 proxy≈{best_hist*100:.4f}% "
            f"唔升級 claimable（維持 ≈{CLAIMABLE*100:.4f}%/日）。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
    elif family_pass and claimable_upgraded:
        distance_zh = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}；"
            f"claimable 升級至 ≈{primary*100:.4f}%/日。ENABLE=false。"
        )
    else:
        distance_zh = (
            f"族 {FAMILY}：過閘 0／{len(scanned)}；claimable 維持 ≈{CLAIMABLE*100:.4f}%/日。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )

    summary: Dict[str, Any] = {
        "kind": "drawdown_path_survivability_htf",
        "status": status,
        "family": FAMILY,
        "code": CODE,
        "screen_ran": True,
        "scaffold_unwired": False,
        "geom_verdict": "NOT_ISOMORPHIC",
        "sleeve_is_stable_pass": family_pass,
        "success_claim": False,
        "success_claim_3y_100x": bool(hit and claimable_upgraded),
        "ENABLE": False,
        "AllowSend": False,
        "no_fake_leverage": True,
        "day_rate_minted": False,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": 24,
        "primary_oos_day_rate": primary,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": claimable_upgraded,
        "claimable_after": new_claimable,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / max(new_claimable, 1e-12), 2),
        "passers": [
            {
                "cell_id": r["cell_id"],
                "metric_focus": r.get("metric_focus"),
                "dd_scenario": r.get("dd_scenario"),
                "sleeve_subset": r.get("sleeve_subset"),
                "metrics": r.get("metrics"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in passers
        ],
        "rows": rows,
        "headline_zh": distance_zh,
        "distance_zh": distance_zh,
        "next_family": next_family,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    summary_path = OUT_DIR / "thick_edge_drawdown_path_survivability_htf_summary.json"
    write_json(summary_path, summary)
    write_json(
        OUT_DIR / "thick_edge_drawdown_path_survivability_htf_handoff.json",
        {
            "status": status,
            "family": FAMILY,
            "code": CODE,
            "screen_ran": True,
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "n_declared": 24,
            "claimable_upgraded": claimable_upgraded,
            "claimable": round(new_claimable * 100, 4),
            "primary_oos_day_rate": primary,
            "ENABLE": False,
            "next_family": next_family,
            "distance_zh": distance_zh,
            "summary_path": str(summary_path),
            "ts_hk": now_hk(),
        },
    )
    write_json(
        OUT_DIR / "thick_edge_drawdown_path_survivability_htf_index.json",
        {
            "family": FAMILY,
            "status": status,
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "cells": [
                {
                    "cell_id": r["cell_id"],
                    "scanned": r.get("scanned"),
                    "is_stable_pass": r.get("is_stable_pass"),
                    "evidence_path": r.get("evidence_path"),
                }
                for r in rows
            ],
        },
    )
    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"claimable_upgraded={claimable_upgraded} primary={primary}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
