"""
RESEARCH_ONLY — Heterogeneous next-family seal: overnight/weekend gap continuation HTF.

Upstream:
  - EDGE_LIFT_PAUSE after Seal B + slow sleeve 0/56 + xasset-leadlag 0/36
  - EquityRiskScale path sealed (capital ≠ daily-rate lift)
  - Next shortest edge attack = overnight-gap-continuation-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no W33 knob retune

Declared before results (no post-hoc expand / no gate relax):
  Family: overnight-gap-continuation-htf
  Symbols (non-oil index candidates): US30 / USTEC / US500 / JP225 / UK100 / HK50 / AUS200
  TF: H1 (TS=48 → ~48h) / H4 (TS=18 → ~72h)
  gap_kind: overnight (6h≤Δt<48h) / weekend (Δt≥48h)
  min_gap_atr: {0.25, 0.5, 1.0}
  Success: ≥1 IS-stable passer under cost×1.5 → Seal C candidate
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
    HARD_N_IS,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.overnight_gap_continuation_strats_v1 import (  # type: ignore  # noqa: E402
    assert_overnight_gap_continuation_geometry,
    register_overnight_gap_continuation_runners,
)

HK_NOTE = "Asia/Hong_Kong"
COST_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
FAMILY = "overnight-gap-continuation-htf"

OUT_DIR = REPO_ROOT / "research" / "evidence" / "overnight_gap_continuation_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

# Non-oil index candidates (oil excluded). Tradeable only if M5 cache ∧ a6cost key.
SYMBOLS_CANDIDATE: List[str] = [
    "US30",
    "USTEC",
    "US500",
    "JP225",
    "UK100",
    "HK50",
    "AUS200",
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
    },
]
GAP_KINDS = ["overnight", "weekend"]
MIN_GAP_ATRS = [0.25, 0.5, 1.0]

_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _gk in GAP_KINDS:
        for _mga in MIN_GAP_ATRS:
            _SPECS_BUILD.append(
                {
                    "tf": _tf["tf"],
                    "minutes": int(_tf["minutes"]),
                    "min_children": int(_tf["min_children"]),
                    "time_stop_bars": int(_tf["time_stop_bars"]),
                    "gap_kind": _gk,
                    "min_gap_atr": float(_mga),
                    "atr_len": ATR_LEN,
                    "rr": RR,
                    "stop_atr_mult": STOP_ATR,
                }
            )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    mga = str(spec["min_gap_atr"]).replace(".", "p")
    return (
        f"{symbol}-OGC-{spec['tf']}-{spec['gap_kind']}"
        f"-G{mga}-TS{int(spec['time_stop_bars'])}"
    )


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


def cost_keys() -> set[str]:
    import a6cost

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


# Research-only fill when archive left index specs null (W32 live probe absent on disk).
# Disclosed; not a live MT5 export. Matches Exness CFD index contract=1 / digits=2 convention.
INDEX_COST_FILL: Dict[str, Dict[str, Any]] = {
    "US30": {"contract_size": 1.0, "digits": 2},
    "USTEC": {"contract_size": 1.0, "digits": 2},
}


def harden_index_cost_fields() -> Dict[str, Any]:
    """Fill null contract_size/digits on index keys so cost_screen can float() them."""
    import a6cost

    params = a6cost.load_live_params()
    patched: Dict[str, Any] = {}
    for sym in params.get("symbols") or []:
        key = str(sym.get("key") or "")
        fill = INDEX_COST_FILL.get(key)
        if not fill:
            continue
        before = {
            "contract_size": sym.get("contract_size"),
            "digits": sym.get("digits"),
            "point": sym.get("point"),
        }
        changed = {}
        for fld, val in fill.items():
            if sym.get(fld) is None:
                sym[fld] = val
                changed[fld] = val
        if sym.get("point") is None:
            sym["point"] = 0.01
            changed["point"] = 0.01
        if changed:
            patched[key] = {"before": before, "filled": changed}
    # Re-bind so subsequent load_live_params sees fills (install_a6cost already lambda-bound).
    a6cost.load_live_params = lambda: params  # type: ignore
    return {
        "patched_keys": sorted(patched.keys()),
        "details": patched,
        "note": "research fill; W32 live cost probe absent; contract_size=1 digits=2 for US30/USTEC",
    }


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
            skipped.append({"symbol": sym, "reason": "+".join(reasons) or "unknown"})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
        "cost_keys": sorted(keys),
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "overnight_gap_continuation_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "gap_kind": spec["gap_kind"],
                        "min_gap_atr": float(spec["min_gap_atr"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} {spec['gap_kind']} gap continuation "
                        f"min_gap_atr={spec['min_gap_atr']}; clock hold≈{hold_h:.0f}h; "
                        "oil_mass=0; ≠ FAILFADE fade / W30 equity-gap / leadlag"
                    ),
                }
            )
    return books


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


def net_cap(e_is: float, e_oos: float) -> float:
    return float(min(float(e_is or 0.0), float(e_oos or 0.0)))


def _pick_m5_npz(cache: Path, symbol: str) -> Path:
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(f"no M5 npz for {symbol} in {cache}")
    return matches[0]


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
    npz_path = _pick_m5_npz(cache, symbol)
    try:
        bars, _meta = mb.load_bars_cache(npz_path)
    except Exception:
        packed = np.load(npz_path, allow_pickle=False)
        bars = packed["bars"]
    info = {
        "cache_dir": str(cache),
        "npz_path": str(npz_path),
        "bars_sha256": sha256_file(npz_path),
        "m5_n": int(len(bars)),
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
        "source": "local_npz_cache_force_fetch_false",
        "bar_count_cap_note": f"BAR_COUNT const={BAR_COUNT}; using full cached len",
    }
    return bars, info


def clock_hold_hours(spec: Dict[str, Any]) -> float:
    return float(int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0)


def gap_vs_gate(row: Dict[str, Any]) -> Dict[str, Any]:
    n_is = int(row.get("n_is") or 0)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    is_ratio = float(row.get("is_ratio") or 0.0)
    oos_keep = float(row.get("oos_keep") or 0.0)
    return {
        "n_is_gap": max(HARD_N_IS - n_is, 0),
        "e_is_gap": max(E_IS_FLOOR - e_is, 0.0) if e_is > 0 else None,
        "e_oos_nonpos": e_oos <= 0,
        "is_ratio_gap": max(IS_RATIO_MIN - is_ratio, 0.0) if e_oos > 0 else None,
        "oos_keep_gap": max(OOS_KEEP_MIN - oos_keep, 0.0) if e_is > 0 else None,
    }


def run_book(
    w19: Any,
    mb: Any,
    book: Dict[str, Any],
    hid: str,
    eur_atr: float,
    bars_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
) -> Dict[str, Any]:
    symbol = book["symbol"]
    spec = book["spec"]
    try:
        if symbol not in bars_cache:
            bars_cache[symbol] = load_m5(mb, symbol)
        m5, m5_info = bars_cache[symbol]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = int(spec["atr_len"]) + 30
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: n={len(bars)} need={need}")
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_MULT,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_h = clock_hold_hours(spec)
        evidence = {
            "kind": "OVERNIGHT_GAP_CONTINUATION_COARSE_WF",
            "hypothesis_id": hid,
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": book["timeframe"],
            "gap_kind": spec["gap_kind"],
            "min_gap_atr": float(spec["min_gap_atr"]),
            "spec": spec,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "bars_n": int(len(bars)),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "m5": m5_info,
            "cost_stress_mult": COST_MULT,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "entry_rule": "gap_open_continuation_same_sign",
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "OVERNIGHT_GAP_CONTINUATION",
            "independent_of_w33_failfade": True,
            "not_wave30_equity_gap_close": True,
            "not_gap_fade_meanrev": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "gap_kind": spec["gap_kind"],
            "min_gap_atr": float(spec["min_gap_atr"]),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "bars_n": int(len(bars)),
            "bars_sha256": m5_info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "source": "overnight_gap_continuation_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "gap_kind": spec.get("gap_kind"),
            "min_gap_atr": spec.get("min_gap_atr"),
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "net_cap": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "overnight_gap_continuation_resample_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def disclosure_closest(rows: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        n_is = int(row.get("n_is") or 0)
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        score = 0.0
        score += min(n_is / float(HARD_N_IS), 1.0)
        if e_is > 0:
            score += min(e_is / E_IS_FLOOR, 2.0)
        if e_oos > 0:
            score += min(e_oos / E_IS_FLOOR, 2.0)
            score += min(float(row.get("is_ratio") or 0.0) / IS_RATIO_MIN, 1.5)
            score += min(float(row.get("oos_keep") or 0.0) / OOS_KEEP_MIN, 1.5)
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "symbol": row.get("symbol"),
                "timeframe": row["timeframe"],
                "gap_kind": row.get("gap_kind"),
                "min_gap_atr": row.get("min_gap_atr"),
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "net_cap": row.get("net_cap"),
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "clock_hold_hours": row.get("clock_hold_hours"),
                "fail_reasons": row.get("fail_reasons"),
                "gap_vs_gate": row.get("gap_vs_gate"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    assert_overnight_gap_continuation_geometry()
    cost_meta = install_a6cost()
    index_cost_fill = harden_index_cost_fields()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])

    scope = {
        "seal": "OVERNIGHT_GAP_CONTINUATION",
        "title": "heterogeneous next family: overnight/weekend gap continuation HTF",
        "family": FAMILY,
        "symbols_candidate": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "hold_definition": (
            "H1 TS=48 → 48h clock; H4 TS=18 → 72h clock; mid/low frequency over cost wall"
        ),
        "mechanism": (
            "time-hole gap continuation same-sign; overnight 6h≤Δt<48h; weekend Δt≥48h; "
            "≠ gap fade / FAILFADE / Wave30 equity-gap-close"
        ),
        "success_rule": "≥1 cell passes IS-stable under cost×1.5; no gate relaxation",
        "seal_c_candidate_if_pass": True,
        "exhausted_context": (
            "EDGE_LIFT_PAUSE; Seal B + ema-trend-vol-regime + xasset-leadlag zero; "
            "EquityRiskScale path sealed (capital ≠ edge lift)"
        ),
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "independent_of_w33_failfade": True,
        "cost_overlay": cost_meta,
        "index_cost_field_fill": index_cost_fill,
        "cost_keys": universe["cost_keys"],
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "overnight_gap_continuation_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_overnight_gap_continuation_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SPECS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(w19.atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    print(
        f"OVERNIGHT_GAP_CONTINUATION books n={len(books)} "
        f"valid_syms={universe['valid_symbols']} skipped={universe['skipped_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bars_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    for i, book in enumerate(books):
        hid = f"H-OGC-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "OVERNIGHT_GAP_CONTINUATION",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"overnight-gap-continuation: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(
            w19,
            mb,
            book,
            hid,
            eur_atr_by_tf[book["timeframe"]],
            bars_cache,
        )
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} net_cap={row.get('net_cap')} "
            f"hold_h={row.get('clock_hold_hours')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped_rows = [r for r in rows if not r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_closest(scanned)

    by_tf: Dict[str, Dict[str, int]] = {}
    by_symbol: Dict[str, Dict[str, int]] = {}
    by_gap_kind: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        tb = by_tf.setdefault(row["timeframe"], {"scanned": 0, "pass": 0})
        tb["scanned"] += 1
        if row.get("is_stable_pass"):
            tb["pass"] += 1
        sb = by_symbol.setdefault(row["symbol"], {"scanned": 0, "pass": 0})
        sb["scanned"] += 1
        if row.get("is_stable_pass"):
            sb["pass"] += 1
        gk = str(row.get("gap_kind") or "?")
        gb = by_gap_kind.setdefault(gk, {"scanned": 0, "pass": 0})
        gb["scanned"] += 1
        if row.get("is_stable_pass"):
            gb["pass"] += 1

    family_pass = len(passers) >= 1
    seal_c_candidate = family_pass
    edge_lift_pause = not family_pass
    status = (
        "OVERNIGHT_GAP_CONTINUATION_PASS_SEAL_C_CANDIDATE"
        if family_pass
        else "OVERNIGHT_GAP_CONTINUATION_ZERO_EDGE_LIFT_PAUSE"
    )

    if family_pass:
        next_step = (
            "有過閘第二袖候選 → 標封印 C 候選；唔 ENABLE；唔放寬閘；"
            "下一步＝封印 C 雙袖＋session 順序令牌（另票）；本金路徑仍並行"
        )
        distance_zh = (
            f"異質族 overnight-gap-continuation-htf：IS-stable 過閘 {len(passers)}／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。可進封印 C 候選。"
            f"形態鎖不解散；產品 M5 核保留；ENABLE=false。"
        )
    else:
        next_step = (
            "全零 → EDGE_LIFT_PAUSE 維持；唔放寬閘；唔開超短；唔扭已耗盡 knobs。"
            "下一最短步＝停攻邊族掃網，改推本金／EquityRiskScale 紙倉對照＋產品核凍穩"
            "（封印 A 幾何已鎖；邊抬暫停）；封印 C 仍唔開。仍唔散開問用戶。"
        )
        distance_zh = (
            f"異質族 overnight-gap-continuation-htf：IS-stable 過閘 0／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。0 線過閘。"
            f"EDGE_LIFT_PAUSE 維持；形態鎖不解散；產品 M5 核保留；封印 C 不開。"
            f" success_claim=false。ENABLE=false。"
        )

    summary = {
        "status": status,
        "family": FAMILY,
        "sleeve_is_stable_pass": family_pass,
        "seal_c_candidate": seal_c_candidate,
        "edge_lift_pause": edge_lift_pause,
        "success_claim": False,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "production_mdd_gate_unchanged": 0.08,
        "gate_relaxed": False,
        "headline": {
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "n_declared": universe["declared_n"],
            "n_skipped_runtime": len(skipped_rows),
            "n_books": len(books),
            "valid_symbols": universe["valid_symbols"],
            "skipped_symbols": universe["skipped_symbols"],
        },
        "by_tf": by_tf,
        "by_symbol": by_symbol,
        "by_gap_kind": by_gap_kind,
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "symbol": r["symbol"],
                "timeframe": r["timeframe"],
                "gap_kind": r.get("gap_kind"),
                "min_gap_atr": r.get("min_gap_atr"),
                "n_is": r["n_is"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "net_cap": r["net_cap"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
                "clock_hold_hours": r.get("clock_hold_hours"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in passers
        ],
        "closest_nonpass": closest,
        "scope_path": str(scope_path),
        "ts_hk": now_hk(),
        "red_lines": {
            "ENABLE_false": True,
            "AllowSend_false": True,
            "production_8pct_unchanged": True,
            "oil_mass_0": True,
            "cost_x1_5": True,
            "no_gate_relax": True,
            "no_ultrashort_restart": True,
            "no_failfade_knob_retune": True,
        },
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "rows": rows,
    }
    summary_path = OUT_DIR / "overnight_gap_continuation_summary.json"
    write_json(summary_path, summary)

    index = {
        "family": FAMILY,
        "status": status,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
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
        "scope_path": str(scope_path),
    }
    index_path = OUT_DIR / "overnight_gap_continuation_index.json"
    write_json(index_path, index)

    handoff = {
        "status": status,
        "family": FAMILY,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "seal_c_candidate": seal_c_candidate,
        "edge_lift_pause": edge_lift_pause,
        "success_claim": False,
        "ENABLE": False,
        "closest_nonpass": closest[:5],
        "passers": summary["passers"],
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "evidence_dir": str(OUT_DIR),
        "summary_path": str(summary_path),
        "ts_hk": now_hk(),
    }
    handoff_path = OUT_DIR / "overnight_gap_continuation_handoff.json"
    write_json(handoff_path, handoff)

    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"declared={universe['declared_n']} edge_lift_pause={edge_lift_pause} "
        f"seal_c_candidate={seal_c_candidate}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
