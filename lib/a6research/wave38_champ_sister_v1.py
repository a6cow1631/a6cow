"""
RESEARCH_ONLY — Wave38 Family J champ-sister (W33 stable3 neighborhood).

Upstream: GHI FAMILY_EXHAUSTED; geometric-gap-update-ghi; Wave38 pivot (AC-138).

Around W33 EUR/XAU/XAG: same-market one-knob neighbors + a few strongly-related
FX transplants. Lock neighborhood before any result. Oil mass=0.
After IS-stable passers: correlation matrix vs W33 three; prefer low |corr|.

ENABLE=false. AllowSend=false. success_claim only if line∧stress∧seal.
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
from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore  # noqa: E402
    moment_matched_daily_r,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3838
TOP_FOLD = 3
W33_DEOIL_BEST_X15 = 18900.0
IS_FRAC = 2.0 / 3.0
CORR_SOFT_MAX = 0.55

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave38_champ_sister_2026_12_09"
LINES_DIR = OUT_DIR / "lines"
W33_LINES = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09" / "lines"

# Locked baselines (W33 product stable3).
EUR_BASE = {
    "k_beyond_atr": 0.5,
    "time_stop_bars": 72,
    "stop_scale": 1.25,
    "rr_take_over_stop": 2.0,
    "atr_floor_frac": 0.5,
    "atr_len": 14,
}
XAU_BASE = {
    "k_beyond_atr": 0.0,
    "time_stop_bars": 72,
    "stop_scale": 1.0,
    "rr_take_over_stop": 2.5,
    "atr_floor_frac": None,
    "atr_len": 14,
}
XAG_BASE = {
    "k_beyond_atr": 0.0,
    "time_stop_bars": 72,
    "rr_overlay": 2.5,
    "atr_len": 14,
}

OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]
RELATED_FX = ["GBPUSD"]  # strong EUR correlate; existing FLNA FAILFADE candidate


def _k_tag(k: float) -> str:
    return f"{k:.2f}".replace(".", "p")


def _ss_tag(ss: float) -> str:
    return f"{ss:.2f}".replace(".", "p")


def _rr_tag(rr: float) -> str:
    return f"{rr:.3f}".replace(".", "p")


def _af_tag(af: Any) -> str:
    if af is None:
        return "AFNA"
    return f"AF{float(af):.2f}".replace(".", "p")


def eur_cell(knobs: Dict[str, Any]) -> str:
    return (
        f"EURUSD-K{_k_tag(float(knobs['k_beyond_atr']))}"
        f"-TS{int(knobs['time_stop_bars'])}"
        f"-SS{_ss_tag(float(knobs['stop_scale']))}"
        f"-RR{_rr_tag(float(knobs['rr_take_over_stop']))}"
        f"-{_af_tag(knobs.get('atr_floor_frac'))}"
    )


def xau_cell(knobs: Dict[str, Any]) -> str:
    return (
        f"XAUUSD-K{_k_tag(float(knobs['k_beyond_atr']))}"
        f"-TS{int(knobs['time_stop_bars'])}"
        f"-SS{_ss_tag(float(knobs['stop_scale']))}"
        f"-RR{_rr_tag(float(knobs['rr_take_over_stop']))}"
        f"-{_af_tag(knobs.get('atr_floor_frac'))}"
    )


def xag_cell(params: Dict[str, Any]) -> str:
    return (
        f"XAGUSD-SISTER-K{_k_tag(float(params['k_beyond_atr']))}"
        f"-TS{int(params['time_stop_bars'])}"
        f"-RR{_rr_tag(float(params['rr_overlay']))}"
    )


def gbp_cell(params: Dict[str, Any]) -> str:
    return (
        f"GBPUSD-FLNA-SISTER-K{_k_tag(float(params['k_beyond_atr']))}"
        f"-TS{int(params['time_stop_bars'])}"
    )


def one_knob_neighbors(base: Dict[str, Any], axis_values: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
    """Single-axis deltas only (exclude exact baseline). Locked neighborhood."""
    out: List[Dict[str, Any]] = []
    for axis, values in axis_values.items():
        for val in values:
            if base.get(axis) == val:
                continue
            kn = deepcopy(base)
            kn[axis] = val
            out.append(kn)
    return out


def build_declared_books() -> List[Dict[str, Any]]:
    books: List[Dict[str, Any]] = []
    # EUR same-market one-knob sisters
    for kn in one_knob_neighbors(
        EUR_BASE,
        {
            "k_beyond_atr": [0.25, 0.75],
            "time_stop_bars": [48, 96],
            "stop_scale": [1.00, 1.50],
            "rr_take_over_stop": [1.5, 2.5],
        },
    ):
        books.append(
            {
                "symbol": "EURUSD",
                "cell_id": eur_cell(kn),
                "family": "champ-sister",
                "runner": "wave15_champion_knob_mutate",
                "kind": "same_market_knob",
                "anchor": "EURUSD",
                "knobs": kn,
                "hypothesis": f"EURUSD champ sister knobs {kn}; oil_mass=0",
            }
        )
    # XAU same-market
    for kn in one_knob_neighbors(
        XAU_BASE,
        {
            "k_beyond_atr": [0.15, 0.30],
            "time_stop_bars": [48, 96],
            "stop_scale": [0.75, 1.25],
            "rr_take_over_stop": [2.0, 3.0],
        },
    ):
        books.append(
            {
                "symbol": "XAUUSD",
                "cell_id": xau_cell(kn),
                "family": "champ-sister",
                "runner": "wave15_champion_knob_mutate",
                "kind": "same_market_knob",
                "anchor": "XAUUSD",
                "knobs": kn,
                "hypothesis": f"XAUUSD champ sister knobs {kn}; oil_mass=0",
            }
        )
    # XAG same-market
    for kn in one_knob_neighbors(
        XAG_BASE,
        {
            "k_beyond_atr": [0.15, 0.30],
            "time_stop_bars": [48, 96],
            "rr_overlay": [2.0, 3.0],
        },
    ):
        books.append(
            {
                "symbol": "XAGUSD",
                "cell_id": xag_cell(kn),
                "family": "champ-sister",
                "runner": "xag_active_candidate_mutate",
                "kind": "same_market_knob",
                "anchor": "XAGUSD",
                "knobs": kn,
                "hypothesis": f"XAGUSD UKFIX sister knobs {kn}; oil_mass=0",
            }
        )
    # Related FX: GBPUSD FLNA with EUR-style small neighborhood
    gbp_base = {"k_beyond_atr": 0.5, "time_stop_bars": 72, "atr_len": 14}
    for kn in one_knob_neighbors(
        gbp_base,
        {
            "k_beyond_atr": [0.25, 0.75],
            "time_stop_bars": [48, 96],
        },
    ):
        books.append(
            {
                "symbol": "GBPUSD",
                "cell_id": gbp_cell(kn),
                "family": "champ-sister",
                "runner": "gbp_flna_mutate",
                "kind": "related_market_transplant",
                "anchor": "EURUSD",
                "knobs": kn,
                "hypothesis": f"GBPUSD FLNA EUR-neighbor knobs {kn}; oil_mass=0",
            }
        )
    return books


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir())


def cost_keys() -> set[str]:
    import a6cost

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


def resolve_books() -> Dict[str, Any]:
    keys = cost_keys()
    declared = build_declared_books()
    valid: List[Dict[str, Any]] = []
    skipped: List[Dict[str, str]] = []
    for book in declared:
        sym = book["symbol"]
        if sym in OIL_EXCLUDED:
            skipped.append({"cell_id": book["cell_id"], "reason": "oil_excluded"})
            continue
        cache_ok = has_m5_cache(sym)
        cost_ok = sym in keys
        if cache_ok and cost_ok:
            valid.append(book)
        else:
            reasons = []
            if not cache_ok:
                reasons.append("no_m5_cache")
            if not cost_ok:
                reasons.append("no_a6cost_key")
            skipped.append({"cell_id": book["cell_id"], "reason": "+".join(reasons)})
    return {
        "books": valid,
        "skipped_books": skipped,
        "declared_n": len(valid),
        "declared_prefilter_n": len(declared),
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
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
    }
    return bars, info


def daily_r_from_trade_rs(bars: np.ndarray, trade_rs: List[Any]) -> Dict[int, float]:
    """Sum net stress R by UTC day."""
    by_day: Dict[int, float] = {}
    for t in trade_rs or []:
        i = int(getattr(t, "entry_i", t.get("entry_i") if isinstance(t, dict) else -1))
        if i < 0 or i >= len(bars):
            continue
        day = int(bars["time"][i]) // 86400
        r = float(getattr(t, "r_net_stress", t.get("r_net_stress") if isinstance(t, dict) else 0.0))
        by_day[day] = by_day.get(day, 0.0) + r
    return by_day


def corr_series(a: Dict[int, float], b: Dict[int, float]) -> Optional[float]:
    keys = sorted(set(a) & set(b))
    if len(keys) < 30:
        return None
    va = np.asarray([a[k] for k in keys], dtype=np.float64)
    vb = np.asarray([b[k] for k in keys], dtype=np.float64)
    if float(np.std(va)) < 1e-12 or float(np.std(vb)) < 1e-12:
        return None
    return float(np.corrcoef(va, vb)[0, 1])


def find_gbp_flna_hid(w19: Any) -> str:
    for hid, cand in w19.ACTIVE_CANDIDATES.items():
        if cand.get("symbol_key") == "GBPUSD" and cand.get("runner") == "flna_thick_cost_floor":
            return str(hid)
    raise KeyError("GBPUSD FLNA ACTIVE_CANDIDATES missing")


def run_eur_xau_sister(
    w19: Any, bars: np.ndarray, symbol: str, knobs: Dict[str, Any], cell: str, eur_atr: float
) -> Tuple[Any, Dict[str, Any]]:
    champ = None
    for row in w19.CHAMPION_LINES:
        if row["symbol_key"] == symbol:
            champ = row
            break
    if champ is None:
        raise KeyError(f"no CHAMPION_LINES for {symbol}")
    orig_knobs = deepcopy(champ["knobs"])
    orig_cid = champ["cell_id"]
    champ["knobs"].clear()
    champ["knobs"].update(knobs)
    champ["cell_id"] = cell
    try:
        lr = w19.run_champion_line(
            bars, symbol_key=symbol, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        meta = {
            "method": "run_champion_line_knob_mutate",
            "wave15_cell_id": (lr.verdict or {}).get("wave15_cell_id"),
            "n_trades_full": len(lr.trade_rs or []),
        }
        return lr, meta
    finally:
        champ["knobs"].clear()
        champ["knobs"].update(orig_knobs)
        champ["cell_id"] = orig_cid


def run_xag_sister(
    w19: Any, bars: np.ndarray, knobs: Dict[str, Any], eur_atr: float
) -> Tuple[Any, Dict[str, Any]]:
    hid = LOCKED5_HIDS["XAGUSD"]
    cand = w19.ACTIVE_CANDIDATES[hid]
    orig = deepcopy(cand["params"])
    cand["params"]["k_beyond_atr"] = float(knobs["k_beyond_atr"])
    cand["params"]["time_stop_bars"] = int(knobs["time_stop_bars"])
    cand["params"]["rr_overlay"] = float(knobs["rr_overlay"])
    try:
        res = w19.run_simple_wf(
            bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        meta = {"method": "xag_active_candidate_mutate", "hid": hid}
        return res, meta
    finally:
        cand["params"].clear()
        cand["params"].update(orig)


def run_gbp_sister(
    w19: Any, bars: np.ndarray, knobs: Dict[str, Any], eur_atr: float
) -> Tuple[Any, Dict[str, Any]]:
    hid = find_gbp_flna_hid(w19)
    cand = w19.ACTIVE_CANDIDATES[hid]
    orig = deepcopy(cand["params"])
    cand["params"]["k_beyond_atr"] = float(knobs["k_beyond_atr"])
    cand["params"]["time_stop_bars"] = int(knobs["time_stop_bars"])
    try:
        res = w19.run_simple_wf(
            bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        meta = {"method": "gbp_flna_mutate", "hid": hid}
        return res, meta
    finally:
        cand["params"].clear()
        cand["params"].update(orig)


def result_metrics(obj: Any) -> Tuple[int, int, float, float, List[Any], np.ndarray]:
    """Normalize champion LineResult vs WfResult."""
    if hasattr(obj, "trade_rs") and hasattr(obj, "n_is"):
        n_is = int(obj.n_is)
        n_oos = int(obj.n_oos)
        e_is = float(obj.e_r_is)
        e_oos = float(obj.e_r_oos)
        return n_is, n_oos, e_is, e_oos, list(obj.trade_rs or []), None  # type: ignore
    # WfResult
    n_is = int(obj.is_fold.n_trades)
    n_oos = int(obj.oos_fold.n_trades)
    e_is = float(obj.is_fold.metrics.e_r_net_stress or 0.0)
    e_oos = float(obj.oos_fold.metrics.e_r_net_stress or 0.0)
    return n_is, n_oos, e_is, e_oos, [], None


def run_book(w19: Any, mb: Any, book: Dict[str, Any], eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    knobs = book["knobs"]
    try:
        bars, info = load_m5(mb, sym)
        daily: Dict[int, float] = {}
        if book["runner"] == "wave15_champion_knob_mutate":
            lr, meta = run_eur_xau_sister(w19, bars, sym, knobs, book["cell_id"], eur_atr)
            n_is, n_oos, e_is, e_oos, trade_rs, _ = result_metrics(lr)
            daily = daily_r_from_trade_rs(bars, trade_rs)
        elif book["runner"] == "xag_active_candidate_mutate":
            res, meta = run_xag_sister(w19, bars, knobs, eur_atr)
            n_is, n_oos, e_is, e_oos, _, _ = result_metrics(res)
            # rebuild trade stream for corr
            params = deepcopy(res.params_used)
            runner = w19.RUNNERS[w19.ACTIVE_CANDIDATES[LOCKED5_HIDS["XAGUSD"]]["runner"]]
            raw = runner(bars, params)
            pin = params.get("_wave19_cost_pin") or {}
            cost_stress = float(pin.get("cost_rt_stress_scaled") or 0.0)
            fake = []
            for t in raw:
                stop = float(t.stop_distance) if float(t.stop_distance) > 0 else 1e-12
                r_gross = float(t.side) * (float(t.exit_px) - float(t.entry_px)) / stop
                r_net = r_gross - (cost_stress / stop)

                class _T:
                    pass

                tt = _T()
                tt.entry_i = int(t.entry_i)
                tt.r_net_stress = float(r_net)
                fake.append(tt)
            daily = daily_r_from_trade_rs(bars, fake)
        elif book["runner"] == "gbp_flna_mutate":
            res, meta = run_gbp_sister(w19, bars, knobs, eur_atr)
            n_is, n_oos, e_is, e_oos, _, _ = result_metrics(res)
            daily = {}
        else:
            raise RuntimeError(f"unknown runner {book['runner']}")
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        evidence = {
            "hypothesis_id": f"H-W38-J-{book['cell_id']}-20261209-DRAFT",
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "kind": book["kind"],
            "anchor": book["anchor"],
            "knobs": knobs,
            "meta": meta,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "m5": info,
            "cost_stress_mult": 1.5,
            "ENABLE": False,
            "AllowSend": False,
            "kind_evidence": "COARSE_WF_CHAMP_SISTER_IS_STABLE_GATE_NOT_SEALED",
            "wave": 38,
            "experiment": "J_champ_sister",
            "oil_mass": 0.0,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "kind": book["kind"],
            "anchor": book["anchor"],
            "knobs": knobs,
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
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "daily_r": {str(k): v for k, v in daily.items()},
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "source": "wave38_champ_sister_wf",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "kind": book["kind"],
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
            "source": "wave38_champ_sister_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def load_wave33_stable3_daily(w19: Any, mb: Any, eur_atr: float) -> Dict[str, Dict[int, float]]:
    out: Dict[str, Dict[int, float]] = {}
    for sym in ("EURUSD", "XAUUSD"):
        bars, _ = load_m5(mb, sym)
        lr = w19.run_champion_line(
            bars, symbol_key=sym, eur_atr_med=eur_atr, cost_stress_mult=1.5
        )
        out[sym] = daily_r_from_trade_rs(bars, lr.trade_rs or [])
    # XAG
    bars, _ = load_m5(mb, "XAGUSD")
    hid = LOCKED5_HIDS["XAGUSD"]
    res = w19.run_simple_wf(bars, hypothesis_id=hid, eur_atr_med=eur_atr, cost_stress_mult=1.5)
    params = deepcopy(res.params_used)
    runner = w19.RUNNERS[w19.ACTIVE_CANDIDATES[hid]["runner"]]
    raw = runner(bars, params)
    pin = params.get("_wave19_cost_pin") or {}
    cost_stress = float(pin.get("cost_rt_stress_scaled") or 0.0)
    fake = []
    for t in raw:

        class _T:
            pass

        stop = float(t.stop_distance) if float(t.stop_distance) > 0 else 1e-12
        r_gross = float(t.side) * (float(t.exit_px) - float(t.entry_px)) / stop
        tt = _T()
        tt.entry_i = int(t.entry_i)
        tt.r_net_stress = float(r_gross - cost_stress / stop)
        fake.append(tt)
    out["XAGUSD"] = daily_r_from_trade_rs(bars, fake)
    return out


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


def attach_correlations(
    passers: List[Dict[str, Any]], stable_daily: Dict[str, Dict[int, float]]
) -> List[Dict[str, Any]]:
    enriched = []
    for row in passers:
        daily = {int(k): float(v) for k, v in (row.get("daily_r") or {}).items()}
        corrs = {}
        abs_vals = []
        for sym, base in stable_daily.items():
            c = corr_series(daily, base) if daily else None
            corrs[sym] = c
            if c is not None:
                abs_vals.append(abs(c))
        max_abs = max(abs_vals) if abs_vals else None
        row2 = dict(row)
        row2["corr_vs_w33"] = corrs
        row2["max_abs_corr_vs_w33"] = max_abs
        row2["low_corr_vs_w33"] = bool(max_abs is not None and max_abs < CORR_SOFT_MAX)
        # drop bulky daily from fold selection copies later
        enriched.append(row2)
    return enriched


def fold_rank_key(row: Dict[str, Any]) -> Tuple[float, float, int]:
    # Prefer low corr, then min(e_is,e_oos), then n_is
    max_abs = row.get("max_abs_corr_vs_w33")
    corr_score = -(max_abs if max_abs is not None else 1.0)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    return (corr_score, min(e_is, e_oos), int(row.get("n_is") or 0))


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
            "id": f"champ_sister_passers_eq{len(chosen)}",
            "combo": float(sum(new_dailies) / len(new_dailies)) if new_dailies else 0.0,
            "meta": {
                "kind": "new_passers_only_iscap_daily",
                "oil_mass": 0.0,
                "cells": [r["cell_id"] for r in chosen],
                "corr": [r.get("max_abs_corr_vs_w33") for r in chosen],
                "daily_ers": new_dailies,
            },
            "note": "IS-capped champ-sister passers only (low-corr ranked)",
        }
    )
    slot_vals = base_dailies + new_dailies
    books.append(
        {
            "id": f"stable3_plus_champ_sister_eq{len(chosen)}",
            "combo": float(sum(slot_vals) / len(slot_vals)),
            "meta": {
                "kind": "stable3_plus_champ_sister_iscap_daily",
                "oil_mass": 0.0,
                "stable_symbols": [r["symbol"] for r in stable3],
                "stable_daily_ers": base_dailies,
                "cells": [r["cell_id"] for r in chosen],
                "new_daily_ers": new_dailies,
                "corr": [r.get("max_abs_corr_vs_w33") for r in chosen],
            },
            "note": "Wave33 stable3 IS-cap plus champ-sister passers; oil mass 0",
        }
    )
    return books


def disclosure_nonpassers(rows: List[Dict[str, Any]], limit: int = 8) -> List[Dict[str, Any]]:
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
                "symbol": row["symbol"],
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
        "next": "open_K_slow_trend_w1" if exhausted else "review_passers_before_next_family",
        "forbid_post_hoc_grid_expand": True,
        "forbid_post_hoc_ghi_grid_expand": True,
    }


def write_declared_scope(universe: Dict[str, Any]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "experiment": "J_champ_sister",
        "family": "champ-sister",
        "wave": 38,
        "ts_hk_declared": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_ne_guarantee": True,
        "source_bars": "cached M5; force_fetch=false; live a6cost",
        "RESEARCH_LINE_PAUSE_lifted": True,
        "upstream_pause_context": {
            "g": "G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO",
            "h": "H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO",
            "i": "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO",
            "geometric_gap": "docs/research-line-geometric-gap-update-ghi-2026-12-09.md",
            "tracker": "AC-138",
        },
        "anchors_w33_stable3": ["EURUSD", "XAUUSD", "XAGUSD"],
        "related_fx": RELATED_FX,
        "oil_excluded": OIL_EXCLUDED,
        "neighborhood_rule": "one_knob_delta_only; no full cartesian; no post-hoc add",
        "baselines": {"EURUSD": EUR_BASE, "XAUUSD": XAU_BASE, "XAGUSD": XAG_BASE},
        "corr_soft_max_for_fold_rank": CORR_SOFT_MAX,
        "books": [
            {
                "cell_id": b["cell_id"],
                "symbol": b["symbol"],
                "kind": b["kind"],
                "anchor": b["anchor"],
                "knobs": b["knobs"],
            }
            for b in universe["books"]
        ],
        "skipped_books": universe["skipped_books"],
        "declared_n": universe["declared_n"],
        "declared_prefilter_n": universe["declared_prefilter_n"],
        "gate_line": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "non_oil_primary": True,
        },
        "fold": {
            "rank": "low max|corr| vs W33 then min(e_is,e_oos) then n_is; top 3",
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
        "family_stop": "plan §6.1; no post-hoc knob/symbol add; no G/H/I reopen",
        "cell_ids": [b["cell_id"] for b in universe["books"]],
        "missing_cost_key_means": "not_scanned",
    }
    path = OUT_DIR / "declared_scope.json"
    write_json(path, payload)
    return path


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    cost_meta = install_a6cost()
    universe = resolve_books()
    books = universe["books"]
    if not books:
        raise RuntimeError("champ-sister declared books empty after cache/cost filter")
    scope_path = write_declared_scope(universe)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_bars, eur_info = load_m5(mb, "EURUSD")
    eur_atr = float(w19.atr_median(eur_bars))
    print(
        f"EURUSD M5 bars={len(eur_bars)} atr_med={eur_atr:.6g} "
        f"m5_sha={eur_info.get('bars_sha256')}",
        flush=True,
    )
    print(
        f"WAVE38 J champ-sister books n={len(books)} skipped={universe['skipped_books']}",
        flush=True,
    )

    rows: List[Dict[str, Any]] = []
    for i, book in enumerate(books):
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(w19, mb, book, eur_atr)
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped = [r for r in rows if not r.get("scanned")]
    raw_passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_nonpassers(scanned)

    corr_matrix = None
    passers: List[Dict[str, Any]] = []
    if raw_passers:
        print("WAVE38 J computing corr vs W33 stable3…", flush=True)
        stable_daily = load_wave33_stable3_daily(w19, mb, eur_atr)
        passers = attach_correlations(raw_passers, stable_daily)
        corr_matrix = {
            "soft_max": CORR_SOFT_MAX,
            "passers": [
                {
                    "cell_id": r["cell_id"],
                    "corr_vs_w33": r.get("corr_vs_w33"),
                    "max_abs_corr_vs_w33": r.get("max_abs_corr_vs_w33"),
                    "low_corr_vs_w33": r.get("low_corr_vs_w33"),
                }
                for r in passers
            ],
        }

    fold_rows: List[Dict[str, Any]] = []
    fold_note = "skipped: zero IS-stable new books"
    stable3: List[Dict[str, Any]] = []
    if passers:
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
            fold_books = build_fold_books(stable3, passers, proxy_lines)
            print(f"WAVE38 J fold books n={len(fold_books)}", flush=True)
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
        status = "J_CHAMP_SISTER_STRESS_SEAL_PASS"
    elif passers and stop.get("FAMILY_EXHAUSTED"):
        status = "J_CHAMP_SISTER_FAMILY_EXHAUSTED_FOLD_FAIL"
    elif passers:
        status = "J_CHAMP_SISTER_FOLD_FAIL"
    elif stop.get("FAMILY_EXHAUSTED"):
        status = "J_CHAMP_SISTER_FAMILY_EXHAUSTED_ZERO"
    else:
        status = "J_CHAMP_SISTER_SCAN_INCOMPLETE"

    if passers and best_fold is not None:
        distance_zh = (
            f"champ-sister 穩態新書 {len(passers)}／{len(scanned)}。"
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

    # strip bulky daily_r from summary rows
    rows_light = []
    for r in rows:
        rr = {k: v for k, v in r.items() if k != "daily_r"}
        rows_light.append(rr)
    passers_light = [{k: v for k, v in r.items() if k != "daily_r"} for r in passers]

    scope = {
        "experiment": "J_champ_sister",
        "family": "champ-sister",
        "not_families": [
            "pullback-trend",
            "range-meanrev-htf",
            "basket-resid-mom",
            "donchian-trend-htf",
            "oil-tilt",
        ],
        "source_bars": "cached M5; force_fetch=false",
        "n_books_declared": universe["declared_n"],
        "declared_scope_path": str(scope_path),
        "oil_mass": 0.0,
        "corr_soft_max": CORR_SOFT_MAX,
        "forbid_post_hoc_ghi_grid_expand": True,
        "RESEARCH_LINE_PAUSE_lifted": True,
    }

    summary = {
        "tag": "WAVE38_J_CHAMP_SISTER_SUMMARY",
        "claim_id": "WAVE38-J-CHAMP-SISTER-V1",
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
        "eur_atr_m5": eur_atr,
        "eur_m5": eur_info,
        "screens": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_skipped": len(skipped),
            "n_pass": len(passers),
            "reason_tag_counts": tag_counts,
            "passers": passers_light,
            "closest_nonpassers_not_admitted": closest,
            "corr_matrix": corr_matrix,
            "rows": rows_light,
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
            "plan": "docs/research-line-true-edge-plan-2026-12-09.md §3; Wave38 Family J",
            "tracker": "AC-138",
            "ghi_gap": "docs/research-line-geometric-gap-update-ghi-2026-12-09.md",
            "wave33": {
                "status": "IS_STABLE_LINES_FOLD_FAIL",
                "deoil_best_x1p5": W33_DEOIL_BEST_X15,
            },
            "RESEARCH_LINE_PAUSE_lifted": True,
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
            "no_post_hoc_prior_family_grid_expand": True,
        },
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE38-J-CHAMP-SISTER-DESKTOP",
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
                "max_abs_corr_vs_w33": r.get("max_abs_corr_vs_w33"),
                "low_corr_vs_w33": r.get("low_corr_vs_w33"),
            }
            for r in passers
        ],
        "corr_matrix": corr_matrix,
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
        "distance_summary_zh": distance_zh,
        "gates": summary["gates"],
        "next_experiment": stop.get("next"),
    }

    cal = {
        "tag": "WAVE38_J_CHAMP_SISTER_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "search_scope": scope,
        "eur_atr_m5": eur_atr,
        "pack_process_frozen": {
            "deg": PACK_DEG,
            "tap": PACK_TAP,
            "floor": PACK_FLOOR,
            "risk": PACK_RISK,
            "scale": PACK_SCALE,
            "vol_shrink": PACK_VS,
            "micro_search": False,
        },
        "rows": rows_light,
        "closest_nonpassers_not_admitted": closest,
        "fold_rows": fold_rows,
        "corr_matrix": corr_matrix,
        "cost_overlay": cost_meta,
        "family_stop": stop,
        "rng_seed": RNG_SEED,
    }

    sum_path = OUT_DIR / "wave38_champ_sister_summary.json"
    hand_path = OUT_DIR / "wave38_champ_sister_handoff.json"
    cal_path = OUT_DIR / "wave38_champ_sister_calibration.json"
    idx_path = OUT_DIR / "wave38_champ_sister_index.json"
    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE38_J_CHAMP_SISTER_INDEX",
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
            "n_pass": len(passers),
            "ENABLE": False,
            "oil_mass": 0.0,
        },
    )
    print(
        f"WAVE38 J status={status} scanned={len(scanned)} pass={len(passers)} "
        f"skipped={len(skipped)} joint={n_joint} seal={n_seal} both={n_both} "
        f"FAMILY_EXHAUSTED={stop.get('FAMILY_EXHAUSTED')} "
        f"success_claim={success_claim} ENABLE=false oil_mass=0",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
