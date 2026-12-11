"""
RESEARCH_ONLY — execution-cost-wall-adaptive-htf sealed 24-cell screen.

Post-entry participation adapts to realized slip vs expected cost wall
on committed passer trade fills (proxy tape). ≠ HCW entry; ≠ HHSO TS.
ENABLE=false. cost×1.5 locked. Never mints day-rate from shrink.
Claimable upgrades only on honest HistTape adaptive lift vs PTISRC.
"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.execution_cost_wall_adaptive import (  # noqa: E402
    EcwaProfile,
    FillObs,
    adapt_participation,
    assert_ecwa_redlines,
    expected_wall_atr,
)
from a6port.survivability_trades_replay import load_trades_json  # noqa: E402
from a6research.execution_cost_wall_adaptive_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_execution_cost_wall_adaptive_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

ENABLE = False
ALLOW_SEND = False
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
SEED = 10_000.0
RISK_FRAC = 0.01  # paper diagnostic — not broker leverage
NEXT_FAMILY = "edge-decay-staleness-gate-htf"
NEXT_FAMILY_NOTE = (
    "Next after ECWA (post-entry participation adapt): "
    "edge-decay-staleness-gate-htf — actionable EHL staleness gate "
    "(!= calendar PAUSE; != ECWA fills; != HHSO horizon)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_execution_cost_wall_adaptive_htf_2026_12_11"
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
HHSO_BASE = (
    HHSO_DIR / "cand_hhso-XAUUSD-HHSO-H1-HhsoBase-TS48-Base48_trades.json"
)


def _load_sleeve_trades(subset: str) -> List[Dict[str, Any]]:
    if not PTISRC_FADE.is_file():
        raise FileNotFoundError(f"missing PTISRC trades: {PTISRC_FADE}")
    trades = load_trades_json(PTISRC_FADE)
    if subset == "PtisrcPlusHhsoBase":
        if not HHSO_BASE.is_file():
            raise FileNotFoundError(f"missing HHSO base trades: {HHSO_BASE}")
        hhso = load_trades_json(HHSO_BASE)
        w_p, w_h = 0.70, 0.30
        tot = w_p + w_h
        w_p, w_h = w_p / tot, w_h / tot
        out = [dict(t, _sleeve="ptisrc_fade", _w=w_p) for t in trades]
        out.extend(dict(t, _sleeve="hhso_base", _w=w_h) for t in hhso)
    else:
        out = [dict(t, _sleeve="ptisrc_fade", _w=1.0) for t in trades]
    out.sort(key=lambda t: (int(t.get("exit_ts") or 0), str(t.get("_sleeve") or "")))
    return out


def _slip_raw(t: Dict[str, Any]) -> float:
    try:
        g = float(t.get("r_gross", 0.0))
        n = float(t.get("r_net_stress", g))
        return abs(g - n)
    except (TypeError, ValueError):
        return 0.0


def _r_net(t: Dict[str, Any]) -> float:
    try:
        return float(t.get("r_net_stress", t.get("r_gross", 0.0)))
    except (TypeError, ValueError):
        return 0.0


def _build_fills(
    trades: Sequence[Dict[str, Any]],
    tape: str,
    profile: EcwaProfile,
) -> Tuple[List[FillObs], float]:
    raws = [_slip_raw(t) for t in trades]
    med = sorted(raws)[len(raws) // 2] if raws else 0.0
    # Expected wall reference (ATR units proxy via R-cost median floor)
    wall = max(float(med), float(profile.wall_atr_floor) * 0.05, 1e-6)
    # Also keep formula mirror for evidence
    _ = expected_wall_atr(0.12, profile)
    fills: List[FillObs] = []
    for i, t in enumerate(trades):
        realized = float(raws[i])
        if tape == "StressHiSlip":
            realized *= 1.50
        elif tape == "StressLoSlip":
            realized *= 0.50
        elif tape == "MixedRegime":
            realized *= 1.50 if (i % 2 == 0) else 0.50
        # HistTape: as-is
        fills.append(
            FillObs(
                expected_cost_atr=wall,
                realized_slip_atr=realized,
                intended_size=float(t.get("_w", 1.0)),
            )
        )
    return fills, wall


def _replay_with_participation(
    trades: Sequence[Dict[str, Any]],
    parts: Sequence[float],
) -> Dict[str, Any]:
    """Apply participation to trade R → daily → equity path."""
    buckets: Dict[str, float] = defaultdict(float)
    for t, part in zip(trades, parts):
        day = str(t.get("exit_day") or t.get("entry_day") or "")
        if not day:
            continue
        w = float(t.get("_w", 1.0))
        buckets[day] += float(part) * w * _r_net(t)
    daily = sorted(buckets.items())
    equity = SEED
    peak = SEED
    mdd = 0.0
    applied: List[float] = []
    for _day, r in daily:
        applied.append(float(r))
        equity *= 1.0 + RISK_FRAC * float(r)
        if equity > peak:
            peak = equity
        if peak > 0:
            mdd = max(mdd, 1.0 - equity / peak)
    n = len(applied)
    mean_r = float(sum(applied) / n) if n else 0.0
    return {
        "n_days": n,
        "mean_r": round(mean_r, 8),
        "day_rate_proxy": round(mean_r * RISK_FRAC, 10),
        "final_equity": round(equity, 4),
        "max_mdd": round(mdd, 6),
        "alive": equity > 1.0,
    }


def _gate(
    adapted: Dict[str, Any],
    replay_ad: Dict[str, Any],
    tape: str,
    profile: EcwaProfile,
) -> Dict[str, Any]:
    reasons: List[str] = []
    if not adapted.get("ok"):
        reasons.append(str(adapted.get("reason") or "adapt_fail"))
    part = float(adapted.get("participation", 0.0))
    if part < profile.min_participation - 1e-9 or part > profile.max_participation + 1e-9:
        reasons.append("participation_out_of_band")
    if not replay_ad.get("alive"):
        reasons.append("not_alive")
    if float(profile.cost_mult) < 1.5 - 1e-12:
        reasons.append("cost_mult_relaxed")
    actions = [s.get("action") for s in adapted.get("steps") or []]
    if tape == "StressHiSlip" and "SHRINK" not in actions:
        reasons.append("hi_slip_no_shrink")
    if tape == "StressLoSlip" and not any(a in ("WIDEN", "HOLD") for a in actions):
        reasons.append("lo_slip_no_widen_or_hold")
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    profile = EcwaProfile(
        wall_atr_floor=float(p["wall_atr_floor"]),
        cost_mult=float(p["cost_mult"]),
        slip_widen_ratio=float(p["slip_widen_ratio"]),
        slip_tighten_ratio=float(p["slip_tighten_ratio"]),
        min_participation=float(p["min_participation"]),
        max_participation=float(p["max_participation"]),
        forbid_hcw_entry_reopen=True,
        forbid_hhso_time_stop_reopen=True,
    )
    subset = str(p["sleeve_subset"])
    tape = str(p["slip_tape"])
    trades = _load_sleeve_trades(subset)
    fills, wall = _build_fills(trades, tape, profile)
    adapted = adapt_participation(fills, profile)
    parts_ad = [float(s["participation"]) for s in adapted.get("steps") or []]
    if len(parts_ad) != len(trades):
        # pad/truncate safely
        while len(parts_ad) < len(trades):
            parts_ad.append(profile.min_participation)
        parts_ad = parts_ad[: len(trades)]
    parts_fix = [1.0] * len(trades)
    replay_ad = _replay_with_participation(trades, parts_ad)
    replay_fix = _replay_with_participation(trades, parts_fix)
    gate = _gate(adapted, replay_ad, tape, profile)

    day_rate = float(replay_ad["day_rate_proxy"])
    lifts = bool(
        tape == "HistTape"
        and gate["pass"]
        and day_rate > CLAIMABLE + 1e-12
    )
    # Never claim lift from stress tapes or shrink-only paths
    if tape != "HistTape":
        lifts = False

    evidence = {
        "kind": "execution_cost_wall_adaptive_htf_CELL",
        "cell_id": book["cell_id"],
        "family": FAMILY,
        "code": CODE,
        "params": p,
        "n_trades": len(trades),
        "expected_wall_proxy": round(wall, 8),
        "adapted": {
            "ok": adapted.get("ok"),
            "participation": adapted.get("participation"),
            "n_fills": adapted.get("n_fills"),
            "n_shrink": sum(1 for s in adapted.get("steps") or [] if s.get("action") == "SHRINK"),
            "n_widen": sum(1 for s in adapted.get("steps") or [] if s.get("action") == "WIDEN"),
            "n_hold": sum(1 for s in adapted.get("steps") or [] if s.get("action") == "HOLD"),
            "day_rate_minted": False,
        },
        "replay_adaptive": replay_ad,
        "replay_fixed": replay_fix,
        "delta_day_rate_vs_fixed": round(
            float(replay_ad["day_rate_proxy"]) - float(replay_fix["day_rate_proxy"]),
            10,
        ),
        "gate": gate,
        "verdict": "PASS" if gate["pass"] else "FAIL",
        "claimable_upgrade_candidate": lifts,
        "claimable_holds_ptisrc": CLAIMABLE,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "reopens_hcw_entry": False,
        "reopens_hhso_time_stop": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "cost_mult": profile.cost_mult,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "ts_hk": now_hk(),
    }
    assert_ecwa_redlines(evidence)
    return evidence


def run_screen() -> Dict[str, Any]:
    assert_execution_cost_wall_adaptive_geometry()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    books = declare_24_cell_books()
    cells: List[Dict[str, Any]] = []
    n_pass = 0
    n_fail = 0
    hist_rates: List[float] = []
    any_lift = False
    for book in books:
        ev = run_book(book)
        cells.append(
            {
                "cell_id": ev["cell_id"],
                "verdict": ev["verdict"],
                "fail_reasons": ev["gate"]["fail_reasons"],
                "participation": ev["adapted"]["participation"],
                "day_rate_proxy": ev["replay_adaptive"]["day_rate_proxy"],
                "day_rate_fixed": ev["replay_fixed"]["day_rate_proxy"],
                "delta_vs_fixed": ev["delta_day_rate_vs_fixed"],
                "claimable_upgrade_candidate": ev["claimable_upgrade_candidate"],
                "slip_tape": ev["params"]["slip_tape"],
                "profile_name": ev["params"]["profile_name"],
                "sleeve_subset": ev["params"]["sleeve_subset"],
            }
        )
        line_path = LINES_DIR / f"{ev['cell_id']}_evidence.json"
        write_json(line_path, ev)
        if ev["verdict"] == "PASS":
            n_pass += 1
        else:
            n_fail += 1
        if ev["params"]["slip_tape"] == "HistTape":
            hist_rates.append(float(ev["replay_adaptive"]["day_rate_proxy"]))
            if ev["claimable_upgrade_candidate"]:
                any_lift = True

    hist_best = max(hist_rates) if hist_rates else 0.0
    claimable_out = float(hist_best) if any_lift else CLAIMABLE
    gap_x = round(TARGET / claimable_out, 2) if claimable_out > 0 else None

    if any_lift:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；HistTape 日率抬邊→claimable "
            f"≈{claimable_out*100:.4f}%/日。ENABLE=false。"
        )
        status = "ECWA_SEALED_LIFT"
    else:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；HistTape 日率≈{hist_best*100:.4f}%/日 "
            f"≪ claimable ≈{CLAIMABLE*100:.4f}%/日；唔升級。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
        status = "ECWA_SEALED_NO_LIFT"

    summary = {
        "kind": "execution_cost_wall_adaptive_htf_SUMMARY",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "n_declared": 24,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "hist_tape_best_day_rate": hist_best,
        "claimable_upgrade": any_lift,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "target_0p61": TARGET,
        "gap_x": gap_x,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "cost_mult": 1.5,
        "gate_relaxed": False,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "reopens_hcw_entry": False,
        "reopens_hhso_time_stop": False,
        "grid": grid_summary(),
        "cells": cells,
        "headline_zh": headline,
        "distance_zh": headline,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_execution_cost_wall_adaptive_htf_summary.json", summary)
    handoff = {
        "kind": "execution_cost_wall_adaptive_htf_HANDOFF",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "hist_tape_best_day_rate": hist_best,
        "claimable_upgrade": any_lift,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "gap_x": gap_x,
        "ENABLE": False,
        "next_family": NEXT_FAMILY,
        "distance_zh": headline,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_execution_cost_wall_adaptive_htf_handoff.json", handoff)
    pack = {
        "kind": "execution_cost_wall_adaptive",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "screen_ran": True,
        "fake_24_cell": False,
        "ENABLE": False,
        "AllowSend": False,
        "gate_relaxed": False,
        "cost_mult": 1.5,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "reopens_hcw_entry": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "n_pass": n_pass,
        "n_fail": n_fail,
    }
    assert_ecwa_redlines(pack)
    return summary


def main() -> int:
    s = run_screen()
    print(
        json.dumps(
            {
                "n_pass": s["n_pass"],
                "n_fail": s["n_fail"],
                "hist_best": s["hist_tape_best_day_rate"],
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
