"""
RESEARCH_ONLY — Wave38 Family L edge-landscape-diag.

Upstream: GHI exhausted; Wave38 J/K queue (AC-138).

Diagnostic family with locked declared scope: on W33 EUR/XAU/XAG + up to 5
neighbors, re-run a small set of known rule classes from existing runners/champs.
Purpose: map where edge dies (cost / sample / TF) after live a6cost.
If any book passes §3.1 → fold formally; else FAMILY_EXHAUSTED + landscape conclusion.
No gate relaxation.

ENABLE=false. AllowSend=false. oil_mass=0.
"""
from __future__ import annotations

import json
import sys
import traceback
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import (  # type: ignore  # noqa: E402
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave25_family_strats_v1 import register_wave25_runners  # type: ignore  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    EXPLOSIVE,
    HARD_N_IS,
    IS_RATIO_MIN,
    LOCKED5_HIDS,
    OOS_KEEP_MIN,
    PACK_DEG,
    PACK_FLOOR,
    PACK_RISK,
    PACK_SCALE,
    PACK_TAP,
    PACK_VS,
    UPSTREAM_SCAN,
    calendar_core,
    eval_pack_pair,
    install_a6cost,
    is_stable_gate,
    line_daily_er,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import (  # type: ignore  # noqa: E402
    register_wave34_runners,
    resample_ohlc,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3840
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave38_edge_landscape_diag_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

# W33 three + max 5 neighbors (locked).
CORE = ["EURUSD", "XAUUSD", "XAGUSD"]
NEIGHBORS = ["GBPUSD", "AUDUSD", "US30", "USTEC", "JP225"]
SYMBOLS_CANDIDATE = CORE + NEIGHBORS
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# Locked rule-class cards (read from existing runners/champs; small set).
RULE_CARDS: List[Dict[str, Any]] = [
    {
        "rule": "champ_failfade",
        "label": "W15/W19 FAILFADE champ / locked candidate",
        "mode": "champ_or_locked",
    },
    {
        "rule": "atr_band_meanrev",
        "label": "Wave25 ATR-band meanrev Z1.5 mid48",
        "mode": "runner",
        "runner": "atr_band_meanrev",
        "tf": "M15",
        "minutes": 15,
        "min_children": 2,
        "params": {
            "mid_len": 48,
            "z_k": 1.5,
            "atr_len": 14,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "stop_atr_mult": 1.0,
            "side_mode": "both",
            "signal_hours": [7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
            "stop_distance_price": None,
            "take_distance_price": None,
        },
    },
    {
        "rule": "session_orb",
        "label": "Wave25 session ORB continuation N6",
        "mode": "runner",
        "runner": "session_orb_continuation",
        "tf": "M15",
        "minutes": 15,
        "min_children": 2,
        "params": {
            "orb_bars": 6,
            "atr_len": 14,
            "time_stop_bars": 72,
            "rr_overlay": 2.5,
            "k_beyond_atr": 0.0,
            "side_mode": "both",
            "orb_hours": [7, 8],
            "entry_hours": [8, 9, 10, 11],
            "stop_distance_price": None,
            "take_distance_price": None,
        },
    },
    {
        "rule": "donchian_m15_n24",
        "label": "Wave34-style Donchian M15 N24 (known positive-class)",
        "mode": "runner",
        "runner": "donchian_trend",
        "tf": "M15",
        "minutes": 15,
        "min_children": 2,
        "params": {
            "donchian_n": 24,
            "atr_len": 14,
            "time_stop_bars": 24,
            "rr_overlay": 2.0,
            "stop_atr_mult": 2.0,
            "side_mode": "both",
            "stop_distance_price": None,
            "take_distance_price": None,
        },
    },
    {
        "rule": "donchian_h1_n55",
        "label": "Wave34-style Donchian H1 N55",
        "mode": "runner",
        "runner": "donchian_trend",
        "tf": "H1",
        "minutes": 60,
        "min_children": 8,
        "params": {
            "donchian_n": 55,
            "atr_len": 14,
            "time_stop_bars": 20,
            "rr_overlay": 2.0,
            "stop_atr_mult": 2.0,
            "side_mode": "both",
            "stop_distance_price": None,
            "take_distance_price": None,
        },
    },
]


def cell_id(symbol: str, card: Dict[str, Any]) -> str:
    return f"{symbol}-LAND-{card['rule'].upper()}"


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir())


def cost_keys() -> set[str]:
    import a6cost

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        cache_ok = has_m5_cache(sym)
        cost_ok = sym in keys
        if cache_ok and cost_ok:
            valid.append(sym)
        else:
            reasons = []
            if not cache_ok:
                reasons.append("no_m5_cache")
            if not cost_ok:
                reasons.append("no_a6cost_key")
            skipped.append({"symbol": sym, "reason": "+".join(reasons)})
    books = []
    for sym in valid:
        for card in RULE_CARDS:
            books.append({"symbol": sym, "card": card, "cell_id": cell_id(sym, card)})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "books": books,
        "declared_n": len(books),
        "n_rules": len(RULE_CARDS),
        "cost_keys_n": len(keys),
    }


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def reason_tags(reasons: List[str]) -> List[str]:
    tags = []
    for reason in reasons:
        if reason.startswith("n_is<"):
            tags.append("n_is")
        elif reason.startswith("e_is<=0"):
            tags.append("e_is_nonpos")
        elif reason.startswith("e_is_knife"):
            tags.append("e_is_knife")
        elif reason.startswith("e_oos<=0"):
            tags.append("e_oos_nonpos")
        elif reason.startswith("IS≪OOS") or reason.startswith("IS<<OOS"):
            tags.append("is_ratio")
        elif reason.startswith("OOS_decay"):
            tags.append("oos_keep")
        else:
            tags.append("other")
    return tags


def death_tag(gate: Dict[str, Any], n_is: int, e_is: float, e_oos: float) -> str:
    reasons = gate.get("fail_reasons") or []
    if n_is < HARD_N_IS:
        return "sample"
    if e_is <= 0 and e_oos <= 0:
        return "cost_or_no_edge"
    if e_is <= 0 < e_oos:
        return "is_nonpos_cost"
    if any(r.startswith("e_is_knife") for r in reasons):
        return "knife_is"
    if any("IS" in r and "OOS" in r for r in reasons):
        return "is_luck_window"
    if any(r.startswith("OOS_decay") for r in reasons):
        return "oos_decay"
    if e_oos <= 0 < e_is:
        return "oos_collapse"
    return "other_gate"


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    bars, meta = mb.get_bars(
        symbol,
        cache_dir=cache,
        prefer_cache=True,
        force_fetch=False,
        count=BAR_COUNT,
        timeframe="M5",
        chunked=True,
    )
    info = {
        "cache_dir": str(cache),
        "bars_sha256": getattr(meta, "bars_sha256", None),
        "m5_n": int(len(bars)),
    }
    return bars, info


def run_champ_card(w19: Any, bars: np.ndarray, symbol: str, eur_atr: float) -> Tuple[int, int, float, float, str]:
    if symbol in ("EURUSD", "XAUUSD"):
        lr = w19.run_champion_line(
            bars, symbol_key=symbol, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        return int(lr.n_is), int(lr.n_oos), float(lr.e_r_is), float(lr.e_r_oos), "run_champion_line"
    hid = LOCKED5_HIDS.get(symbol)
    if hid and hid in w19.ACTIVE_CANDIDATES:
        res = w19.run_simple_wf(
            bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        return (
            int(res.is_fold.n_trades),
            int(res.oos_fold.n_trades),
            float(res.is_fold.metrics.e_r_net_stress or 0.0),
            float(res.oos_fold.metrics.e_r_net_stress or 0.0),
            f"active:{hid}",
        )
    # Neighbor without locked champ: skip as not_applicable (still declared scanned? mark unscanned reason)
    raise RuntimeError(f"no champ/locked candidate for {symbol}")


def run_runner_card(
    w19: Any, bars_tf: np.ndarray, card: Dict[str, Any], hid: str, eur_atr: float, book_sym: str
) -> Tuple[int, int, float, float]:
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "WAVE38_L_LANDSCAPE",
        "symbol_key": book_sym,
        "family": "edge-landscape-diag",
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": f"wave38-l: {card['label']}",
        "runner": card["runner"],
        "params": deepcopy(card["params"]),
        "mechanism": card["label"],
    }
    res = w19.run_simple_wf(
        bars_tf, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
    )
    return (
        int(res.is_fold.n_trades),
        int(res.oos_fold.n_trades),
        float(res.is_fold.metrics.e_r_net_stress or 0.0),
        float(res.oos_fold.metrics.e_r_net_stress or 0.0),
    )


def run_book(w19: Any, mb: Any, book: Dict[str, Any], eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    card = book["card"]
    cid = book["cell_id"]
    try:
        m5, info = load_m5(mb, sym)
        method = card["mode"]
        if card["mode"] == "champ_or_locked":
            n_is, n_oos, e_is, e_oos, method = run_champ_card(w19, m5, sym, eur_atr)
            tf = "M5"
            bars_n = len(m5)
        else:
            bars = resample_ohlc(m5, int(card["minutes"]), int(card["min_children"]))
            need = 80
            if len(bars) < need:
                raise RuntimeError(f"resampled bars too short: {len(bars)}")
            hid = f"H-W38-L-{cid}-20261209-DRAFT"
            n_is, n_oos, e_is, e_oos = run_runner_card(w19, bars, card, hid, eur_atr, sym)
            tf = card["tf"]
            bars_n = len(bars)
        gate = is_stable_gate(e_is, e_oos, n_is)
        death = "pass" if gate["pass"] else death_tag(gate, n_is, e_is, e_oos)
        span_days = max((int(m5["time"][-1]) - int(m5["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 / 3.0, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        evidence = {
            "hypothesis_id": f"H-W38-L-{cid}-20261209-DRAFT",
            "symbol": sym,
            "cell_id": cid,
            "family": "edge-landscape-diag",
            "rule": card["rule"],
            "rule_label": card["label"],
            "method": method,
            "timeframe": tf,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "death_tag": death,
            "bars_n": bars_n,
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "m5": info,
            "cost_stress_mult": 1.5,
            "ENABLE": False,
            "AllowSend": False,
            "kind": "COARSE_WF_EDGE_LANDSCAPE_DIAG_NOT_SEALED",
            "wave": 38,
            "experiment": "L_edge_landscape_diag",
            "oil_mass": 0.0,
            "diagnostic_family": True,
            "gates_not_relaxed": True,
        }
        ev_path = LINES_DIR / f"{cid}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": cid,
            "family": "edge-landscape-diag",
            "rule": card["rule"],
            "timeframe": tf,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "death_tag": death,
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave38_edge_landscape_diag",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": cid,
            "family": "edge-landscape-diag",
            "rule": card["rule"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "death_tag": "exception_or_missing_runner",
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave38_edge_landscape_diag",
            "traceback": traceback.format_exc()[-1200:],
        }


def load_wave33_stable3() -> List[Dict[str, Any]]:
    rows = []
    for sym in ("EURUSD", "XAUUSD", "XAGUSD"):
        path = W33_LINES / f"champ_{sym}_evidence.json"
        ev = load_json(path)
        gate = ev.get("is_stable") or {}
        if not gate.get("pass"):
            continue
        rows.append(
            {
                "symbol": sym,
                "cell_id": ev.get("cell_id"),
                "family": "locked5_champion",
                "n_is": ev.get("n_is"),
                "n_oos": ev.get("n_oos"),
                "e_r_is": ev.get("e_r_is"),
                "e_r_oos": ev.get("e_r_oos"),
                "is_ratio": gate.get("is_ratio"),
                "oos_keep": gate.get("oos_keep"),
                "evidence_path": str(path),
                "source": "wave33_champion_true_bar",
            }
        )
    return rows


def fold_rank_key(row: Dict[str, Any]) -> Tuple[float, int]:
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    return (min(e_is, e_oos), int(row.get("n_is") or 0))


def new_daily(row: Dict[str, Any]) -> float:
    e_cap = min(float(row["e_r_is"]), float(row["e_r_oos"]))
    tpd = float(row.get("tpd_oos_measured") or 0.0)
    return e_cap * tpd


def build_fold_books(
    stable3: List[Dict[str, Any]],
    passers: List[Dict[str, Any]],
    proxy_lines: Dict[str, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    base_dailies = [line_daily_er(r, proxy_lines, use_is_cap=True) for r in stable3]
    chosen = sorted(passers, key=fold_rank_key, reverse=True)[:TOP_FOLD]
    new_dailies = [new_daily(r) for r in chosen]
    books = [
        {
            "id": f"landscape_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)) if new_dailies else 0.0,
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "daily_ers": new_dailies,
            },
            "note": "IS-capped landscape passers only",
        },
        {
            "id": f"stable3_plus_landscape_eq{len(chosen)}",
            "combo": float(sum(base_dailies + new_dailies) / len(base_dailies + new_dailies)),
            "meta": {
                "kind": "stable3_plus_landscape_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
            },
            "note": "Wave33 stable3 IS-cap plus landscape passers; oil mass 0",
        },
    ]
    return books


def family_stop(
    *,
    declared_n: int,
    n_scanned: int,
    n_pass: int,
    n_joint: int,
    n_seal: int,
    best_x15: Optional[float],
) -> Dict[str, Any]:
    if n_scanned < declared_n:
        return {
            "FAMILY_EXHAUSTED": False,
            "reasons": ["scan_incomplete"],
            "next": "finish_declared_scope",
            "forbid_post_hoc_grid_expand": True,
        }
    why: List[str] = ["declared_scope_complete"]
    exhausted = False
    if n_pass == 0:
        exhausted = True
        why.append("zero_is_stable_passers")
    elif n_joint == 0 and (best_x15 is None or best_x15 <= W33_DEOIL_BEST_X15):
        exhausted = True
        why.append(
            "joint_stress_fail_and_best_x15_not_above_w33_deoil"
            f"({None if best_x15 is None else round(best_x15, 1)}<={W33_DEOIL_BEST_X15})"
        )
    elif n_seal == 0 and n_joint == 0:
        exhausted = True
        why.append("seal_all_red_no_stress_pass")
    return {
        "FAMILY_EXHAUSTED": exhausted,
        "reasons": why,
        "w33_deoil_best_x15": W33_DEOIL_BEST_X15,
        "best_x15": best_x15,
        "n_seal": n_seal,
        "next": "write_geometric_gap_update_jkl" if exhausted else "review_passers_before_pause",
        "forbid_post_hoc_grid_expand": True,
        "forbid_gate_relaxation": True,
    }


def landscape_conclusion(rows: List[Dict[str, Any]], passers: List[Dict[str, Any]]) -> Dict[str, Any]:
    scanned = [r for r in rows if r.get("scanned")]
    by_death: Dict[str, int] = {}
    by_rule: Dict[str, Dict[str, int]] = {}
    by_symbol: Dict[str, Dict[str, int]] = {}
    for r in scanned:
        d = str(r.get("death_tag") or "other")
        by_death[d] = by_death.get(d, 0) + 1
        rule = str(r.get("rule"))
        sym = str(r.get("symbol"))
        by_rule.setdefault(rule, {"scanned": 0, "pass": 0})
        by_rule[rule]["scanned"] += 1
        by_symbol.setdefault(sym, {"scanned": 0, "pass": 0})
        by_symbol[sym]["scanned"] += 1
        if r.get("is_stable_pass"):
            by_rule[rule]["pass"] += 1
            by_symbol[sym]["pass"] += 1
    # Where edge dies: majority tag among non-passers
    nonpass_death = {k: v for k, v in by_death.items() if k != "pass"}
    top_death = sorted(nonpass_death.items(), key=lambda kv: kv[1], reverse=True)
    zh = (
        "邊景觀：喺宣告市×規則卡上，IS 穩過閘＝"
        f"{len(passers)}／{len(scanned)}。"
        + (
            "有過閘線，按 §3.1 正式摺入（閘唔放寬）。"
            if passers
            else (
                "無過閘線。死亡主因（樣本／成本／刀鋒 IS／幸運窗／OOS 崩）分佈見 death_tag_counts；"
                "缺口仍喺邊本身，唔係未扭 scale。閘唔放寬。"
            )
        )
    )
    return {
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "death_tag_counts": by_death,
        "top_death_tags": top_death[:5],
        "by_rule": by_rule,
        "by_symbol": by_symbol,
        "conclusion_zh": zh,
        "gates_relaxed": False,
    }


def write_declared_scope(universe: Dict[str, Any]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "L_edge_landscape_diag",
        "family": "edge-landscape-diag",
        "wave": 38,
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "diagnostic_family": True,
        "gates_not_relaxed": True,
        "source_bars": "cached M5 resample as needed; force_fetch=false; live a6cost",
        "RESEARCH_LINE_PAUSE_lifted": True,
        "tracker": "AC-138",
        "core_symbols": CORE,
        "neighbor_symbols_max5": NEIGHBORS,
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "rule_cards": RULE_CARDS,
        "declared_n": universe["declared_n"],
        "gate_line": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "non_oil_primary": True,
            "same_as_section_3_1": True,
        },
        "fold_if_passers": True,
        "family_stop": "plan §6.1; no post-hoc rule/symbol add; no gate relaxation",
        "cell_ids": [b["cell_id"] for b in universe["books"]],
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = universe["books"]
    scope_path = write_declared_scope(universe)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])
    register_wave34_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_atr = float(w19.atr_median(eur_m5))
    print(
        f"WAVE38 L landscape books n={len(books)} valid_syms={universe['valid_symbols']}",
        flush=True,
    )

    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, eur_atr)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} death={row.get('death_tag')} n_is={row.get('n_is')} "
            f"e_is={row.get('e_r_is')} e_oos={row.get('e_r_oos')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped = [r for r in rows if not r.get("scanned")]
    # Champ cards on neighbors without locked runner count as declared; if unscanned due to missing champ, treat as scanned-fail death for landscape completeness when symbol was valid for other rules.
    # Reclassify: for champ_or_locked on neighbors without candidate, mark scanned=True with death=no_champ_on_neighbor so declared_n matching uses scanned+skip carefully.
    for r in rows:
        if (
            not r.get("scanned")
            and r.get("rule") == "champ_failfade"
            and r.get("symbol") not in ("EURUSD", "XAUUSD", "XAGUSD")
        ):
            r["scanned"] = True
            r["death_tag"] = "no_champ_on_neighbor"
            r["fail_reasons"] = r.get("fail_reasons") or ["no_champ_on_neighbor"]
            skipped = [x for x in skipped if x["cell_id"] != r["cell_id"]]
            if r not in scanned:
                scanned.append(r)

    passers = [r for r in scanned if r.get("is_stable_pass")]
    landscape = landscape_conclusion(rows, passers)

    fold_rows: List[Dict[str, Any]] = []
    fold_note = "skipped: zero IS-stable landscape books"
    stable3: List[Dict[str, Any]] = []
    if passers:
        # Exclude pure baseline champ reconfirm on EUR/XAU/XAG from "new" fold slots? Ticket: if landscape has gate-pass lines, fold per §3.1. Champ reconfirm is a control — still counts as line_pass for landscape, but folding only NEW non-baseline passers is cleaner.
        new_passers = [
            r
            for r in passers
            if not (
                r.get("rule") == "champ_failfade"
                and r.get("symbol") in ("EURUSD", "XAUUSD", "XAGUSD")
            )
        ]
        fold_pool = new_passers if new_passers else passers
        stable3 = load_wave33_stable3()
        if len(stable3) < 3:
            fold_note = f"skipped: expected 3 Wave33 stable champions, found {len(stable3)}"
        elif not UPSTREAM_SCAN.is_file():
            fold_note = f"skipped: missing upstream scan {UPSTREAM_SCAN}"
        else:
            scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
            proxy = scan["proxy"]
            proxy_lines = {str(line["symbol"]): line for line in (proxy.get("lines") or [])}
            e5 = float(proxy["e_r_combo_daily_oos"])
            mdd_hard = float(EXPLOSIVE["mdd_hard"])
            daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
            fold_books = build_fold_books(stable3, fold_pool, proxy_lines)
            for bi, book in enumerate(fold_books):
                stress = eval_pack_pair(
                    daily_r,
                    combo=float(book["combo"]),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed_base=RNG_SEED + 50 + 13 * bi,
                )
                seal = calendar_core(
                    proxy,
                    combo=float(book["combo"]),
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed0=RNG_SEED + 700 + 29 * bi,
                )
                both = bool(stress["joint_pass"] and seal["calendar_core_ok"])
                fold_rows.append(
                    {
                        "id": book["id"],
                        "note": book["note"],
                        "combo_e_r": float(book["combo"]),
                        "combo_meta": book["meta"],
                        "oil_mass": 0.0,
                        "stress": stress,
                        "seal": {
                            "calendar_core_ok": seal["calendar_core_ok"],
                            "alt_seed_pass": seal["alt_seed_pass"],
                            "oos_window_pass": seal["oos_window_pass"],
                            "thirds_pass_n": seal["thirds_pass_n"],
                            "thirds_ok": seal["thirds_ok"],
                            "discovery_joint": seal["discovery_joint"],
                            "discovery_c15_p50": seal["discovery_c15_p50"],
                            "discovery_gap": seal["discovery_gap"],
                        },
                        "stress_joint_pass": stress["joint_pass"],
                        "seal_core_pass": seal["calendar_core_ok"],
                        "both_gates_pass": both,
                        "process_layer": "frozen_w30_no_micro",
                    }
                )
            fold_note = "executed: frozen W30; oil_mass=0; gates not relaxed"

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    # success_claim: only NEW passers that are not mere W33 champ reconfirm, with stress∧seal
    new_passers = [
        r
        for r in passers
        if not (
            r.get("rule") == "champ_failfade"
            and r.get("symbol") in ("EURUSD", "XAUUSD", "XAGUSD")
        )
    ]
    success_claim = bool(new_passers) and n_both > 0
    upgrade_shiwan = bool(success_claim)

    best_fold = None
    best_x15: Optional[float] = None
    if fold_rows:
        best_fold = max(
            fold_rows,
            key=lambda r: (
                1 if r["both_gates_pass"] else 0,
                1 if r["stress_joint_pass"] else 0,
                1 if r["seal_core_pass"] else 0,
                float(r["stress"]["cost_x1p5"]["final_p50"]),
            ),
        )
        best_x15 = float(best_fold["stress"]["cost_x1p5"]["final_p50"])

    stop = family_stop(
        declared_n=universe["declared_n"],
        n_scanned=len(scanned),
        n_pass=len(new_passers),
        n_joint=n_joint,
        n_seal=n_seal,
        best_x15=best_x15,
    )

    if success_claim:
        status = "L_EDGE_LANDSCAPE_STRESS_SEAL_PASS"
    elif new_passers and stop.get("FAMILY_EXHAUSTED"):
        status = "L_EDGE_LANDSCAPE_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif new_passers:
        status = "L_EDGE_LANDSCAPE_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "L_EDGE_LANDSCAPE_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "L_EDGE_LANDSCAPE_SCAN_INCOMPLETE"

    distance_zh = landscape["conclusion_zh"]
    if best_x15 is not None:
        distance_zh += f" 最佳×1.5≈{best_x15:.0f}。"

    summary = {
        "tag": "WAVE38_L_EDGE_LANDSCAPE_DIAG_SUMMARY",
        "claim_id": "WAVE38-L-EDGE-LANDSCAPE-DIAG-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "six_digit_claim": False,
        "oil_mass": 0.0,
        "diagnostic_family": True,
        "gates_not_relaxed": True,
        "n_paths_note": N_PATHS_NOTE,
        "search_scope": {
            "experiment": "L_edge_landscape_diag",
            "family": "edge-landscape-diag",
            "n_books_declared": universe["declared_n"],
            "declared_scope_path": str(scope_path),
            "valid_symbols": universe["valid_symbols"],
            "rule_cards": [c["rule"] for c in RULE_CARDS],
            "oil_mass": 0.0,
        },
        "family_stop": stop,
        "landscape": landscape,
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped_runtime": len(skipped),
            "n_pass_including_champ_reconfirm": len(passers),
            "n_pass_new": len(new_passers),
            "passers": passers,
            "new_passers": new_passers,
            "rows": rows,
        },
        "fold": {
            "executed": bool(fold_rows),
            "note": fold_note,
            "stable3_loaded": stable3,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both_gates": n_both,
            "rows": fold_rows,
            "best": best_fold,
        },
        "upstream": {
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §3; Wave38 Family L",
            "tracker": "AC-138",
            "ghi_gap": "docs/research-line-geometric-gap-update-ghi-2026-12-09.md",
            "wave33_deoil_best_x1p5": W33_DEOIL_BEST_X15,
        },
        "cost_overlay": cost_meta,
        "headline": {
            "status": status,
            "success_claim": success_claim,
            "n_scanned": len(scanned),
            "n_pass_new": len(new_passers),
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "best_x15": best_x15,
            "distance_summary_zh": distance_zh,
            "landscape_conclusion_zh": landscape["conclusion_zh"],
        },
        "gates": {
            "line_pass": bool(new_passers),
            "joint_stress_pass": n_joint > 0,
            "seal_core_pass": n_seal > 0,
            "oil_mass_zero": True,
            "success_claim": success_claim,
            "upgrade_shiwan_claim": upgrade_shiwan,
            "gates_relaxed": False,
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "oil_mass": 0.0,
            "no_gate_relaxation": True,
            "no_fabricated_leverage": True,
        },
        "rng_seed": RNG_SEED,
        "eur_m5": eur_info,
    }

    handoff = {
        "handoff_id": "WAVE38-L-EDGE-LANDSCAPE-DIAG-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "success_claim": success_claim,
        "oil_mass": 0.0,
        "family_stop": stop,
        "landscape": landscape,
        "n_scanned": len(scanned),
        "n_pass_new": len(new_passers),
        "passers_new": [
            {
                "cell_id": r["cell_id"],
                "rule": r["rule"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "n_is": r["n_is"],
            }
            for r in new_passers
        ],
        "fold": {
            "executed": bool(fold_rows),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_x15": best_x15,
        },
        "distance_summary_zh": distance_zh,
        "gates": summary["gates"],
        "next_experiment": stop.get("next"),
    }

    cal = {
        "tag": "WAVE38_L_EDGE_LANDSCAPE_DIAG_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "rows": rows,
        "landscape": landscape,
        "fold_rows": fold_rows,
        "family_stop": stop,
        "cost_overlay": cost_meta,
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave38_edge_landscape_diag_summary.json"
    hand_path = OUT_DIR / "wave38_edge_landscape_diag_handoff.json"
    cal_path = OUT_DIR / "wave38_edge_landscape_diag_calibration.json"
    idx_path = OUT_DIR / "wave38_edge_landscape_diag_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE38_L_EDGE_LANDSCAPE_DIAG_INDEX",
            "ts_hk": summary["ts_hk"],
            "files": {
                "declared_scope": str(scope_path),
                "calibration": str(cal_path),
                "summary": str(sum_path),
                "handoff": str(hand_path),
            },
            "sha256": {
                "declared_scope": sha256_file(scope_path),
                "calibration": sha256_file(cal_path),
                "summary": sha256_file(sum_path),
                "handoff": sha256_file(hand_path),
            },
            "status": status,
            "success_claim": success_claim,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "n_scanned": len(scanned),
            "n_pass_new": len(new_passers),
            "ENABLE": False,
            "oil_mass": 0.0,
        },
    )
    print(
        f"WAVE38 L status={status} scanned={len(scanned)} pass_new={len(new_passers)} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} success_claim={success_claim} "
        f"ENABLE=false oil_mass=0",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
