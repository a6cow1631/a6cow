"""
RESEARCH_ONLY — Seal B: same-source hold-period lift over the cost wall.

Upstream locks:
  - FINAL_FORM_LOCKED (docs/final-evolution-form-lock-2026-12-10.md)
  - Product stable core = Wave33 EUR / XAU / XAG (oil_mass=0)
  - IS-stable gate unchanged: n_is>=100 ∧ e_is>=0.03 ∧ is_ratio>=0.60 ∧ oos_keep>=0.50
  - cost×1.5 primary; ENABLE=false; AllowSend=false; prod MDD 8% untouched
  - Ultrashort HFT paused

Declared before any result (not expanded after seeing edges):
  Family: W33 product FAILFADE champions (locked knobs; bar-count time_stop fixed).
  Timeframes: M5 baseline + M15 / H1 / H4 / D1 neighbors (M5 cache resample).
  Hold lift = same bar knobs on higher TF → clock hold scales with bar minutes.
  Success (edge lift): any TF>M5 passes IS-stable AND min(e_is,e_oos) >= M5 baseline.
  Experiment seal always writes: if no lift, family does NOT enter final-form as
  a higher-hold sleeve (write-out). Never relax e_is / is_ratio / oos_keep.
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
    LOCKED5_HIDS,
    OOS_KEEP_MIN,
    install_a6cost,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.wave38_champ_sister_v1 import (  # type: ignore  # noqa: E402
    EUR_BASE,
    XAG_BASE,
    XAU_BASE,
    daily_r_from_trade_rs,
    eur_cell,
    run_eur_xau_sister,
    run_xag_sister,
    xag_cell,
    xau_cell,
)

HK_NOTE = "Asia/Hong_Kong"
IS_FRAC = 2.0 / 3.0
COST_MULT = 1.5
BASE_TF = "M5"

OUT_DIR = REPO_ROOT / "research" / "evidence" / "seal_b_hold_period_lift_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

# Declared TF ladder. minutes / min_children for resample; M5 uses raw cache.
TF_SPECS: List[Dict[str, Any]] = [
    {"tf": "M5", "minutes": 5, "min_children": 1, "role": "baseline"},
    {"tf": "M15", "minutes": 15, "min_children": 2, "role": "lift"},
    {"tf": "H1", "minutes": 60, "min_children": 4, "role": "lift"},
    {"tf": "H4", "minutes": 240, "min_children": 8, "role": "lift"},
    {"tf": "D1", "minutes": 1440, "min_children": 12, "role": "lift"},
]

PRODUCT_LINES: List[Dict[str, Any]] = [
    {
        "symbol": "EURUSD",
        "family": "failfade-champion",
        "runner": "wave15_champion_knob_mutate",
        "knobs": dict(EUR_BASE),
        "cell_fn": eur_cell,
        "base_cell": "EURUSD-K0p50-TS72-SS1p25-RR2p000-AF0p50",
    },
    {
        "symbol": "XAUUSD",
        "family": "failfade-champion",
        "runner": "wave15_champion_knob_mutate",
        "knobs": dict(XAU_BASE),
        "cell_fn": xau_cell,
        "base_cell": "XAUUSD-K0p00-TS72-SS1p00-RR2p500-AFNA",
    },
    {
        "symbol": "XAGUSD",
        "family": "failfade-ukfix",
        "runner": "xag_active_candidate_mutate",
        "knobs": dict(XAG_BASE),
        "cell_fn": xag_cell,
        "base_cell": (
            "H-MET-XAGUSD-FAILFADE-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5-20261209-DRAFT"
        ),
    },
]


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


def net_cap(e_is: float, e_oos: float) -> float:
    return float(min(float(e_is or 0.0), float(e_oos or 0.0)))


def safe_metrics(obj: Any) -> Tuple[int, int, float, float]:
    """Normalize champion LineResult / WfResult; empty folds → zeros (not None crash)."""
    if hasattr(obj, "trade_rs") and hasattr(obj, "n_is"):
        return (
            int(getattr(obj, "n_is", 0) or 0),
            int(getattr(obj, "n_oos", 0) or 0),
            float(getattr(obj, "e_r_is", 0.0) or 0.0),
            float(getattr(obj, "e_r_oos", 0.0) or 0.0),
        )
    n_is = int(obj.is_fold.n_trades or 0)
    n_oos = int(obj.oos_fold.n_trades or 0)
    e_is = float(obj.is_fold.metrics.e_r_net_stress or 0.0)
    e_oos = float(obj.oos_fold.metrics.e_r_net_stress or 0.0)
    return n_is, n_oos, e_is, e_oos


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


def bars_for_tf(m5: np.ndarray, spec: Dict[str, Any]) -> np.ndarray:
    if spec["tf"] == "M5":
        return m5
    return resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))


def clock_hold_minutes(knobs: Dict[str, Any], minutes: int) -> float:
    return float(int(knobs.get("time_stop_bars") or 0) * int(minutes))


def oos_third_edges(
    bars: np.ndarray, trade_rs: List[Any], is_frac: float = IS_FRAC
) -> Dict[str, Any]:
    """Split OOS window into time thirds; mean r_net_stress per third (disclosure)."""
    if not trade_rs or len(bars) < 10:
        return {"thirds": [], "n_pos": 0, "ok_2of3": False}
    n = len(bars)
    is_end = int(n * is_frac)
    oos_trades = []
    for t in trade_rs:
        i = int(getattr(t, "entry_i", -1))
        if i < is_end or i >= n:
            continue
        r = float(getattr(t, "r_net_stress", 0.0) or 0.0)
        oos_trades.append((i, r))
    if not oos_trades:
        return {"thirds": [], "n_pos": 0, "ok_2of3": False}
    oos_lo = is_end
    oos_hi = n - 1
    span = max(oos_hi - oos_lo, 1)
    buckets = [[], [], []]  # type: ignore
    for i, r in oos_trades:
        frac = (i - oos_lo) / span
        b = 0 if frac < 1.0 / 3.0 else (1 if frac < 2.0 / 3.0 else 2)
        buckets[b].append(r)
    thirds = []
    n_pos = 0
    for bi, rs in enumerate(buckets):
        mean_e = float(np.mean(rs)) if rs else 0.0
        if mean_e > 0:
            n_pos += 1
        thirds.append({"third": bi + 1, "n": len(rs), "e_mean": mean_e})
    return {"thirds": thirds, "n_pos": n_pos, "ok_2of3": n_pos >= 2}


def extract_trade_rs(w19: Any, obj: Any, bars: np.ndarray, book: Dict[str, Any]) -> List[Any]:
    if hasattr(obj, "trade_rs") and obj.trade_rs is not None:
        return list(obj.trade_rs or [])
    # WfResult path for XAG: rebuild from runner + cost pin
    try:
        hid = LOCKED5_HIDS["XAGUSD"]
        params = deepcopy(obj.params_used)
        runner = w19.RUNNERS[w19.ACTIVE_CANDIDATES[hid]["runner"]]
        raw = runner(bars, params)
        pin = params.get("_wave19_cost_pin") or {}
        cost_stress = float(pin.get("cost_rt_stress_scaled") or 0.0)

        class _T:
            pass

        out = []
        for t in raw:
            stop = float(t.stop_distance) if float(t.stop_distance) > 0 else 1e-12
            r_gross = float(t.side) * (float(t.exit_px) - float(t.entry_px)) / stop
            r_net = r_gross - (cost_stress / stop)
            tt = _T()
            tt.entry_i = int(t.entry_i)
            tt.r_net_stress = float(r_net)
            out.append(tt)
        return out
    except Exception:
        return []


def run_cell(
    w19: Any,
    mb: Any,
    line: Dict[str, Any],
    spec: Dict[str, Any],
    eur_atr: float,
) -> Dict[str, Any]:
    sym = line["symbol"]
    knobs = dict(line["knobs"])
    cell = line["cell_fn"](knobs) if callable(line["cell_fn"]) else line["base_cell"]
    # Tag cell with TF so evidence ids do not collide across the ladder.
    cell_tf = f"{cell}-{spec['tf']}"
    try:
        m5, info = load_m5(mb, sym)
        bars = bars_for_tf(m5, spec)
        if len(bars) < 80:
            raise RuntimeError(f"bars too short after resample: {len(bars)}")
        if line["runner"] == "wave15_champion_knob_mutate":
            lr, meta = run_eur_xau_sister(w19, bars, sym, knobs, cell, eur_atr)
            n_is, n_oos, e_is, e_oos = safe_metrics(lr)
            trade_rs = extract_trade_rs(w19, lr, bars, line)
            method = meta.get("method")
        elif line["runner"] == "xag_active_candidate_mutate":
            res, meta = run_xag_sister(w19, bars, knobs, eur_atr)
            n_is, n_oos, e_is, e_oos = safe_metrics(res)
            trade_rs = extract_trade_rs(w19, res, bars, line)
            method = meta.get("method")
        else:
            raise RuntimeError(f"unknown runner {line['runner']}")

        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_min = clock_hold_minutes(knobs, int(spec["minutes"]))
        regime = oos_third_edges(bars, trade_rs)
        daily = daily_r_from_trade_rs(bars, trade_rs)
        evidence = {
            "kind": "SEAL_B_HOLD_PERIOD_LIFT_COARSE_WF",
            "symbol": sym,
            "family": line["family"],
            "base_cell": line["base_cell"],
            "cell_id": cell_tf,
            "timeframe": spec["tf"],
            "tf_role": spec["role"],
            "knobs": knobs,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "tpd_oos_measured": tpd_oos,
            "span_days": span_days,
            "clock_hold_minutes": hold_min,
            "clock_hold_hours": hold_min / 60.0,
            "regime_thirds_oos": regime,
            "bars_n": int(len(bars)),
            "m5": info,
            "cost_stress_mult": COST_MULT,
            "method": method,
            "daily_n": len(daily),
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "SEAL_B",
        }
        ev_path = LINES_DIR / f"{sym}_{spec['tf']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "family": line["family"],
            "base_cell": line["base_cell"],
            "cell_id": cell_tf,
            "timeframe": spec["tf"],
            "tf_role": spec["role"],
            "minutes": int(spec["minutes"]),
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
            "tpd_oos_measured": tpd_oos,
            "span_days": span_days,
            "clock_hold_minutes": hold_min,
            "clock_hold_hours": hold_min / 60.0,
            "regime_thirds_oos": regime,
            "bars_n": int(len(bars)),
            "bars_sha256": info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "cost_stress_mult": COST_MULT,
            "source": "seal_b_same_source_tf_lift",
        }
    except Exception as exc:
        return {
            "symbol": sym,
            "family": line["family"],
            "base_cell": line["base_cell"],
            "cell_id": cell_tf,
            "timeframe": spec["tf"],
            "tf_role": spec["role"],
            "minutes": int(spec["minutes"]),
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
            "source": "seal_b_same_source_tf_lift",
            "traceback": traceback.format_exc()[-1500:],
        }


def compare_lifts(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    by_sym: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for row in rows:
        by_sym.setdefault(row["symbol"], {})[row["timeframe"]] = row

    per_symbol = []
    lift_pass_n = 0
    for line in PRODUCT_LINES:
        sym = line["symbol"]
        bucket = by_sym.get(sym) or {}
        base = bucket.get(BASE_TF) or {}
        base_cap = float(base.get("net_cap") or 0.0)
        base_pass = bool(base.get("is_stable_pass"))
        lifts = []
        best: Optional[Dict[str, Any]] = None
        for spec in TF_SPECS:
            if spec["tf"] == BASE_TF:
                continue
            row = bucket.get(spec["tf"]) or {}
            if not row:
                continue
            gap = float(row.get("net_cap") or 0.0) - base_cap
            edge_ge = float(row.get("net_cap") or 0.0) >= base_cap - 1e-12
            lift_ok = bool(row.get("is_stable_pass")) and edge_ge and base_pass
            # If baseline itself failed IS-stable, still allow lift if lifted cell
            # passes gate and net_cap >= max(base_cap, 0) — honest disclosure.
            if not base_pass:
                lift_ok = bool(row.get("is_stable_pass")) and edge_ge
            item = {
                "timeframe": spec["tf"],
                "is_stable_pass": bool(row.get("is_stable_pass")),
                "net_cap": float(row.get("net_cap") or 0.0),
                "e_r_is": float(row.get("e_r_is") or 0.0),
                "e_r_oos": float(row.get("e_r_oos") or 0.0),
                "tpd_oos_measured": float(row.get("tpd_oos_measured") or 0.0),
                "clock_hold_hours": float(row.get("clock_hold_hours") or 0.0),
                "gap_vs_m5_net_cap": gap,
                "edge_ge_baseline": edge_ge,
                "lift_pass": lift_ok,
                "fail_reasons": row.get("fail_reasons") or [],
                "regime_ok_2of3": bool((row.get("regime_thirds_oos") or {}).get("ok_2of3")),
            }
            lifts.append(item)
            if lift_ok and (best is None or item["net_cap"] > best["net_cap"]):
                best = item
        sym_pass = best is not None
        if sym_pass:
            lift_pass_n += 1
        per_symbol.append(
            {
                "symbol": sym,
                "base_cell": line["base_cell"],
                "baseline_tf": BASE_TF,
                "baseline_is_stable_pass": base_pass,
                "baseline_net_cap": base_cap,
                "baseline_e_r_is": float(base.get("e_r_is") or 0.0),
                "baseline_e_r_oos": float(base.get("e_r_oos") or 0.0),
                "baseline_tpd_oos": float(base.get("tpd_oos_measured") or 0.0),
                "baseline_clock_hold_hours": float(base.get("clock_hold_hours") or 0.0),
                "lifts": lifts,
                "best_lift": best,
                "symbol_lift_pass": sym_pass,
            }
        )

    edge_lift_pass = lift_pass_n >= 1
    # Seal B experiment completion: always sealed; write-out if no lift.
    if edge_lift_pass:
        status = "SEAL_B_EDGE_LIFT_PASS"
        write_out = False
        next_step = (
            "封印 C：預先宣告雙異質袖（W33 核＋至少一條過 B 閘慢袖）＋session 順序風險令牌"
        )
    else:
        status = "SEAL_B_NO_LIFT_WRITEOUT"
        write_out = True
        next_step = (
            "最短下一步：唔放寬閘；另宣告慢趨勢／regime 袖做獨立持倉上移網"
            "（唔再扭 W33 FAILFADE knobs／唔開超短）；"
            "若連續失敗則 EDGE_LIFT_PAUSE，形態鎖不解散"
        )

    return {
        "edge_lift_pass": edge_lift_pass,
        "write_out_failfade_htf_sleeve": write_out,
        "n_symbols": len(PRODUCT_LINES),
        "n_symbol_lift_pass": lift_pass_n,
        "per_symbol": per_symbol,
        "status": status,
        "next_shortest_step": next_step,
        "success_rule": (
            "TF>M5 ∧ IS-stable ∧ min(e_is,e_oos) >= M5 baseline min(e_is,e_oos); "
            "no gate relaxation"
        ),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    scope = {
        "seal": "B",
        "title": "same-source hold-period lift over cost wall",
        "product_core": ["EURUSD", "XAUUSD", "XAGUSD"],
        "family": "W33 FAILFADE champions; locked knobs; bar-count TS fixed",
        "timeframes": [s["tf"] for s in TF_SPECS],
        "source_bars": "cached M5; higher TF via resample_ohlc; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "hold_lift_definition": (
            "same time_stop_bars on higher TF → clock hold = TS * tf_minutes"
        ),
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "knobs_locked": {
            "EURUSD": EUR_BASE,
            "XAUUSD": XAU_BASE,
            "XAGUSD": XAG_BASE,
        },
        "n_cells_declared": len(PRODUCT_LINES) * len(TF_SPECS),
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
    }

    cost_meta = install_a6cost()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    # ATR median reference: use M5 EUR (cost pin scale); also record per-TF.
    eur_m5, eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for spec in TF_SPECS:
        bars = bars_for_tf(eur_m5, spec)
        eur_atr_by_tf[spec["tf"]] = float(w19.atr_median(bars))
        print(
            f"EURUSD {spec['tf']} bars={len(bars)} atr_med={eur_atr_by_tf[spec['tf']]:.6g}",
            flush=True,
        )

    rows: List[Dict[str, Any]] = []
    n_total = len(PRODUCT_LINES) * len(TF_SPECS)
    i = 0
    for line in PRODUCT_LINES:
        for spec in TF_SPECS:
            i += 1
            print(
                f"  [{i}/{n_total}] {line['symbol']} {spec['tf']} "
                f"role={spec['role']}",
                flush=True,
            )
            row = run_cell(
                w19, mb, line, spec, eur_atr_by_tf[spec["tf"]]
            )
            flag = "PASS" if row.get("is_stable_pass") else "FAIL"
            print(
                f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
                f"e_oos={row.get('e_r_oos')} net_cap={row.get('net_cap')} "
                f"hold_h={row.get('clock_hold_hours')} "
                f"tpd={row.get('tpd_oos_measured')} "
                f"reasons={row.get('fail_reasons')}",
                flush=True,
            )
            rows.append(row)

    cmp = compare_lifts(rows)
    status = cmp["status"]
    edge_lift_pass = bool(cmp["edge_lift_pass"])
    # Experiment is sealed either way; success_claim stays false (≠ 日賺／十萬).
    success_claim = False

    headline = {
        "status": status,
        "edge_lift_pass": edge_lift_pass,
        "write_out_failfade_htf_sleeve": cmp["write_out_failfade_htf_sleeve"],
        "n_symbol_lift_pass": cmp["n_symbol_lift_pass"],
        "n_symbols": cmp["n_symbols"],
        "n_scanned": sum(1 for r in rows if r.get("scanned")),
        "n_is_stable_pass": sum(1 for r in rows if r.get("is_stable_pass")),
        "next_shortest_step": cmp["next_shortest_step"],
    }

    summary = {
        "tag": "SEAL_B_HOLD_PERIOD_LIFT_SUMMARY",
        "claim_id": "SEAL-B-HOLD-LIFT-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "status": status,
        "edge_lift_pass": edge_lift_pass,
        "success_claim": success_claim,
        "sealed_experiment": True,
        "gate_definition": scope["gate"],
        "scope": scope,
        "headline": headline,
        "comparison": cmp,
        "rows": rows,
        "cost_meta": cost_meta,
        "eur_atr_by_tf": eur_atr_by_tf,
        "eur_m5_sha256": eur_info.get("bars_sha256"),
        "upstream": {
            "final_form_lock": "docs/final-evolution-form-lock-2026-12-10.md",
            "product_stable_lock": "docs/product-line-stable-lock-2026-12-09.md",
            "wave33_evidence": str(
                REPO_ROOT / "research/evidence/wave33_is_stable_2026_12_09"
            ),
        },
        "red_lines": {
            "no_ultrashort_restart": True,
            "no_gate_relaxation": True,
            "no_oil_mass": True,
            "expectation_ne_guarantee": True,
        },
    }

    handoff = {
        "handoff_id": "SEAL-B-HOLD-LIFT-V1",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "edge_lift_pass": edge_lift_pass,
        "success_claim": success_claim,
        "write_out_failfade_htf_sleeve": cmp["write_out_failfade_htf_sleeve"],
        "headline": headline,
        "comparison": {
            "n_symbol_lift_pass": cmp["n_symbol_lift_pass"],
            "per_symbol": [
                {
                    "symbol": p["symbol"],
                    "symbol_lift_pass": p["symbol_lift_pass"],
                    "baseline_net_cap": p["baseline_net_cap"],
                    "baseline_is_stable_pass": p["baseline_is_stable_pass"],
                    "best_lift": p["best_lift"],
                }
                for p in cmp["per_symbol"]
            ],
            "next_shortest_step": cmp["next_shortest_step"],
            "success_rule": cmp["success_rule"],
        },
        "evidence_dir": str(OUT_DIR),
    }

    index = {
        "tag": "SEAL_B_HOLD_PERIOD_LIFT_INDEX",
        "ts_hk": summary["ts_hk"],
        "files": {},
        "status": status,
        "edge_lift_pass": edge_lift_pass,
    }

    sum_path = OUT_DIR / "seal_b_hold_period_lift_summary.json"
    hand_path = OUT_DIR / "seal_b_hold_period_lift_handoff.json"
    idx_path = OUT_DIR / "seal_b_hold_period_lift_index.json"
    scope_path = OUT_DIR / "seal_b_hold_period_lift_scope.json"

    write_json(scope_path, scope)
    sum_sha = write_json(sum_path, summary)
    hand_sha = write_json(hand_path, handoff)
    index["files"] = {
        "scope": {"path": str(scope_path), "sha256": sha256_file(scope_path)},
        "summary": {"path": str(sum_path), "sha256": sum_sha},
        "handoff": {"path": str(hand_path), "sha256": hand_sha},
        "lines_dir": str(LINES_DIR),
    }
    write_json(idx_path, index)

    print(
        f"SEAL_B status={status} edge_lift_pass={edge_lift_pass} "
        f"symbol_lift={cmp['n_symbol_lift_pass']}/{cmp['n_symbols']} "
        f"is_stable_cells={headline['n_is_stable_pass']}/{len(rows)} "
        f"ENABLE=false",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
