"""
RESEARCH_ONLY — Wave37 Family I mixed-basket residual momentum true-bar scan.

Upstream: D/E/F FAMILY_EXHAUSTED; geometric-gap-update-def; Wave37 (AC-137).
Distinct from E3 pure FX raw xs-mom.

Question: can residual-vs-basket momentum on FX+index+metal mint an
IS-stable daily edge and lift the de-oil fold floor above ~19k?

Family I: basket-resid-mom. Oil mass = 0. Declared 6 books (L×k). No post-hoc add.
No D/E/F or E1–E3 reopen. ENABLE=false. AllowSend=false. Production MDD 8% untouched.
Expectation ≠ guarantee. success_claim only if IS-stable ∧ joint stress ∧ seal.
"""
from __future__ import annotations

import json
import sys
import traceback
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
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    EXPLOSIVE,
    HARD_N_IS,
    IS_RATIO_MIN,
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
    resample_ohlc,
)
from a6research.wave37_basket_resid_mom_strats_v1 import (  # type: ignore  # noqa: E402
    assert_basket_resid_mom_geometry,
    atr_series,
    basket_resid_mom_daily_r,
    bind_wave2_helpers,
    build_aligned_panel,
    calendar_split_means,
)
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3739
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
D1_MINUTES = 1440
D1_MIN_CHILDREN = 48
COST_STRESS_MULT = 1.5

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave37_basket_resid_mom_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

# Mixed basket: FX + indices + metals (non-oil). Open-run verifies cache ∩ a6cost.
SYMBOLS_CANDIDATE: List[str] = [
    "EURUSD",
    "GBPUSD",
    "AUDUSD",
    "USDCHF",
    "USDCAD",
    "EURJPY",
    "US30",
    "USTEC",
    "US500",
    "JP225",
    "XAUUSD",
    "XAGUSD",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# Locked search grid: L∈{5,10,20}; k∈{1,2} → 6 books. No post-hoc add.
SPECS: List[Dict[str, Any]] = [
    {"lookback": L, "top_k": k, "tf": "D1", "hold_days": 1}
    for L in (5, 10, 20)
    for k in (1, 2)
]


def cell_id(spec: Dict[str, Any]) -> str:
    return f"BASKET-RESID-D1-L{int(spec['lookback'])}-K{int(spec['top_k'])}"


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


def cost_keys() -> set[str]:
    import a6cost  # installed by install_a6cost()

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
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(SPECS),  # portfolio books, not per-symbol
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
        "min_symbols_for_k2": 4,
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    if set(valid_symbols) & set(OIL_EXCLUDED):
        raise RuntimeError("oil symbol leaked into Wave37 I scan list")
    if len(valid_symbols) < 4:
        raise RuntimeError(
            f"I needs ≥4 basket names with cache∧cost for k=2; got {len(valid_symbols)}"
        )
    sleeves = {
        "fx": [s for s in valid_symbols if s in {"EURUSD","GBPUSD","AUDUSD","USDCHF","USDCAD","EURJPY"}],
        "index": [s for s in valid_symbols if s in {"US30","USTEC","US500","JP225"}],
        "metal": [s for s in valid_symbols if s in {"XAUUSD","XAGUSD"}],
    }
    if not sleeves['fx'] or not sleeves['index'] or not sleeves['metal']:
        raise RuntimeError(
            f"I requires FX+index+metal sleeves with cost∧cache; got {sleeves}"
        )
    books = []
    for spec in SPECS:
        cid = cell_id(spec)
        books.append(
            {
                "cell_id": cid,
                "family": "basket-resid-mom",
                "runner": "basket_resid_mom_panel",
                "timeframe": "D1",
                "spec": dict(spec),
                "symbols": list(valid_symbols),
                "hypothesis": (
                    f"basket resid-mom D1 L={spec['lookback']} k={spec['top_k']} "
                    f"basket={','.join(valid_symbols)}; IS-stable gate; oil_mass=0"
                ),
            }
        )
    return books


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


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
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
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
    }
    return bars, info


def build_panel_and_costs(
    mb: Any,
    w19: Any,
    valid_symbols: List[str],
) -> Tuple[Dict[str, Any], Dict[str, float], Dict[str, Any]]:
    series: Dict[str, Dict[str, np.ndarray]] = {}
    m5_meta: Dict[str, Any] = {}
    cost_rt: Dict[str, float] = {}
    cost_pins: Dict[str, Any] = {}
    for sym in valid_symbols:
        m5, info = load_m5(mb, sym)
        d1 = resample_ohlc(m5, D1_MINUTES, D1_MIN_CHILDREN)
        if len(d1) < ATR_LEN + 30:
            raise RuntimeError(f"{sym}: D1 too short ({len(d1)})")
        atr = atr_series(d1, ATR_LEN)
        series[sym] = {
            "time": np.asarray(d1["time"], dtype=np.int64),
            "close": np.asarray(d1["close"], dtype=np.float64),
            "atr": atr,
        }
        m5_meta[sym] = {**info, "d1_n": int(len(d1))}
        med, scaled, pin = w19.stress_cost_price(sym)
        # stress_cost_price already returns × COST_STRESS_MULT (1.5) scaled stress.
        cost_rt[sym] = float(scaled)
        cost_pins[sym] = {
            "cost_rt_med": float(med),
            "cost_rt_stress_scaled": float(scaled),
            "pin": pin,
        }
    panel = build_aligned_panel(series, atr_len=ATR_LEN)
    return panel, cost_rt, {"m5": m5_meta, "cost_pins": cost_pins, "panel_n_days": panel["n_days"]}


def run_book(
    panel: Dict[str, Any],
    cost_rt: Dict[str, float],
    book: Dict[str, Any],
    panel_meta: Dict[str, Any],
) -> Dict[str, Any]:
    spec = book["spec"]
    cid = book["cell_id"]
    try:
        pack = basket_resid_mom_daily_r(
            panel,
            lookback=int(spec["lookback"]),
            top_k=int(spec["top_k"]),
            cost_rt_by_symbol=cost_rt,
        )
        split = calendar_split_means(pack["daily_r_net"], is_frac=IS_FRAC)
        n_is = int(split["n_is"])
        n_oos = int(split["n_oos"])
        e_is = float(split["e_r_is"])
        e_oos = float(split["e_r_oos"])
        gate = is_stable_gate(e_is, e_oos, n_is)
        # One portfolio print per UTC day → tpd ≈ 1 on OOS window.
        tpd_oos = 1.0 if n_oos > 0 else 0.0
        span_days = float(panel["n_days"])
        evidence = {
            "hypothesis_id": f"H-W37-I-{cid}-20261209-DRAFT",
            "cell_id": cid,
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": "D1",
            "symbols": book["symbols"],
            "spec": spec,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "n_portfolio_days": pack["n_portfolio_days"],
            "span_days_panel": span_days,
            "is_frac": IS_FRAC,
            "tpd_oos_measured": tpd_oos,
            "accounting": {
                "unit": "portfolio_day_mean_leg_R",
                "risk_unit": f"D1_ATR({ATR_LEN})",
                "hold_days": 1,
                "equal_risk_legs": pack["n_legs"],
                "weight_per_leg": pack["weight_per_leg"],
                "cost": "per_leg stress_rt_scaled / ATR; already ×1.5",
                "n_is_definition": "IS portfolio day count",
            },
            "panel_meta": {
                "n_days": panel["n_days"],
                "n_symbols": panel["n_symbols"],
                "symbols": panel["symbols"],
                "m5": panel_meta.get("m5"),
            },
            "cost_stress_mult": COST_STRESS_MULT,
            "cost_rt_by_symbol": cost_rt,
            "daily_r_summary": {
                "mean_full": float(np.mean(pack["daily_r_net"])) if len(pack["daily_r_net"]) else 0.0,
                "mean_gross_full": float(np.mean(pack["daily_r_gross"]))
                if len(pack["daily_r_gross"])
                else 0.0,
                "mean_cost_r_full": float(np.mean(pack["daily_cost_r"]))
                if len(pack["daily_cost_r"])
                else 0.0,
                "cut": split["cut"],
            },
            "ENABLE": False,
            "AllowSend": False,
            "kind": "COARSE_PANEL_BASKET_RESID_MOM_IS_STABLE_GATE_NOT_SEALED",
            "wave": 37,
            "experiment": "I_basket_resid_mom",
            "oil_mass": 0.0,
        }
        ev_path = LINES_DIR / f"{cid}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "cell_id": cid,
            "family": book["family"],
            "timeframe": "D1",
            "lookback": int(spec["lookback"]),
            "top_k": int(spec["top_k"]),
            "symbols": book["symbols"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "n_portfolio_days": pack["n_portfolio_days"],
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave37_i_basket_resid_mom_panel",
        }
    except Exception as exc:
        return {
            "cell_id": cid,
            "family": book["family"],
            "timeframe": "D1",
            "lookback": int(spec["lookback"]),
            "top_k": int(spec["top_k"]),
            "symbols": book["symbols"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave37_i_basket_resid_mom_panel",
            "traceback": traceback.format_exc()[-1500:],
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
    books: List[Dict[str, Any]] = []
    new_dailies = [new_daily(r) for r in chosen]
    books.append(
        {
            "id": f"basket_resid_mom_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)),
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "daily_ers": new_dailies,
                "scale": "min(e_is,e_oos)*measured_tpd_oos",
            },
            "note": "IS-capped basket-resid-mom passers only",
        }
    )
    slot_vals = base_dailies + new_dailies
    books.append(
        {
            "id": f"stable3_plus_basket_resid_mom_eq{len(chosen)}",
            "combo": float(sum(slot_vals) / len(slot_vals)),
            "meta": {
                "kind": "stable3_plus_basket_resid_mom_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
                "scale": "IS-cap daily equal slot",
            },
            "note": "Wave33 stable3 IS-cap plus basket-resid-mom passers; oil mass 0",
        }
    )
    return books


def disclosure_nonpassers(rows: List[Dict[str, Any]], limit: int = 6) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        if int(row.get("n_is") or 0) < HARD_N_IS:
            continue
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        if e_is <= 0 or e_oos <= 0:
            continue
        is_ratio = float(row.get("is_ratio") or 0.0)
        oos_keep = float(row.get("oos_keep") or 0.0)
        score = min(e_is / E_IS_FLOOR, is_ratio / IS_RATIO_MIN, oos_keep / OOS_KEEP_MIN)
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "lookback": row.get("lookback"),
                "top_k": row.get("top_k"),
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "fail_reasons": row.get("fail_reasons"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def family_stop(
    *,
    declared_n: int,
    n_scanned: int,
    n_pass: int,
    n_joint: int,
    n_seal: int,
    best_x15: Optional[float],
) -> Dict[str, Any]:
    """§6.1 single-family stop. §6.2 pause if G+H+I consecutive exhaust (caller confirms G/H)."""
    if n_scanned < declared_n:
        return {
            "FAMILY_EXHAUSTED": False,
            "RESEARCH_LINE_PAUSE": False,
            "reasons": ["scan_incomplete"],
            "next": "finish_declared_scope",
            "forbid_post_hoc_grid_expand": True,
            "forbid_post_hoc_def_e1e2e3_grid_expand": True,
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

    # Wave37: I is third family; if I exhausts after G/H exhaust → RESEARCH_LINE_PAUSE
    research_pause = bool(exhausted)
    next_step = (
        "RESEARCH_LINE_PAUSE_write_geometric_gap_update_ghi"
        if research_pause
        else "review_passers_before_next_family"
    )
    return {
        "FAMILY_EXHAUSTED": exhausted,
        "RESEARCH_LINE_PAUSE": research_pause,
        "reasons": why
        + (
            ["consecutive_3_families_exhausted_g_h_i"]
            if research_pause
            else []
        ),
        "w33_deoil_best_x15": W33_DEOIL_BEST_X15,
        "best_x15": best_x15,
        "n_seal": n_seal,
        "next": next_step,
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_def_e1e2e3_grid_expand": True,
    }


def write_declared_scope(universe: Dict[str, Any], books: List[Dict[str, Any]]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "I_basket_resid_mom",
        "family": "basket-resid-mom",
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "source_bars": "cached M5 resample D1; force_fetch=false",
        "upstream_wave37": {
            "g": "G_PULLBACK_TREND (scan before I)",
            "h": "H_RANGE_MEANREV_HTF (scan before I)",
            "tracker": "AC-137",
            "geometric_gap_def": "docs/research-line-geometric-gap-update-def-2026-12-09.md",
            "not_e3_raw_fx_xs_mom": True,
        },
        "symbols_candidate_mixed_basket": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "locked_constants_not_searched": {
            "atr_len": ATR_LEN,
            "hold_days": 1,
            "is_frac": IS_FRAC,
            "cost_stress_mult": COST_STRESS_MULT,
            "equal_risk": True,
            "weight": "1/(2k) per leg",
            "risk_unit": "D1_ATR(14)",
        },
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "n_specs": len(SPECS),
        "gate_line": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "n_is_definition": "IS portfolio day count",
            "non_oil_primary": True,
        },
        "fold": {
            "rank": "min(e_is,e_oos) then n_is; top 3",
            "plus_w33_stable3": True,
            "process_frozen_w30": {
                "deg": PACK_DEG,
                "tap": PACK_TAP,
                "floor": PACK_FLOOR,
                "risk": PACK_RISK,
                "scale": PACK_SCALE,
                "vol_shrink": PACK_VS,
            },
            "oil_mass": 0.0,
            "no_process_micro_search": True,
        },
        "success_claim_requires": [
            "line_pass",
            "joint_stress_pass",
            "seal_core_pass",
            "oil_mass=0",
        ],
        "family_stop": "plan §6.1; no post-hoc L/k/symbol add; no E1/E2 reopen",
        "cell_ids": [b["cell_id"] for b in books],
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    assert_basket_resid_mom_geometry()
    if len(SPECS) != 6:
        raise RuntimeError(f"E3 locked grid must be 6 specs, got {len(SPECS)}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])
    if len(books) != universe["declared_n"]:
        raise RuntimeError("book count != declared_n")
    scope_path = write_declared_scope(universe, books)

    scope = {
        "experiment": "I_basket_resid_mom",
        "family": "basket-resid-mom",
        "not_families": [
            "atr-band-meanrev",
            "session-orb-continuation",
            "oil-tilt",
            "donchian-trend-htf",
            "atr-expansion-breakout",
        ],
        "timeframes": ["D1"],
        "source_bars": "cached M5 resample D1; force_fetch=false",
        "symbols_valid": list(universe["valid_symbols"]),
        "symbols_skipped": universe["skipped_symbols"],
        "oil_excluded": list(OIL_EXCLUDED),
        "specs": SPECS,
        "n_books_declared": universe["declared_n"],
        "declared_scope_path": str(scope_path),
        "locked_constants_not_searched": {
            "atr_len": ATR_LEN,
            "hold_days": 1,
            "is_frac": IS_FRAC,
            "cost_stress_mult": COST_STRESS_MULT,
            "equal_risk": True,
            "risk_unit": "D1_ATR(14)",
        },
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "n_is_definition": "IS portfolio day count",
        },
        "oil_mass": 0.0,
        "oil_tilt_scale_search": False,
        "process_micro_search": False,
        "fold_only_if_gate_pass": True,
        "fold_rank": "min(e_is,e_oos) then n_is; top 3",
        "forbid_post_hoc_e1_e2_grid_expand": True,
    }

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    w2 = mods["wave2_coarse_bt_v1"]
    bind_wave2_helpers(w2)
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    print(
        f"WAVE37 I basket-resid-mom building panel symbols={universe['valid_symbols']} "
        f"skipped={universe['skipped_symbols']}",
        flush=True,
    )
    panel, cost_rt, panel_meta = build_panel_and_costs(mb, w19, universe["valid_symbols"])
    print(
        f"  panel_days={panel['n_days']} symbols={panel['symbols']} "
        f"cost_rt={ {k: round(v, 8) for k, v in cost_rt.items()} }",
        flush=True,
    )

    print(f"WAVE37 I basket-resid-mom books n={len(books)}", flush=True)
    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(panel, cost_rt, book, panel_meta)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped = [r for r in rows if not r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_nonpassers(scanned)

    fold_rows: List[Dict[str, Any]] = []
    fold_note = "skipped: zero IS-stable new books"
    stable3: List[Dict[str, Any]] = []
    if passers:
        stable3 = load_wave33_stable3()
        if len(stable3) < 3:
            fold_note = (
                f"skipped: expected 3 Wave33 stable champions, found {len(stable3)}"
            )
        elif not UPSTREAM_SCAN.is_file():
            fold_note = f"skipped: missing upstream scan {UPSTREAM_SCAN}"
        else:
            scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
            proxy = scan["proxy"]
            proxy_lines = {str(line["symbol"]): line for line in (proxy.get("lines") or [])}
            e5 = float(proxy["e_r_combo_daily_oos"])
            mdd_hard = float(EXPLOSIVE["mdd_hard"])
            daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
            fold_books = build_fold_books(stable3, passers, proxy_lines)
            print(f"WAVE37 I fold books n={len(fold_books)}", flush=True)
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
            fold_note = "executed: frozen W30 process; oil_mass=0; no scale micro-search"

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    success_claim = bool(passers) and n_both > 0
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
        n_pass=len(passers),
        n_joint=n_joint,
        n_seal=n_seal,
        best_x15=best_x15,
    )

    if success_claim:
        status = "I_BASKET_RESID_MOM_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif passers:
        status = "I_BASKET_RESID_MOM_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "I_BASKET_RESID_MOM_SCAN_ZERO"

    if passers and best_fold is not None:
        distance_zh = (
            f"basket-resid-mom 穩態新書 {len(passers)}／{len(scanned)}。"
            f"摺入聯合={n_joint} 密封={n_seal} 雙過={n_both}。"
            f"最佳×1.5≈{best_x15:.0f}。"
            + (
                "三閘同時過 → success_claim。"
                if success_claim
                else "未同時過閘 → success_claim=false。唔報十萬。"
            )
        )
    else:
        distance_zh = (
            f"宣告範圍掃完：已掃 {len(scanned)}／宣告 {universe['declared_n']}；"
            f"跑時跳過 {len(skipped)}；IS 穩態新書=0。"
            "冇穩態 passer，所以冇摺入、冇聯合抗壓、冇日曆密封。"
            "success_claim=false。唔報十萬。唔造槓桿數字。"
        )
        if stop.get("RESEARCH_LINE_PAUSE"):
            distance_zh += (
                " 前三實驗（E1 Donchian HTF／E2 ATR-expansion／E3 xs-mom-fx）"
                "連續 G/H/I 族停 → RESEARCH_LINE_PAUSE。寫幾何缺口更新；唔造假槓桿。"
            )

    first_three = {
        "E1_donchian_htf": {
            "status": "E1_DONCHIAN_HTF_FAMILY_EXHAUSTED_ZERO",
            "declared_n": 105,
            "n_scanned": 105,
            "n_pass": 0,
            "FAMILY_EXHAUSTED": True,
        },
        "E2_atr_expansion": {
            "status": "E2_ATR_EXPANSION_FAMILY_EXHAUSTED_ZERO",
            "declared_n": 336,
            "n_scanned": 336,
            "n_pass": 0,
            "FAMILY_EXHAUSTED": True,
        },
        "I_basket_resid_mom": {
            "status": status,
            "declared_n": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
        },
        "RESEARCH_LINE_PAUSE": stop.get("RESEARCH_LINE_PAUSE"),
        "suggested_next_family": stop.get("suggested_next_family_if_resume"),
        "note_zh": (
            "藍圖前三實驗完結：三族皆 FAMILY_EXHAUSTED（IS穩=0）；"
            "去油穩態地板未抬；觸發 RESEARCH_LINE_PAUSE。"
            "Wave37 G/H/I 連續耗盡；寫幾何缺口更新；需用戶／協調員新票先恢復。"
            if stop.get("RESEARCH_LINE_PAUSE")
            else "前三實驗未齊耗盡或仍有過閘線。"
        ),
    }

    summary = {
        "tag": "WAVE37_I_BASKET_RESID_MOM_SUMMARY",
        "claim_id": "WAVE37-I-BASKET-RESID-MOM-V1",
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
        "n_paths_note": N_PATHS_NOTE,
        "search_scope": scope,
        "family_stop": stop,
        "panel_meta": {
            "n_days": panel["n_days"],
            "symbols": panel["symbols"],
            "cost_rt": cost_rt,
            "m5": panel_meta.get("m5"),
        },
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
            "reason_tag_counts": tag_counts,
            "passers": passers,
            "closest_nonpassers_not_admitted": closest,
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
        "first_three_experiments": first_three,
        "upstream": {
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §3; Wave37 Family I",
            "e1": first_three["E1_donchian_htf"],
            "e2": first_three["E2_atr_expansion"],
            "wave33": {
                "status": "IS_STABLE_LINES_FOLD_FAIL",
                "deoil_best_x1p5": W33_DEOIL_BEST_X15,
            },
            "wave34": {
                "status": "STABLE_FAMILY_FOLD_FAIL",
                "fold_best_x1p5": 16200,
            },
        },
        "cost_overlay": cost_meta,
        "headline": {
            "status": status,
            "success_claim": success_claim,
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "n_skipped": len(skipped),
            "fold_executed": bool(fold_rows),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "FAMILY_EXHAUSTED": stop.get("FAMILY_EXHAUSTED"),
            "RESEARCH_LINE_PAUSE": stop.get("RESEARCH_LINE_PAUSE"),
            "best_x15": best_x15,
            "distance_summary_zh": distance_zh,
        },
        "gates": {
            "line_pass": bool(passers),
            "joint_stress_pass": n_joint > 0,
            "seal_core_pass": n_seal > 0,
            "oil_mass_zero": True,
            "success_claim": success_claim,
            "upgrade_shiwan_claim": upgrade_shiwan,
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "oil_mass": 0.0,
            "no_oil_tilt_or_scale_search": True,
            "no_fabricated_leverage": True,
            "no_shiwan_without_line_stress_and_seal": True,
            "no_post_hoc_e1_e2_grid_expand": True,
        },
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE37-I-BASKET-RESID-MOM-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "oil_mass": 0.0,
        "search_scope": scope,
        "family_stop": stop,
        "n_scanned": len(scanned),
        "n_pass": len(passers),
        "n_skipped": len(skipped),
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "n_is": r["n_is"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
            }
            for r in passers
        ],
        "closest_nonpassers_not_admitted": closest,
        "fold": {
            "executed": bool(fold_rows),
            "note": fold_note,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_id": None if best_fold is None else best_fold["id"],
            "best_x15": best_x15,
        },
        "first_three_experiments": first_three,
        "distance_summary_zh": distance_zh,
        "gates": summary["gates"],
        "next_experiment": stop.get("next"),
        "suggested_next_family": stop.get("suggested_next_family_if_resume"),
    }

    cal = {
        "tag": "WAVE37_I_BASKET_RESID_MOM_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "search_scope": scope,
        "panel_meta": summary["panel_meta"],
        "pack_process_frozen": {
            "deg": PACK_DEG,
            "tap": PACK_TAP,
            "floor": PACK_FLOOR,
            "risk": PACK_RISK,
            "scale": PACK_SCALE,
            "vol_shrink": PACK_VS,
            "micro_search": False,
        },
        "rows": rows,
        "closest_nonpassers_not_admitted": closest,
        "fold_rows": fold_rows,
        "cost_overlay": cost_meta,
        "family_stop": stop,
        "first_three_experiments": first_three,
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave37_basket_resid_mom_summary.json"
    hand_path = OUT_DIR / "wave37_basket_resid_mom_handoff.json"
    cal_path = OUT_DIR / "wave37_basket_resid_mom_calibration.json"
    idx_path = OUT_DIR / "wave37_basket_resid_mom_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE37_I_BASKET_RESID_MOM_INDEX",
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
            "RESEARCH_LINE_PAUSE": stop.get("RESEARCH_LINE_PAUSE"),
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "ENABLE": False,
            "oil_mass": 0.0,
        },
    )
    print(
        f"WAVE37 I status={status} scanned={len(scanned)} pass={len(passers)} "
        f"skipped={len(skipped)} joint={n_joint} seal={n_seal} both={n_both} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"RESEARCH_LINE_PAUSE={stop.get('RESEARCH_LINE_PAUSE')} "
        f"success_claim={success_claim} ENABLE=false oil_mass=0",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
