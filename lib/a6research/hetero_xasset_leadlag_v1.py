"""
RESEARCH_ONLY — Heterogeneous next-family seal: cross-asset lead-lag HTF.

Upstream:
  - EDGE_LIFT_PAUSE after Seal B + ema-trend-vol-regime 0/56
  - Next shortest step = new hetero mechanism (no knobs / no ultrashort)
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused

Declared before results (no post-hoc expand / no gate relax):
  Family: xasset-leadlag-htf
  Pairs (leader→lagger, same-sign): US30→EURUSD/GBPUSD/XAGUSD;
    USTEC→EURUSD/GBPUSD; XAUUSD→XAGUSD
  TF: H1 (TS=48 → ~48h) / H4 (TS=18 → ~72h)
  Lookback L: H1∈{6,12,24}; H4∈{3,6,12}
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
from a6research.hetero_xasset_leadlag_strats_v1 import (  # type: ignore  # noqa: E402
    assert_xasset_leadlag_geometry,
    clear_leader_cache,
    register_xasset_leadlag_runners,
    set_leader_bars,
)

HK_NOTE = "Asia/Hong_Kong"
COST_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
FAMILY = "xasset-leadlag-htf"

OUT_DIR = REPO_ROOT / "research" / "evidence" / "hetero_xasset_leadlag_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

# Leader = signal only (cache). Lagger = traded (cache ∧ a6cost).
# Laggers limited to symbols with local M5 cache ∧ a6cost key (USDJPY cache absent).
PAIRS: List[Dict[str, str]] = [
    {"leader": "US30", "lagger": "EURUSD"},
    {"leader": "US30", "lagger": "GBPUSD"},
    {"leader": "US30", "lagger": "XAGUSD"},
    {"leader": "USTEC", "lagger": "EURUSD"},
    {"leader": "USTEC", "lagger": "GBPUSD"},
    {"leader": "XAUUSD", "lagger": "XAGUSD"},
]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "lookbacks": [6, 12, 24],
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "lookbacks": [3, 6, 12],
    },
]

_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _L in _tf["lookbacks"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "lookback_bars": int(_L),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(pair: Dict[str, str], spec: Dict[str, Any]) -> str:
    return (
        f"{pair['leader']}_to_{pair['lagger']}-XLL-{spec['tf']}"
        f"-L{int(spec['lookback_bars'])}-TS{int(spec['time_stop_bars'])}"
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


def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid_pairs: List[Dict[str, str]] = []
    skipped: List[Dict[str, str]] = []
    for pair in PAIRS:
        leader = pair["leader"]
        lagger = pair["lagger"]
        if leader in OIL_EXCLUDED or lagger in OIL_EXCLUDED:
            skipped.append({"pair": f"{leader}->{lagger}", "reason": "oil_excluded"})
            continue
        lead_ok = has_m5_cache(leader)
        lag_cache = has_m5_cache(lagger)
        lag_cost = lagger in keys
        if lead_ok and lag_cache and lag_cost:
            valid_pairs.append(dict(pair))
        else:
            reasons = []
            if not lead_ok:
                reasons.append("leader_no_m5_cache")
            if not lag_cache:
                reasons.append("lagger_no_m5_cache")
            if not lag_cost:
                reasons.append("lagger_no_a6cost_key")
            skipped.append(
                {"pair": f"{leader}->{lagger}", "reason": "+".join(reasons) or "unknown"}
            )
    return {
        "valid_pairs": valid_pairs,
        "skipped_pairs": skipped,
        "declared_n": len(valid_pairs) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
        "cost_keys": sorted(keys),
    }


def build_books(valid_pairs: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    books = []
    for pair in valid_pairs:
        for spec in SPECS:
            books.append(
                {
                    "leader": pair["leader"],
                    "lagger": pair["lagger"],
                    "symbol": pair["lagger"],  # traded symbol for WF cost
                    "cell_id": cell_id(pair, spec),
                    "family": FAMILY,
                    "runner": "xasset_leadlag_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "leader": pair["leader"],
                        "timeframe": spec["tf"],
                        "lookback_bars": int(spec["lookback_bars"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{pair['leader']}→{pair['lagger']} {spec['tf']} "
                        f"L={spec['lookback_bars']} same-sign lead-lag; clock hold≈"
                        f"{int(spec['time_stop_bars']) * int(spec['minutes']) / 60.0:.0f}h; "
                        "oil_mass=0; ≠ FAILFADE / trend-EMA / xs-mom"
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
    """Load M5 from local npz cache (meta-less archives → bypass BarsMeta)."""
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
    npz_path = _pick_m5_npz(cache, symbol)
    # Prefer module loader; fall back to raw np.load if meta reconstruction fails.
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
    leader_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    lagger_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
) -> Dict[str, Any]:
    leader = book["leader"]
    lagger = book["lagger"]
    spec = book["spec"]
    try:
        if leader not in leader_cache:
            leader_cache[leader] = load_m5(mb, leader)
        if lagger not in lagger_cache:
            lagger_cache[lagger] = load_m5(mb, lagger)
        lead_m5, lead_info = leader_cache[leader]
        lag_m5, lag_info = lagger_cache[lagger]
        lead_bars = resample_ohlc(
            lead_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        lag_bars = resample_ohlc(
            lag_m5, int(spec["minutes"]), int(spec["min_children"])
        )
        need = int(spec["lookback_bars"]) + int(spec["atr_len"]) + 30
        if len(lead_bars) < need or len(lag_bars) < need:
            raise RuntimeError(
                f"resampled bars too short: lead={len(lead_bars)} lag={len(lag_bars)} need={need}"
            )
        clear_leader_cache()
        set_leader_bars(leader, str(spec["tf"]), lead_bars)
        res = w19.run_simple_wf(
            lag_bars,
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
        span_days = max((int(lag_bars["time"][-1]) - int(lag_bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_h = clock_hold_hours(spec)
        evidence = {
            "kind": "HETERO_XASSET_LEADLAG_COARSE_WF",
            "hypothesis_id": hid,
            "leader": leader,
            "lagger": lagger,
            "symbol": lagger,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": book["timeframe"],
            "spec": spec,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "bars_n_leader": int(len(lead_bars)),
            "bars_n_lagger": int(len(lag_bars)),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "leader_m5": lead_info,
            "lagger_m5": lag_info,
            "cost_stress_mult": COST_MULT,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "HETERO_XASSET_LEADLAG",
            "independent_of_w33_failfade": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "leader": leader,
            "lagger": lagger,
            "symbol": lagger,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "lookback_bars": int(spec["lookback_bars"]),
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
            "bars_n_lagger": int(len(lag_bars)),
            "bars_sha256": lag_info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "source": "hetero_xasset_leadlag_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "leader": leader,
            "lagger": lagger,
            "symbol": lagger,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "lookback_bars": int(spec["lookback_bars"]),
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
            "source": "hetero_xasset_leadlag_resample_wf",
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
                "leader": row.get("leader"),
                "lagger": row.get("lagger"),
                "timeframe": row["timeframe"],
                "lookback_bars": row.get("lookback_bars"),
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

    assert_xasset_leadlag_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_pairs"])

    scope = {
        "seal": "HETERO_XASSET_LEADLAG",
        "title": "heterogeneous next family: cross-asset lead-lag HTF",
        "family": FAMILY,
        "pairs_candidate": list(PAIRS),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_pairs": universe["valid_pairs"],
        "skipped_pairs": universe["skipped_pairs"],
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false; leader signal-only",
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
        "success_rule": "≥1 cell passes IS-stable under cost×1.5; no gate relaxation",
        "seal_c_candidate_if_pass": True,
        "exhausted_context": "EDGE_LIFT_PAUSE; Seal B + ema-trend-vol-regime zero",
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "independent_of_w33_failfade": True,
        "cost_overlay": cost_meta,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "hetero_xasset_leadlag_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_xasset_leadlag_runners(w19, mods["wave2_coarse_bt_v1"])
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
        f"HETERO_XASSET_LEADLAG books n={len(books)} "
        f"valid_pairs={universe['valid_pairs']} skipped={universe['skipped_pairs']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    leader_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    lagger_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    for i, book in enumerate(books):
        hid = f"H-XLL-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "HETERO_XASSET_LEADLAG",
            "symbol_key": book["lagger"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"hetero-xasset-leadlag: {book['hypothesis']}",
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
            leader_cache,
            lagger_cache,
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
    by_pair: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        tb = by_tf.setdefault(row["timeframe"], {"scanned": 0, "pass": 0})
        tb["scanned"] += 1
        if row.get("is_stable_pass"):
            tb["pass"] += 1
        pk = f"{row['leader']}->{row['lagger']}"
        pb = by_pair.setdefault(pk, {"scanned": 0, "pass": 0})
        pb["scanned"] += 1
        if row.get("is_stable_pass"):
            pb["pass"] += 1

    family_pass = len(passers) >= 1
    seal_c_candidate = family_pass
    # EDGE_LIFT_PAUSE remains; this round either lifts a Seal-C candidate or stays paused.
    edge_lift_pause = not family_pass
    status = (
        "HETERO_XASSET_LEADLAG_PASS_SEAL_C_CANDIDATE"
        if family_pass
        else "HETERO_XASSET_LEADLAG_ZERO_EDGE_LIFT_PAUSE"
    )

    if family_pass:
        next_step = (
            "有過閘第二袖候選 → 可標封印 C 候選；唔 ENABLE；唔放寬閘；"
            "下一步＝封印 C 雙袖＋session 順序令牌（另票）"
        )
        distance_zh = (
            f"異質族 xasset-leadlag-htf：IS-stable 過閘 {len(passers)}／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。可進封印 C 候選。"
            f"形态鎖不解散；產品 M5 核保留；ENABLE=false。"
        )
    else:
        next_step = (
            "全零 → EDGE_LIFT_PAUSE 維持；下一最短異質候選＝"
            "『隔夜／週末缺口延續（非油指數 H1，≠ W30 gap-close 均值回歸）』"
            "或改推本金／EquityRiskScale 工程路徑（封印 A 幾何已鎖；邊抬暫停）。"
            "仍唔散開問用戶；唔開超短；唔扭已耗盡 knobs。"
        )
        distance_zh = (
            f"異質族 xasset-leadlag-htf：IS-stable 過閘 0／已掃 {len(scanned)}"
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
        },
        "by_tf": by_tf,
        "by_pair": by_pair,
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "leader": r["leader"],
                "lagger": r["lagger"],
                "timeframe": r["timeframe"],
                "lookback_bars": r["lookback_bars"],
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
    summary_path = OUT_DIR / "hetero_xasset_leadlag_summary.json"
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
    index_path = OUT_DIR / "hetero_xasset_leadlag_index.json"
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
    handoff_path = OUT_DIR / "hetero_xasset_leadlag_handoff.json"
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
