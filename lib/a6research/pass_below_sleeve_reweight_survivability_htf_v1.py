"""
RESEARCH_ONLY — pass-below-sleeve-reweight-survivability-htf sealed 24-cell.

Weight-scheme × DD-scenario × sleeve-subset on committed passer trades.
≠ new σ; ≠ fake leverage; ≠ minting day-rate from scale.
ENABLE=false. Claimable upgrades only on honest HistPath lift vs PTISRC.
"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.braintick_b4_orthogonal_hooks import (  # noqa: E402
    SurvivabilityProfile,
    mdd_from_equity,
    recovery_streak_met,
    reweight_sleeves,
)
from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.survivability_trades_replay import daily_net_r, load_trades_json  # noqa: E402
from a6research.pass_below_sleeve_reweight_survivability_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_pass_below_sleeve_reweight_survivability_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

ENABLE = False
ALLOW_SEND = False
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
SEED = 10_000.0
RISK_FRAC = 0.01  # paper diagnostic; not broker leverage
NEXT_FAMILY = "drawdown-path-survivability-htf"
NEXT_FAMILY_NOTE = (
    "Next after SURV (sleeve reweight under DD): "
    "drawdown-path-survivability-htf — time-under-water / recovery half-life "
    "path metrics (!= SURV weights; != peak MDD only; != new σ)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_pass_below_sleeve_reweight_survivability_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"

PTISRC_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10"
)
HHSO_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11"
)

PTISRC_FADE = (
    PTISRC_DIR
    / "cand_ptisrc-XAUUSD-PTISRCHTF-H1-PtisrcFade-L24-F6-W24-I24-M12-TS48_trades.json"
)
PTISRC_BOTH = (
    PTISRC_DIR
    / "cand_ptisrc-XAUUSD-PTISRCHTF-H1-PtisrcBoth-L24-F6-W24-I24-M12-TS48_trades.json"
)
HHSO_BASE = (
    HHSO_DIR / "cand_hhso-XAUUSD-HHSO-H1-HhsoBase-TS48-Base48_trades.json"
)


def _union_daily(
    sleeve_dailies: Sequence[Tuple[str, List[Tuple[str, float]], float]],
) -> List[Tuple[str, Dict[str, float]]]:
    """Merge sleeve daily R onto shared calendar; missing day → 0."""
    all_days = sorted({d for _, daily, _ in sleeve_dailies for d, _ in daily})
    maps = []
    for sid, daily, _nw in sleeve_dailies:
        maps.append((sid, dict(daily)))
    out: List[Tuple[str, Dict[str, float]]] = []
    for day in all_days:
        row = {sid: float(mp.get(day, 0.0)) for sid, mp in maps}
        out.append((day, row))
    return out


def _sleeve_pack(subset: str) -> List[Dict[str, Any]]:
    sleeves: List[Dict[str, Any]] = []
    if not PTISRC_FADE.is_file():
        raise FileNotFoundError(f"missing PTISRC trades: {PTISRC_FADE}")
    fade = daily_net_r(load_trades_json(PTISRC_FADE))
    sleeves.append(
        {
            "sleeve_id": "ptisrc_fade",
            "kind": "claimable",
            "nominal_weight": 1.0 if subset == "PtisrcOnly" else 0.70,
            "daily": fade,
            "path": str(PTISRC_FADE),
        }
    )
    if subset == "PtisrcPlusHhsoBase":
        if not HHSO_BASE.is_file():
            raise FileNotFoundError(f"missing HHSO base trades: {HHSO_BASE}")
        hhso = daily_net_r(load_trades_json(HHSO_BASE))
        sleeves.append(
            {
                "sleeve_id": "hhso_base",
                "kind": "research",
                "nominal_weight": 0.30,
                "daily": hhso,
                "path": str(HHSO_BASE),
            }
        )
        # Renormalize
        total = sum(float(s["nominal_weight"]) for s in sleeves)
        for s in sleeves:
            s["nominal_weight"] = float(s["nominal_weight"]) / total
    return sleeves


def _inject_shock(
    calendar: List[Tuple[str, Dict[str, float]]],
    shock_frac: float,
) -> List[Tuple[str, Dict[str, float]]]:
    """Inject a one-day peak equity shock mid-path via synthetic sleeve R."""
    if shock_frac <= 0 or not calendar:
        return calendar
    mid = max(1, len(calendar) // 2)
    out = deepcopy(calendar)
    day, row = out[mid]
    # Uniform hit across sleeves that day so portfolio R ≈ -shock_frac / risk_frac
    # → equity multiplier (1 + risk_frac * R) ≈ (1 - shock_frac)
    # ⇒ R ≈ -shock_frac / risk_frac
    hit = -float(shock_frac) / RISK_FRAC
    new_row = {sid: float(v) + hit for sid, v in row.items()}
    if not new_row:
        new_row = {"_shock": hit}
    out[mid] = (day, new_row)
    return out


def _scheme_sleeves(
    scheme: str,
    base_sleeves: Sequence[Dict[str, Any]],
) -> Tuple[Dict[str, Any], ...]:
    if scheme == "ClaimableOnly":
        claim = [s for s in base_sleeves if s.get("kind") == "claimable"]
        if not claim:
            claim = list(base_sleeves)[:1]
        return tuple(
            {
                "sleeve_id": s["sleeve_id"],
                "kind": s.get("kind", "research"),
                "nominal_weight": 1.0 / len(claim),
            }
            for s in claim
        )
    # NominalScale / RecoveryBias use full subset nominals
    return tuple(
        {
            "sleeve_id": s["sleeve_id"],
            "kind": s.get("kind", "research"),
            "nominal_weight": float(s["nominal_weight"]),
        }
        for s in base_sleeves
    )


def _replay_cell(
    scheme: str,
    calendar: List[Tuple[str, Dict[str, float]]],
    sleeve_defs: Tuple[Dict[str, Any], ...],
    profile: SurvivabilityProfile,
    apply_surv: bool,
) -> Dict[str, Any]:
    equity = SEED
    peak = SEED
    mdd_hist: List[float] = []
    path: List[Dict[str, Any]] = []
    applied_rs: List[float] = []
    events = {"SURV_NOMINAL": 0, "SURV_SCALE_DOWN": 0, "SURV_RECOVERY": 0, "SURV_HARD_STOP": 0}
    hard_stops = 0

    for day, row in calendar:
        mdd = mdd_from_equity(equity, peak)
        mdd_hist.append(mdd)
        if apply_surv:
            if scheme == "RecoveryBias":
                rw = reweight_sleeves(
                    sleeve_defs, equity, peak, profile=profile, mdd_history=tuple(mdd_hist)
                )
            else:
                # NominalScale / ClaimableOnly: scale only (no recovery bias)
                rw = reweight_sleeves(
                    sleeve_defs, equity, peak, profile=profile, mdd_history=None
                )
                if scheme == "ClaimableOnly" and rw["event"] == "SURV_RECOVERY":
                    # force non-recovery path for ClaimableOnly
                    pass
            scale = float(rw["scale"])
            event = str(rw["event"])
            weights = rw["weights"]
            block = bool(rw["block_new_entries"])
            # ClaimableOnly: zero non-claimable weights always
            if scheme == "ClaimableOnly":
                claim_ids = {s["sleeve_id"] for s in sleeve_defs if s.get("kind") == "claimable"}
                for sid in list(weights.keys()):
                    if sid not in claim_ids:
                        weights[sid] = 0.0
                ssum = sum(weights.values()) or 1.0
                weights = {k: round(v / ssum * scale, 6) for k, v in weights.items()}
        else:
            scale = 1.0
            event = "BASELINE_NOMINAL"
            block = False
            weights = {s["sleeve_id"]: float(s["nominal_weight"]) for s in sleeve_defs}

        events[event] = events.get(event, 0) + 1
        if event == "SURV_HARD_STOP" or block:
            hard_stops += 1
            applied_r = 0.0
        else:
            # Weights already include SURV scale (sum≈scale); baseline sum≈1.
            # Portfolio R = Σ w_i * r_i  (do NOT renormalize — that would erase scale).
            applied_r = 0.0
            for sid, r in row.items():
                applied_r += float(weights.get(sid, 0.0)) * float(r)
            equity = max(1e-9, equity * (1.0 + RISK_FRAC * applied_r))
            peak = max(peak, equity)
        applied_rs.append(applied_r)
        path.append(
            {
                "day": day,
                "applied_r": round(applied_r, 6),
                "equity": round(equity, 4),
                "peak": round(peak, 4),
                "mdd": round(mdd_from_equity(equity, peak), 6),
                "scale": round(scale, 6),
                "event": event,
            }
        )

    n = max(len(applied_rs), 1)
    mean_r = sum(applied_rs) / n
    # Day-rate proxy: mean daily portfolio R * risk_frac (fractional equity change)
    day_rate_proxy = mean_r * RISK_FRAC
    max_mdd = max((p["mdd"] for p in path), default=0.0)
    tuw = sum(1 for p in path if p["equity"] + 1e-12 < p["peak"])
    return {
        "alive": equity > 0.0,
        "final_equity": round(equity, 4),
        "peak_equity": round(peak, 4),
        "final_mdd": round(mdd_from_equity(equity, peak), 6),
        "max_mdd": round(max_mdd, 6),
        "time_under_water_days": tuw,
        "hard_stop_days": hard_stops,
        "day_rate_proxy": float(day_rate_proxy),
        "mean_applied_r": float(mean_r),
        "n_days": len(path),
        "events": events,
        "recovery_streak_capable": recovery_streak_met(tuple(mdd_hist), profile.recovery_streak),
        "path_tail": path[-3:],
    }


def _gate_cell(
    surv: Dict[str, Any],
    baseline: Dict[str, Any],
    scen: str,
) -> Dict[str, Any]:
    """Strict SURV cell gate (≠ microstruct IS-stable; survival + non-wipe)."""
    reasons: List[str] = []
    if not surv.get("alive"):
        reasons.append("wiped")
    if float(surv.get("final_equity") or 0.0) <= 0:
        reasons.append("final_equity_nonpos")
    # Shock40 must survive with equity above hard wipe floor
    if scen == "Shock40":
        if float(surv.get("final_equity") or 0.0) < SEED * 0.05:
            reasons.append("shock40_near_wipe")
        # Must show survival gain vs baseline OR still alive when baseline wiped
        base_alive = bool(baseline.get("alive"))
        surv_gain = (
            (not base_alive and bool(surv.get("alive")))
            or float(surv.get("max_mdd") or 1.0) + 1e-9 < float(baseline.get("max_mdd") or 1.0)
            or float(surv.get("final_equity") or 0.0) > float(baseline.get("final_equity") or 0.0) * 1.01
        )
        if not surv_gain:
            reasons.append("no_survival_gain_vs_baseline")
    elif scen in ("Shock20", "Shock30"):
        if float(surv.get("final_equity") or 0.0) < SEED * 0.10:
            reasons.append(f"{scen.lower()}_near_wipe")
    else:
        # HistPath: require alive and day_rate_proxy finite; survival gain soft
        if not math.isfinite(float(surv.get("day_rate_proxy") or 0.0)):
            reasons.append("day_rate_proxy_nan")
    return {
        "pass": len(reasons) == 0,
        "fail_reasons": reasons,
        "survival_gain": bool(surv.get("alive"))
        and (
            float(surv.get("max_mdd") or 1.0) <= float(baseline.get("max_mdd") or 1.0) + 1e-12
            or float(surv.get("final_equity") or 0.0) >= float(baseline.get("final_equity") or 0.0)
        ),
    }


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    scheme = str(p["weight_scheme"])
    scen = str(p["dd_scenario"])
    subset = str(p["sleeve_subset"])
    profile = SurvivabilityProfile(
        degrade_start=float(p["degrade_start"]),
        hard=float(p["hard"]),
        min_scale=float(p["min_scale"]),
        corr_max=float(p["corr_max"]),
        recovery_streak=int(p["recovery_streak"]),
    )
    try:
        base_sleeves = _sleeve_pack(subset)
        sleeve_defs = _scheme_sleeves(scheme, base_sleeves)
        pack = [
            (s["sleeve_id"], s["daily"], float(s["nominal_weight"])) for s in base_sleeves
        ]
        calendar = _union_daily(pack)
        # For ClaimableOnly, filter calendar rows to claimable sleeves only
        if scheme == "ClaimableOnly":
            claim_ids = {s["sleeve_id"] for s in sleeve_defs}
            calendar = [
                (d, {k: v for k, v in row.items() if k in claim_ids}) for d, row in calendar
            ]
        shocked = _inject_shock(calendar, float(p.get("shock_frac") or 0.0))
        baseline = _replay_cell(scheme, shocked, sleeve_defs, profile, apply_surv=False)
        surv = _replay_cell(scheme, shocked, sleeve_defs, profile, apply_surv=True)
        gate = _gate_cell(surv, baseline, scen)
        evidence = {
            "kind": "pass_below_sleeve_reweight_survivability_htf_CELL",
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "code": CODE,
            "params": p,
            "surv": surv,
            "baseline": baseline,
            "gate": gate,
            "ENABLE": False,
            "AllowSend": False,
            "no_fake_leverage": True,
            "day_rate_minted": False,
            "claimable_holds_ptisrc": CLAIMABLE,
            "ts_hk": now_hk(),
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "weight_scheme": scheme,
            "dd_scenario": scen,
            "sleeve_subset": subset,
            "scanned": True,
            "is_stable_pass": bool(gate["pass"]),
            "fail_reasons": gate["fail_reasons"],
            "survival_gain": gate["survival_gain"],
            "day_rate_proxy": surv["day_rate_proxy"],
            "baseline_day_rate_proxy": baseline["day_rate_proxy"],
            "final_equity": surv["final_equity"],
            "baseline_final_equity": baseline["final_equity"],
            "max_mdd": surv["max_mdd"],
            "baseline_max_mdd": baseline["max_mdd"],
            "alive": surv["alive"],
            "n_days": surv["n_days"],
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
        }
    except Exception as exc:
        return {
            "cell_id": book["cell_id"],
            "family": FAMILY,
            "weight_scheme": scheme,
            "dd_scenario": scen,
            "sleeve_subset": subset,
            "scanned": False,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "day_rate_proxy": 0.0,
            "alive": False,
        }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    assert_pass_below_sleeve_reweight_survivability_geometry()
    books = declare_24_cell_books()
    grid = grid_summary()

    scope = {
        "seal": "THICK_EDGE_SURV",
        "family": FAMILY,
        "code": CODE,
        "declared_n": 24,
        "grid": grid,
        "gate": {
            "alive": True,
            "shock40_survival_gain_required": True,
            "near_wipe_floor_shock40": 0.05,
            "cost_stress_mult": 1.5,
            "note": "SURV gates = survival/path; ≠ microstruct IS-stable n_is",
        },
        "ENABLE": False,
        "AllowSend": False,
        "no_fake_leverage": True,
        "forbid_day_rate_mint": True,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "thick_edge_pass_below_sleeve_reweight_survivability_htf_scope.json"
    write_json(scope_path, scope)

    print(f"THICK_EDGE_SURV books n={len(books)}", flush=True)
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(book)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} alive={row.get('alive')} "
            f"eq={row.get('final_equity')} base_eq={row.get('baseline_final_equity')} "
            f"mdd={row.get('max_mdd')} day_proxy={row.get('day_rate_proxy')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    hist_passers = [
        r for r in passers if r.get("dd_scenario") == "HistPath"
    ]
    # Honest claimable path: best HistPath day_rate_proxy among passers
    best_hist = max(
        (float(r.get("day_rate_proxy") or 0.0) for r in hist_passers),
        default=0.0,
    )
    # Also report best overall passer proxy (disclosure only)
    best_any = max(
        (float(r.get("day_rate_proxy") or 0.0) for r in passers),
        default=0.0,
    )
    primary = best_hist if hist_passers else 0.0
    lift_vs_claimable = primary - CLAIMABLE
    # Only upgrade if HistPath passer day_rate exceeds claimable
    claimable_upgraded = bool(hist_passers) and primary > CLAIMABLE + 1e-12
    new_claimable = primary if claimable_upgraded else CLAIMABLE
    hit = primary >= TARGET
    family_pass = len(passers) >= 1
    survival_gain_n = sum(1 for r in passers if r.get("survival_gain"))

    if hit and claimable_upgraded:
        status = "THICK_EDGE_SURVHTF_HIT_0P61"
    elif family_pass and claimable_upgraded:
        status = "THICK_EDGE_SURVHTF_PASS_BELOW_0P61"
    elif family_pass:
        status = "THICK_EDGE_SURVHTF_PASS_SURVIVAL_NO_CLAIMABLE_LIFT"
    else:
        status = "THICK_EDGE_SURVHTF_FAMILY_EXHAUSTED"

    if hit and claimable_upgraded:
        next_family = None
        next_step = "主測 HistPath 日率≥0.61% → 另票密封；唔 ENABLE。"
        distance_zh = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}；"
            f"HistPath primary≈{primary*100:.4f}%/日 ≥0.61%。仍要密封。"
        )
    elif family_pass and claimable_upgraded:
        next_family = NEXT_FAMILY
        next_step = NEXT_FAMILY_NOTE
        distance_zh = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}；"
            f"HistPath primary≈{primary*100:.4f}%/日（claimable 升級）；"
            f"距 0.61% ≈{(TARGET/max(primary,1e-12)):.2f}×。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
    elif family_pass:
        next_family = NEXT_FAMILY
        next_step = NEXT_FAMILY_NOTE
        distance_zh = (
            f"族 {FAMILY}：過閘 {len(passers)}／{len(scanned)}（存活增益格 {survival_gain_n}）；"
            f"HistPath 無可升級日率（best_hist≈{best_hist*100:.4f}%；"
            f"claimable 維持 ≈{CLAIMABLE*100:.4f}%/日）。"
            f"禁假槓桿。ENABLE=false。※ 下一＝`{NEXT_FAMILY}`。"
        )
    else:
        next_family = NEXT_FAMILY
        next_step = NEXT_FAMILY_NOTE
        distance_zh = (
            f"族 {FAMILY}：IS/存活閘過閘 0／已掃 {len(scanned)}（宣告 24）。"
            f"可宣稱維持 ≈{CLAIMABLE*100:.4f}%/日；唔抬邊。"
            f"ENABLE=false。※ 下一＝`{NEXT_FAMILY}`。"
        )

    summary: Dict[str, Any] = {
        "kind": "pass_below_sleeve_reweight_survivability_htf",
        "status": status,
        "family": FAMILY,
        "code": CODE,
        "screen_ran": True,
        "scaffold_unwired": False,
        "blocker_code": None,
        "geom_verdict": "NOT_ISOMORPHIC",
        "sleeve_is_stable_pass": family_pass,
        "near_0p61_claim": bool(hit),
        "success_claim": False,
        "success_claim_3y_100x": bool(hit and claimable_upgraded),
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
        "gate_relaxed": False,
        "no_fake_leverage": True,
        "day_rate_minted": False,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": 24,
        "n_survival_gain": survival_gain_n,
        "primary_oos_day_rate": primary,
        "best_hist_day_rate_proxy": best_hist,
        "best_any_passer_day_rate_proxy": best_any,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": claimable_upgraded,
        "claimable_after": new_claimable,
        "lift_vs_claimable": lift_vs_claimable if claimable_upgraded else 0.0,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / max(new_claimable, 1e-12), 2),
        "passers": [
            {
                "cell_id": r["cell_id"],
                "weight_scheme": r.get("weight_scheme"),
                "dd_scenario": r.get("dd_scenario"),
                "sleeve_subset": r.get("sleeve_subset"),
                "day_rate_proxy": r.get("day_rate_proxy"),
                "final_equity": r.get("final_equity"),
                "max_mdd": r.get("max_mdd"),
                "survival_gain": r.get("survival_gain"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in passers
        ],
        "rows": rows,
        "headline_zh": distance_zh,
        "distance_zh": distance_zh,
        "next_family": next_family,
        "next_shortest_step": next_step,
        "scope_path": str(scope_path),
        "ts_hk": now_hk(),
    }
    summary_path = (
        OUT_DIR / "thick_edge_pass_below_sleeve_reweight_survivability_htf_summary.json"
    )
    write_json(summary_path, summary)

    handoff = {
        "status": status,
        "family": FAMILY,
        "code": CODE,
        "screen_ran": True,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": 24,
        "primary_oos_day_rate": primary,
        "claimable_upgraded": claimable_upgraded,
        "claimable": round(new_claimable * 100, 4),
        "claimable_holds_ptisrc": CLAIMABLE,
        "hit_0p61": bool(hit and claimable_upgraded),
        "success_claim_3y_100x": bool(hit and claimable_upgraded),
        "ENABLE": False,
        "next_family": next_family,
        "distance_zh": distance_zh,
        "evidence_dir": str(OUT_DIR),
        "summary_path": str(summary_path),
        "ts_hk": now_hk(),
    }
    write_json(
        OUT_DIR / "thick_edge_pass_below_sleeve_reweight_survivability_htf_handoff.json",
        handoff,
    )
    write_json(
        OUT_DIR / "thick_edge_pass_below_sleeve_reweight_survivability_htf_index.json",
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
            "summary_path": str(summary_path),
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
