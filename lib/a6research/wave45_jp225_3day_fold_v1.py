"""
RESEARCH_ONLY — Wave45 JP225 3-day fold diagnosis + honest amplification.

Frozen inputs (Wave44 line_pass=3; fold/seal=0; success_claim=false):
  1) TS16 long-only   FL8
  2) RR1p5 long-only  FL8
  3) RR1p5 trim_tail_10d

Wave45 locks BEFORE any re-run:
  - Ultrashort fold process (3-day $1000 horizon; risk_frac=0.02; MDD≈40%)
  - Legacy W33 10k-pack fold as contrast only (documents process mismatch)
  - Honest amp small net: more fills / better RR / session / holding
  - Line gate UNCHANGED; ENABLE=false; AllowSend=false; oil_mass=0
  - No VS<1 / fake hard-stop / full-position 3-day story
"""
from __future__ import annotations

import itertools
import json
import math
import sys
import traceback
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import sha256_file, write_json  # noqa: E402
from a6research.wave29_stress_100k_v1 import HARD_CAP  # noqa: E402
from a6research.wave33_is_stable_v1 import (  # noqa: E402
    E_IS_FLOOR,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
)
from a6research.wave39_ultrashort_v1 import (  # noqa: E402
    ACCOUNT_USD,
    HARD_N_IS_ULTRA,
    fold_passers,
    load_bars,
    ultra_gate,
)
from a6research.wave40_ultrashort_strats_v1 import register_wave40_ultrashort_runners  # noqa: E402
from a6research.wave41_ultrashort_v1 import G0_MDD_HARD, three_day_path_sim  # noqa: E402
from a6research.wave43_jp225_near_miss_v1 import (  # noqa: E402
    a6cost_row,
    load_wave42_calib_rows,
    patch_a6cost_calib,
)
from a6research.wave39_ultrashort_v1 import feasibility_1000  # noqa: E402
from a6research.wave44_jp225_ratio_stabilize_v1 import (  # noqa: E402
    DEFAULT_IS_FRAC,
    apply_trim as w44_apply_trim,
    cell_id_from as w44_cell_id,
)

HK_NOTE = "Asia/Hong_Kong"
RNG_SEED = 20261209_4545
SYMBOL = "JP225"
TF = "M1"

EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
W44_DIR = EVIDENCE_ROOT / "wave44_jp225_u1_ratio_stabilize_2026_12_09"
W44_SUMMARY = W44_DIR / "wave44_jp225_ratio_stabilize_summary.json"
OUT_DIR = EVIDENCE_ROOT / "wave45_jp225_3day_fold_2026_12_09"

SUCCESS_HORIZON = {
    "base_usd": 1000.0,
    "trading_days": 3,
    "clock_hours_alt": 72,
    "primary_eval": "calib_demo_floor_path_median_mdd",
    "contrast_eval": "a6cost_x1p5_path_median_mdd",
    "leverage_is_not_edge": True,
    "mdd_research_hard_approx": G0_MDD_HARD,
    "note": "Do not fabricate 3-day terminal via all-in leverage / VS<1",
}

# ---------------------------------------------------------------------------
# PROCESS FREEZE — ultrashort fold (locked BEFORE run; not W33 10k pack)
# ---------------------------------------------------------------------------
ULTRA_FOLD_PROCESS: Dict[str, Any] = {
    "locked_before_run": True,
    "horizon": "1000usd_x_3_trading_days",
    "risk_frac_total": 0.02,  # portfolio total; split across k lines — NOT per-line 0.02*k
    "mdd_hard": G0_MDD_HARD,
    "n_paths": 500,
    "primary_cost": "calib_demo_floor",
    "contrast_cost": "a6cost_x1p5",
    # Meaningful surge floor for joint discussion (2×). Geometry may prove unreachable.
    "surge_multiple_target": 2.0,
    "surge_final_p50_min": 2000.0,
    "calib_frac_hit_mdd_max": 0.05,
    "a6_frac_hit_mdd_max": 0.10,
    "seal_alt_seeds": 3,
    "seal_require_oos_only_hard_ok": True,
    "legacy_w33_pack_is_contrast_only": True,
    "note_zh": (
        "超短主 claim 用 $1000×3 日過程；W33 10k→100k pack 只作對照。"
        "組合風險總額鎖 2%，k 線均分——禁 per-line 滿倉疊加充當槓桿。"
    ),
}

H24 = list(range(24))
ASIA = [0, 1, 2, 3, 4, 5, 6, 7, 8]
TOKYO_EXT = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

# Honest amp axes (locked BEFORE run) — more fills / better RR / session / holding
AMP_MAX_PER_DAY = (10, 12, 16)
AMP_RR_DELTA = (0.3, 0.6)
AMP_SESSIONS = (
    ("ASIA", ASIA),
    ("TOKYO_EXT", TOKYO_EXT),
)
AMP_TS_DELTA = (-4, 4)


def now_hk() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")


def _tag(v: float | int) -> str:
    return str(v).replace(".", "p")


def load_wave44_passers() -> List[Dict[str, Any]]:
    if not W44_SUMMARY.is_file():
        raise FileNotFoundError(f"missing Wave44 summary: {W44_SUMMARY}")
    summary = json.loads(W44_SUMMARY.read_text(encoding="utf-8"))
    passers = list((summary.get("screens") or {}).get("passers") or [])
    if len(passers) != 3:
        raise RuntimeError(f"Wave44 expected 3 passers, got {len(passers)}")
    # Attach frozen params from evidence files
    out = []
    for p in passers:
        ev_path = Path(p["evidence_path"])
        if not ev_path.is_file():
            # tolerate relative relocation
            ev_path = W44_DIR / "lines" / f"{p['cell_id']}_evidence.json"
        ev = json.loads(ev_path.read_text(encoding="utf-8"))
        row = deepcopy(p)
        row["params"] = deepcopy(ev["params"])
        row["trim_mode"] = ev.get("trim_mode") or p.get("trim_mode") or "none"
        row["is_frac"] = float(ev.get("is_frac") or p.get("is_frac") or DEFAULT_IS_FRAC)
        row["wave44_evidence_path"] = str(ev_path)
        row["a6cost_x1p5"] = (ev.get("cost_columns") or {}).get("a6cost_x1p5") or p.get(
            "a6cost_x1p5"
        )
        row["calib_demo_floor"] = (ev.get("cost_columns") or {}).get(
            "calib_demo_floor"
        )
        out.append(row)
    return out


def diagnose_wave44_fold(passers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Write-dead evidence: why Wave44 fold/seal failed."""
    summary = json.loads(W44_SUMMARY.read_text(encoding="utf-8"))
    fold = summary.get("fold") or {}
    rows = fold.get("rows") or []
    daily = []
    for p in passers:
        e = min(float(p["e_r_is"]), float(p["e_r_oos"]))
        tpd = float(p["tpd_oos_measured"])
        daily.append(
            {
                "cell_id": p["cell_id"],
                "center_key": p.get("center_key"),
                "axis": p.get("axis"),
                "e_r_min": e,
                "tpd_oos": tpd,
                "daily_er_e_x_tpd": e * tpd,
                "n_is": p.get("n_is"),
                "n_oos": p.get("n_oos"),
                "side_mode": (p.get("params") or {}).get("side_mode"),
                "rr": (p.get("params") or {}).get("rr_overlay"),
                "ts": (p.get("params") or {}).get("time_stop_bars"),
                "trim_mode": p.get("trim_mode"),
            }
        )
    # Correlation / sample / process layer
    params_list = [p.get("params") or {} for p in passers]
    same_symbol_tf_runner = True
    same_mid_z = all(
        params_list[0].get("mid_len") == q.get("mid_len")
        and params_list[0].get("z_k") == q.get("z_k")
        for q in params_list
    )
    long_bias_n = sum(1 for q in params_list if q.get("side_mode") == "long")
    rr1p5_n = sum(1 for p in passers if p.get("center_key") == "RR1p5")

    fail_bits = []
    for r in rows:
        st = r.get("stress") or {}
        base = st.get("baseline") or {}
        c15 = st.get("cost_x1p5") or {}
        fail_bits.append(
            {
                "id": r.get("id"),
                "combo_e_r": r.get("combo_e_r"),
                "stress_joint_pass": r.get("stress_joint_pass"),
                "seal_core_pass": r.get("seal_core_pass"),
                "seal": r.get("seal"),
                "baseline": {
                    "final_p50": base.get("final_p50"),
                    "p_hard_stop": base.get("p_hard_stop"),
                    "hard_ok": base.get("hard_ok"),
                    "beats_w27": base.get("beats_w27"),
                    "p50_ge_100k": base.get("p50_ge_100k"),
                },
                "cost_x1p5": {
                    "final_p50": c15.get("final_p50"),
                    "p_hard_stop": c15.get("p_hard_stop"),
                    "hard_ok": c15.get("hard_ok"),
                    "beats_w27": c15.get("beats_w27"),
                    "p50_ge_100k": c15.get("p50_ge_100k"),
                },
                "why_stress_fail": (
                    []
                    if r.get("stress_joint_pass")
                    else [
                        x
                        for x, ok in [
                            ("baseline.hard_ok", base.get("hard_ok")),
                            ("baseline.beats_w27", base.get("beats_w27")),
                            ("baseline.p50_ge_100k", base.get("p50_ge_100k")),
                            ("cost_x1p5.hard_ok", c15.get("hard_ok")),
                            ("cost_x1p5.beats_w27", c15.get("beats_w27")),
                            ("cost_x1p5.p50_ge_100k", c15.get("p50_ge_100k")),
                        ]
                        if not ok
                    ]
                ),
            }
        )

    mean_daily = float(np.mean([d["daily_er_e_x_tpd"] for d in daily])) if daily else 0.0
    return {
        "tag": "WAVE45_FOLD_DIAGNOSIS_FROM_WAVE44",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "HARD_CAP_w33_pack": HARD_CAP,
        "wave44_fold_note": fold.get("note"),
        "wave44_n_stress_joint": fold.get("n_stress_joint"),
        "wave44_n_seal_core": fold.get("n_seal_core"),
        "wave44_n_both": fold.get("n_both"),
        "passer_daily_er": daily,
        "mean_ultra_daily_er_e_x_tpd": mean_daily,
        "correlation_layer": {
            "same_symbol_tf_runner": same_symbol_tf_runner,
            "same_mid_len_and_z_k": same_mid_z,
            "n_long_only": long_bias_n,
            "n_from_RR1p5_center": rr1p5_n,
            "n_passers": len(passers),
            "verdict_zh": (
                "三線同屬 JP225 U1 M1 micro-meanrev；mid/z 相同；"
                "2／3 來自 RR1p5 中心；2／3 long-only——近似同源，摺入無分散。"
            ),
        },
        "sample_layer": {
            "n_is_range": [min(p["n_is"] for p in passers), max(p["n_is"] for p in passers)],
            "n_oos_range": [min(p["n_oos"] for p in passers), max(p["n_oos"] for p in passers)],
            "verdict_zh": (
                "OOS 單數約 200–213（trim 線 200）；相對 n_is≥300 閘，"
                "跨段／密封窗樣本偏薄，alt_seed／oos_window 易紅。"
            ),
        },
        "process_layer": {
            "fold_engine": "wave39.fold_passers → W33 eval_pack_pair / calendar_core",
            "pack_horizon": "10k→100k explosive (NOT $1000×3d)",
            "pack_base_risk": 0.05,
            "ultra_daily_er_construction": "min(e_is,e_oos)*tpd_oos",
            "measured_mean_daily_er": mean_daily,
            "hard_cap": HARD_CAP,
            "verdict_zh": (
                f"過程層錯配：超短日邊≈{mean_daily:.3f}（e×tpd）餵入 W33 10k pack"
                f"（base_risk=0.05，HARD_CAP={HARD_CAP}）→ baseline p_hard_stop 遠超硬帽"
                "（ultra_eq3 baseline hard=0.923；stable3+ultra baseline hard=0.291）"
                "→ stress_joint=0；seal alt_seed／oos_window 全紅。"
            ),
        },
        "fail_bits": fail_bits,
        "verdict_zh": (
            "fold/seal=0 主因＝(1)過程層：W33 十萬 pack 不適用超短日邊；"
            "(2)相關：三線同源 JP225 U1；(3)樣本：OOS≈200 密封窗脆弱。"
            "非線閘本身失敗（線閘已 3 過）。"
        ),
    }


def geometry_vs_measured(passers: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Public arithmetic: required e_is / tpd for surge vs measured."""
    base = 1000.0
    days = 3
    f = float(ULTRA_FOLD_PROCESS["risk_frac_total"])
    targets = (1.2, 1.5, 2.0, 3.0)
    measured = []
    for p in passers:
        e = min(float(p["e_r_is"]), float(p["e_r_oos"]))
        tpd = float(p["tpd_oos_measured"])
        mult = float((1.0 + f * e) ** (tpd * days))
        measured.append(
            {
                "cell_id": p["cell_id"],
                "e_r_min": e,
                "tpd": tpd,
                "risk_frac": f,
                "implied_median_multiple_approx": mult,
                "implied_final_usd_approx": base * mult,
            }
        )
    need_rows = []
    for mult in targets:
        for tpd in (6.2, 10.0, 20.0, 40.0, 80.0, 120.0):
            # (1+f*e)^(tpd*days)=mult
            e_need = ((mult ** (1.0 / (tpd * days))) - 1.0) / f
            tpd_at_e03 = math.log(mult) / (days * math.log(1.0 + f * E_IS_FLOOR))
            need_rows.append(
                {
                    "target_multiple": mult,
                    "tpd_assumed": tpd,
                    "risk_frac": f,
                    "e_r_needed": e_need,
                    "tpd_needed_at_e_is_floor_0p03": tpd_at_e03,
                }
            )
    best_meas = max(measured, key=lambda r: r["implied_median_multiple_approx"])
    return {
        "tag": "WAVE45_GEOMETRY_VS_MEASURED",
        "ts_hk": now_hk(),
        "NOT_A_GATE_PASS": True,
        "assumptions": {
            "model": "(1+f*e_r)^(tpd*days); fixed fractional; no fake leverage",
            "risk_frac": f,
            "days": days,
            "base_usd": base,
        },
        "measured_passers": measured,
        "required_table": need_rows,
        "verdict_zh": (
            f"測得最佳約 {best_meas['implied_median_multiple_approx']:.4f}×"
            f"（≈${best_meas['implied_final_usd_approx']:.0f}）＠e≈{best_meas['e_r_min']:.4f}、"
            f"tpd≈{best_meas['tpd']:.1f}、f=2%。"
            f"要 2×＠f=2%／tpd≈6.2 需 e_r≈{((2**(1/(6.2*3)))-1)/f:.2f}／筆"
            f"（vs 測得≈0.03–0.04）；＠e_is=0.03 約需 "
            f"{math.log(2)/(days*math.log(1+f*E_IS_FLOOR)):.0f} 單／日——"
            "幾何上喺測得邊下唔可能到 2×（除非改風險％＝假槓桿故事，紅線禁止）。"
        ),
    }


def three_day_portfolio_sim(
    lines: Sequence[Dict[str, Any]],
    *,
    seed: int,
    cost_column: str,
) -> Dict[str, Any]:
    """
    Honest multi-line 3-day path: total risk_frac split equally across lines.
    No per-line full 2% stacking (that would be fake leverage).
    """
    rng = np.random.default_rng(seed)
    k = max(len(lines), 1)
    f_total = float(ULTRA_FOLD_PROCESS["risk_frac_total"])
    f_i = f_total / float(k)
    n_paths = int(ULTRA_FOLD_PROCESS["n_paths"])
    days = 3
    mdd_hard = float(ULTRA_FOLD_PROCESS["mdd_hard"])
    specs = []
    for ln in lines:
        if cost_column == "a6cost_x1p5":
            a6 = ln.get("a6cost_x1p5") or {}
            e_is = float(a6.get("e_r_is") or 0.0)
            e_oos = float(a6.get("e_r_oos") or 0.0)
            tpd = float(a6.get("tpd_oos_measured") or ln.get("tpd_oos_measured") or 1.0)
        else:
            e_is = float(ln.get("e_r_is") or 0.0)
            e_oos = float(ln.get("e_r_oos") or 0.0)
            tpd = float(ln.get("tpd_oos_measured") or 1.0)
        specs.append(
            {
                "cell_id": ln.get("cell_id"),
                "e_r": min(e_is, e_oos),
                "e_is": e_is,
                "e_oos": e_oos,
                "tpd": max(tpd, 0.1),
            }
        )
    finals = []
    mdds = []
    for _ in range(n_paths):
        eq = 1000.0
        peak = eq
        mdd = 0.0
        stopped = False
        for _d in range(days):
            for sp in specs:
                n_tr = max(1, int(round(sp["tpd"])))
                for _t in range(n_tr):
                    r = float(rng.normal(sp["e_r"], 1.0))
                    eq = eq * (1.0 + f_i * r)
                    peak = max(peak, eq)
                    mdd = max(mdd, (peak - eq) / peak if peak > 0 else 0.0)
                    if mdd >= mdd_hard:
                        stopped = True
                        break
                if stopped:
                    break
            if stopped:
                break
        finals.append(eq)
        mdds.append(mdd)
    arr_f = np.asarray(finals, dtype=np.float64)
    arr_m = np.asarray(mdds, dtype=np.float64)
    frac_hit = float(np.mean(arr_m >= mdd_hard))
    final_p50 = float(np.median(arr_f))
    mdd_p50 = float(np.median(arr_m))
    surge_min = float(ULTRA_FOLD_PROCESS["surge_final_p50_min"])
    if cost_column == "calib_demo_floor":
        frac_cap = float(ULTRA_FOLD_PROCESS["calib_frac_hit_mdd_max"])
    else:
        frac_cap = float(ULTRA_FOLD_PROCESS["a6_frac_hit_mdd_max"])
    hard_ok = bool(frac_hit <= frac_cap + 1e-12 and mdd_p50 < mdd_hard)
    surge_ok = bool(final_p50 >= surge_min - 1e-9)
    return {
        "cost_column": cost_column,
        "n_lines": k,
        "risk_frac_total": f_total,
        "risk_frac_per_line": f_i,
        "line_specs": specs,
        "n_paths": n_paths,
        "final_p50": final_p50,
        "final_p10": float(np.percentile(arr_f, 10)),
        "final_p90": float(np.percentile(arr_f, 90)),
        "mdd_p50": mdd_p50,
        "mdd_hard": mdd_hard,
        "frac_hit_mdd_hard": frac_hit,
        "hard_ok": hard_ok,
        "surge_ok": surge_ok,
        "surge_final_p50_min": surge_min,
        "leverage_is_not_edge": True,
        "note": "expectation≠guarantee; risk split across lines",
    }


def ultra_joint_and_seal(
    lines: Sequence[Dict[str, Any]],
    *,
    seed: int,
    book_id: str,
) -> Dict[str, Any]:
    """Ultrashort-native joint stress + seal on 3-day horizon (process-frozen)."""
    cal = three_day_portfolio_sim(lines, seed=seed, cost_column="calib_demo_floor")
    a6 = three_day_portfolio_sim(lines, seed=seed + 17, cost_column="a6cost_x1p5")
    joint = bool(cal["hard_ok"] and cal["surge_ok"] and a6["hard_ok"])
    # Seal: alt seeds on calib must all hard_ok+surge_ok; oos-only path hard_ok
    alt_ok = []
    n_alt = int(ULTRA_FOLD_PROCESS["seal_alt_seeds"])
    for i in range(n_alt):
        s = three_day_portfolio_sim(
            lines, seed=seed + 101 * (i + 1), cost_column="calib_demo_floor"
        )
        alt_ok.append(bool(s["hard_ok"] and s["surge_ok"]))
    # OOS-only: force e_r = e_oos for each line
    oos_lines = []
    for ln in lines:
        q = deepcopy(dict(ln))
        e_oos = float(ln.get("e_r_oos") or 0.0)
        q["e_r_is"] = e_oos
        q["e_r_oos"] = e_oos
        oos_lines.append(q)
    oos_path = three_day_portfolio_sim(
        oos_lines, seed=seed + 777, cost_column="calib_demo_floor"
    )
    oos_ok = bool(oos_path["hard_ok"] and oos_path["surge_ok"])
    seal_ok = bool(all(alt_ok) and oos_ok)
    return {
        "id": book_id,
        "n_lines": len(lines),
        "cells": [ln.get("cell_id") for ln in lines],
        "calib": cal,
        "a6cost_x1p5": a6,
        "stress_joint_pass": joint,
        "seal": {
            "calendar_core_ok": seal_ok,
            "alt_seed_pass": bool(all(alt_ok)),
            "alt_seed_flags": alt_ok,
            "oos_only_pass": oos_ok,
            "oos_only_final_p50": oos_path["final_p50"],
        },
        "seal_core_pass": seal_ok,
        "both_gates_pass": bool(joint and seal_ok),
        "process": "ultra_3day_frozen",
    }


def make_amp_book(
    parent: Dict[str, Any],
    *,
    params: Dict[str, Any],
    axis: str,
    note: str,
) -> Dict[str, Any]:
    is_frac = float(parent.get("is_frac") or DEFAULT_IS_FRAC)
    trim_mode = str(parent.get("trim_mode") or "none")
    return {
        "symbol": SYMBOL,
        "cell_id": w44_cell_id(params, is_frac=is_frac, trim_mode=trim_mode),
        "tf": TF,
        "runner": "m1_micro_meanrev",
        "axis": axis,
        "center_key": parent.get("center_key"),
        "parent_cell_id": parent.get("cell_id"),
        "is_frac": is_frac,
        "trim_mode": trim_mode,
        "params": params,
        "hypothesis": (
            f"Wave45 honest amp; parent={parent.get('cell_id')}; axis={axis}; {note}"
        ),
    }


def build_amp_neighborhood(passers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Pre-declare honest amp small net around Wave44 passers."""
    books: List[Dict[str, Any]] = []
    for parent in passers:
        base = deepcopy(parent["params"])
        # baseline replay (process freeze reference)
        books.append(
            make_amp_book(
                parent,
                params=deepcopy(base),
                axis="parent_replay",
                note="Wave44 passer replay",
            )
        )
        # denser fills
        for mpd in AMP_MAX_PER_DAY:
            if int(base.get("max_per_day") or 8) == int(mpd):
                continue
            p = deepcopy(base)
            p["max_per_day"] = int(mpd)
            books.append(
                make_amp_book(
                    parent, params=p, axis="fills", note=f"max_per_day={mpd}"
                )
            )
        # better RR
        rr0 = float(base.get("rr_overlay") or 1.2)
        for d in AMP_RR_DELTA:
            rr = round(rr0 + float(d), 2)
            if rr > 2.5:
                continue
            p = deepcopy(base)
            p["rr_overlay"] = rr
            books.append(
                make_amp_book(parent, params=p, axis="rr", note=f"RR={rr}")
            )
        # session windows
        for sess_name, hours in AMP_SESSIONS:
            p = deepcopy(base)
            p["allow_hours"] = list(hours)
            p["session_tag"] = sess_name
            books.append(
                make_amp_book(
                    parent, params=p, axis="session", note=f"session={sess_name}"
                )
            )
        # holding
        ts0 = int(base.get("time_stop_bars") or 12)
        for d in AMP_TS_DELTA:
            ts = ts0 + int(d)
            if ts < 6 or ts == ts0:
                continue
            p = deepcopy(base)
            p["time_stop_bars"] = ts
            books.append(
                make_amp_book(parent, params=p, axis="holding", note=f"TS={ts}")
            )
    # dedup
    seen: set[Tuple[str, float, str]] = set()
    out: List[Dict[str, Any]] = []
    for b in books:
        key = (b["cell_id"], float(b["is_frac"]), str(b["trim_mode"]))
        if key in seen:
            continue
        seen.add(key)
        out.append(b)
    return out


def run_cell_under_cost(
    *,
    book: Dict[str, Any],
    bars: np.ndarray,
    info: Dict[str, Any],
    w19: Any,
    eur_atr: float,
    cost_label: str,
    cost_stress_mult: float,
) -> Dict[str, Any]:
    trim_mode = str(book.get("trim_mode") or "none")
    bars_use, trim_meta = w44_apply_trim(bars, trim_mode)
    is_frac = float(book.get("is_frac") or DEFAULT_IS_FRAC)
    hid = f"H-W45-{book['cell_id']}-{cost_label}-20261209-DRAFT"
    w19.ACTIVE_CANDIDATES[hid] = {
        "role": "WAVE45_JP225_3DAY_FOLD_AMP",
        "symbol_key": book["symbol"],
        "family": "m1-micro-meanrev",
        "counts_for_stop_line": True,
        "counts_for_hard_gate": False,
        "origin": book["hypothesis"],
        "runner": book["runner"],
        "params": deepcopy(book["params"]),
        "mechanism": book["hypothesis"],
        "cost_label": cost_label,
        "is_frac": is_frac,
        "trim_mode": trim_mode,
    }
    res = w19.run_simple_wf(
        bars_use,
        hypothesis_id=hid,
        eur_atr_med=eur_atr,
        is_frac=is_frac,
        cost_stress_mult=float(cost_stress_mult),
    )
    n_is = int(res.is_fold.n_trades)
    n_oos = int(res.oos_fold.n_trades)
    e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
    e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
    gate = ultra_gate(e_is, e_oos, n_is)
    span = max((int(bars_use["time"][-1]) - int(bars_use["time"][0])) / 86400.0, 1e-9)
    tpd = float(n_oos) / (span * max(1.0 - is_frac, 1e-6))
    stop_px = float((res.params_used or {}).get("stop_distance_price") or 0.0)
    if stop_px <= 0:
        stop_px = float(eur_atr) * 10
    crow = a6cost_row(book["symbol"])
    feas = feasibility_1000(
        book["symbol"],
        stop_px,
        float(crow.get("point") or 0.01),
        float(crow.get("contract_size") or 1.0),
    )
    pass_line = bool(gate["pass"] and feas["feasible_1000"])
    fail_reasons = list(gate["fail_reasons"])
    if gate["pass"] and not feas["feasible_1000"]:
        pass_line = False
        fail_reasons = fail_reasons + ["feasibility_1000_fail"]
    return {
        "cost_label": cost_label,
        "cost_stress_mult": float(cost_stress_mult),
        "n_is": n_is,
        "n_oos": n_oos,
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "gate_pass": pass_line,
        "is_ratio": gate.get("is_ratio"),
        "oos_keep": gate.get("oos_keep"),
        "fail_reasons": fail_reasons,
        "e_is_ge_0p03": e_is >= E_IS_FLOOR,
        "is_ratio_ge_0p60": (
            gate.get("is_ratio") is not None and float(gate["is_ratio"]) >= IS_RATIO_MIN
        ),
        "tpd_oos_measured": tpd,
        "feasibility_1000": feas,
        "is_frac": is_frac,
        "trim_meta": trim_meta,
        "bars_n": info.get("n"),
        "bars_sha256": info.get("bars_sha256"),
        "bars_used_n": int(len(bars_use)),
    }


def fold_books_1_to_3(passers: List[Dict[str, Any]], seed: int) -> Dict[str, Any]:
    """Try fold for every non-empty subset size 1..3 + label."""
    books = []
    # singles
    for i, p in enumerate(passers):
        books.append(
            {
                "id": f"single_{i+1}_{p.get('center_key')}",
                "lines": [p],
                "note": "single Wave44 passer",
            }
        )
    # pairs
    for (i, a), (j, b) in itertools.combinations(enumerate(passers), 2):
        books.append(
            {
                "id": f"pair_{i+1}_{j+1}",
                "lines": [a, b],
                "note": "pair Wave44 passers; risk split 1/2",
            }
        )
    # all three
    books.append(
        {
            "id": "ultra_all3",
            "lines": list(passers),
            "note": "all 3 Wave44 passers; risk split 1/3",
        }
    )
    rows = []
    for bi, book in enumerate(books):
        rows.append(
            ultra_joint_and_seal(
                book["lines"], seed=seed + 13 * bi, book_id=book["id"]
            )
        )
        rows[-1]["note"] = book["note"]
    n_joint = sum(1 for r in rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in rows if r["seal_core_pass"])
    n_both = sum(1 for r in rows if r["both_gates_pass"])
    return {
        "process": ULTRA_FOLD_PROCESS,
        "n_books": len(rows),
        "n_stress_joint": n_joint,
        "n_seal_core": n_seal,
        "n_both": n_both,
        "rows": rows,
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines_dir = OUT_DIR / "lines"
    lines_dir.mkdir(parents=True, exist_ok=True)

    passers = load_wave44_passers()
    diagnosis = diagnose_wave44_fold(passers)
    write_json(OUT_DIR / "wave45_fold_diagnosis.json", diagnosis)
    geo = geometry_vs_measured(passers)
    write_json(OUT_DIR / "wave45_geometry_vs_measured.json", geo)

    amp_books = build_amp_neighborhood(passers)
    declared_n = len(amp_books)
    scope = {
        "tag": "WAVE45_JP225_3DAY_FOLD_DECLARED_SCOPE",
        "ts_hk_declared": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "symbol": SYMBOL,
        "tf": TF,
        "family": "m1-micro-meanrev",
        "wave44_passers_frozen": [
            {
                "cell_id": p["cell_id"],
                "center_key": p.get("center_key"),
                "axis": p.get("axis"),
                "e_r_is": p.get("e_r_is"),
                "e_r_oos": p.get("e_r_oos"),
                "is_ratio": p.get("is_ratio"),
                "trim_mode": p.get("trim_mode"),
            }
            for p in passers
        ],
        "ultra_fold_process_locked": ULTRA_FOLD_PROCESS,
        "amp_axes_locked": {
            "fills_max_per_day": list(AMP_MAX_PER_DAY),
            "rr_delta": list(AMP_RR_DELTA),
            "sessions": [s[0] for s in AMP_SESSIONS],
            "holding_delta": list(AMP_TS_DELTA),
            "risk_frac_frozen": ULTRA_FOLD_PROCESS["risk_frac_total"],
            "forbid_fake_leverage": True,
        },
        "declared_n": declared_n,
        "cell_ids": [b["cell_id"] for b in amp_books],
        "axes": sorted({b["axis"] for b in amp_books}),
        "method": (
            "Fold-diagnose Wave44 3 passers; process-freeze ultrashort 3-day fold "
            "(1–3 lines + W33 pack contrast); honest amp small net "
            "(fills/RR/session/holding); line gate UNCHANGED"
        ),
        "gate_line": {
            "n_is_min": HARD_N_IS_ULTRA,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "note": "gates NOT relaxed vs Wave44",
        },
        "forbid_post_hoc_grid_expand": True,
        "success_horizon": SUCCESS_HORIZON,
        "account_usd_target": ACCOUNT_USD,
        "wave44_summary": str(W44_SUMMARY),
    }
    scope_path = OUT_DIR / "declared_scope.json"
    write_json(scope_path, scope)
    print(
        f"WAVE45 DECLARED_N={declared_n} locked BEFORE run; "
        f"sha256={sha256_file(scope_path)}",
        flush=True,
    )
    for i, b in enumerate(amp_books):
        print(
            f"  scope[{i+1}/{declared_n}] {b['cell_id']} "
            f"parent={b['parent_cell_id']} axis={b['axis']}",
            flush=True,
        )

    # --- Fold 1–3 lines under frozen ultrashort process (no amp yet) ---
    print("WAVE45 FOLD 1–3 lines (ultra 3-day process) …", flush=True)
    ultra_fold = fold_books_1_to_3(passers, RNG_SEED)
    write_json(OUT_DIR / "wave45_ultra_fold_1to3.json", ultra_fold)

    # Legacy W33 pack contrast (expected fail; documents mismatch)
    print("WAVE45 CONTRAST legacy W33 pack fold_passers …", flush=True)
    legacy_rows, legacy_best, legacy_note = fold_passers(passers, RNG_SEED + 7)
    legacy_fold = {
        "note": legacy_note,
        "contrast_only": True,
        "n_stress_joint": sum(1 for r in legacy_rows if r["stress_joint_pass"]),
        "n_seal_core": sum(1 for r in legacy_rows if r["seal_core_pass"]),
        "n_both": sum(1 for r in legacy_rows if r["both_gates_pass"]),
        "best_x15": legacy_best,
        "rows": legacy_rows,
        "process_mismatch_zh": diagnosis["process_layer"]["verdict_zh"],
    }
    write_json(OUT_DIR / "wave45_legacy_w33_fold_contrast.json", legacy_fold)

    # --- Honest amp grid ---
    cost_meta_a6 = install_a6cost()
    calib = load_wave42_calib_rows()
    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave40_ultrashort_runners(w19, mods["wave2_coarse_bt_v1"])
    bars, info = load_bars(mb, SYMBOL, TF)
    if not info.get("n"):
        raise RuntimeError(f"JP225 M1 cache missing / empty: {info}")
    print(
        f"WAVE45 bars n={info.get('n')} sha={info.get('bars_sha256')} "
        f"force_fetch=false",
        flush=True,
    )
    eur_m5, _ = load_bars(mb, "EURUSD", "M5")
    eur_atr = float(w19.atr_median(eur_m5))

    rows: List[Dict[str, Any]] = []
    print("WAVE45 AMP COL a6cost_x1p5 …", flush=True)
    for i, book in enumerate(amp_books):
        print(f"  [a6x1.5 {i+1}/{declared_n}] {book['cell_id']}", flush=True)
        try:
            col_a6 = run_cell_under_cost(
                book=book,
                bars=bars,
                info=info,
                w19=w19,
                eur_atr=eur_atr,
                cost_label="a6cost_x1p5",
                cost_stress_mult=1.5,
            )
        except Exception as exc:  # noqa: BLE001
            col_a6 = {
                "cost_label": "a6cost_x1p5",
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc()[-1500:],
                "gate_pass": False,
            }
            print(f"    SKIP a6 {exc}", flush=True)
        rows.append(
            {
                "symbol": SYMBOL,
                "cell_id": book["cell_id"],
                "axis": book["axis"],
                "center_key": book["center_key"],
                "parent_cell_id": book["parent_cell_id"],
                "is_frac": book["is_frac"],
                "trim_mode": book["trim_mode"],
                "family": "m1-micro-meanrev",
                "params": book["params"],
                "a6cost_x1p5": col_a6,
                "calib_demo_floor": None,
                "scanned": False,
                "oil_mass": 0.0,
            }
        )

    patch_a6cost_calib(calib)
    print("WAVE45 AMP COL calib_demo_floor (primary) …", flush=True)
    for i, (book, row) in enumerate(zip(amp_books, rows)):
        print(f"  [calib {i+1}/{declared_n}] {book['cell_id']}", flush=True)
        try:
            col_cal = run_cell_under_cost(
                book=book,
                bars=bars,
                info=info,
                w19=w19,
                eur_atr=eur_atr,
                cost_label="calib_demo_floor",
                cost_stress_mult=1.0,
            )
        except Exception as exc:  # noqa: BLE001
            col_cal = {
                "cost_label": "calib_demo_floor",
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc()[-1500:],
                "gate_pass": False,
            }
            print(f"    SKIP calib {exc}", flush=True)
        row["calib_demo_floor"] = col_cal
        row["scanned"] = True
        primary = col_cal
        row["n_is"] = primary.get("n_is")
        row["n_oos"] = primary.get("n_oos")
        row["e_r_is"] = primary.get("e_r_is")
        row["e_r_oos"] = primary.get("e_r_oos")
        row["is_stable_pass"] = bool(primary.get("gate_pass"))
        row["is_ratio"] = primary.get("is_ratio")
        row["oos_keep"] = primary.get("oos_keep")
        row["fail_reasons"] = primary.get("fail_reasons") or (
            [primary.get("error")] if primary.get("error") else []
        )
        row["tpd_oos_measured"] = primary.get("tpd_oos_measured")
        row["feasibility_1000"] = primary.get("feasibility_1000")
        row["e_is_ge_0p03"] = bool(primary.get("e_is_ge_0p03"))
        row["is_ratio_ge_0p60"] = bool(primary.get("is_ratio_ge_0p60"))

        evidence = {
            "cell_id": book["cell_id"],
            "symbol": SYMBOL,
            "family": "m1-micro-meanrev",
            "axis": book["axis"],
            "center_key": book["center_key"],
            "parent_cell_id": book["parent_cell_id"],
            "is_frac": book["is_frac"],
            "trim_mode": book["trim_mode"],
            "wave": 45,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "params": book["params"],
            "bars": info,
            "cost_columns": {
                "calib_demo_floor": col_cal,
                "a6cost_x1p5": row["a6cost_x1p5"],
            },
            "primary_cost": "calib_demo_floor",
            "gate_primary": {
                "pass": row["is_stable_pass"],
                "fail_reasons": row["fail_reasons"],
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "is_ratio": row["is_ratio"],
                "oos_keep": row["oos_keep"],
            },
        }
        safe_name = book["cell_id"].replace("/", "_")
        ev_path = lines_dir / f"{safe_name}_evidence.json"
        write_json(ev_path, evidence)
        row["evidence_path"] = str(ev_path)
        a6 = row["a6cost_x1p5"] or {}
        print(
            f"    calib e_is={primary.get('e_r_is')} ratio={primary.get('is_ratio')} "
            f"pass={row['is_stable_pass']} | a6x1.5 e_is={a6.get('e_r_is')} "
            f"tpd={primary.get('tpd_oos_measured')}",
            flush=True,
        )

    scanned = [r for r in rows if r.get("scanned")]
    amp_passers = [r for r in scanned if r.get("is_stable_pass")]

    # 3-day paths for amp passers + parents
    path_sims: List[Dict[str, Any]] = []
    for p in amp_passers:
        sim_cal = three_day_path_sim(p, seed=RNG_SEED + 17)
        sim_cal["cost_column"] = "calib_demo_floor"
        a6 = p.get("a6cost_x1p5") or {}
        passer_a6 = {
            "cell_id": p["cell_id"],
            "e_r_is": a6.get("e_r_is") or 0.0,
            "e_r_oos": a6.get("e_r_oos") or 0.0,
            "tpd_oos_measured": a6.get("tpd_oos_measured") or p.get("tpd_oos_measured"),
        }
        sim_a6 = three_day_path_sim(passer_a6, seed=RNG_SEED + 19)
        sim_a6["cost_column"] = "a6cost_x1p5"
        path_sims.append(
            {
                "cell_id": p["cell_id"],
                "axis": p.get("axis"),
                "parent_cell_id": p.get("parent_cell_id"),
                "calib_demo_floor": sim_cal,
                "a6cost_x1p5": sim_a6,
            }
        )
    write_json(
        OUT_DIR / "wave45_3day_path_sims.json",
        {
            "tag": "WAVE45_3DAY_PATH_SIMS",
            "ts_hk": now_hk(),
            "RESEARCH_ONLY": True,
            "ENABLE": False,
            "primary_cost": "calib_demo_floor",
            "contrast_cost": "a6cost_x1p5",
            "risk_frac": ULTRA_FOLD_PROCESS["risk_frac_total"],
            "sims": path_sims,
            "note": "expectation≠guarantee; amp line_pass only",
        },
    )

    # Fold amp passers (top by min(e_is,e_oos)*tpd) under ultra process if any
    amp_fold = None
    if amp_passers:
        chosen = sorted(
            amp_passers,
            key=lambda r: (
                min(float(r["e_r_is"]), float(r["e_r_oos"]))
                * float(r.get("tpd_oos_measured") or 0.0),
                int(r.get("n_is") or 0),
            ),
            reverse=True,
        )[:3]
        amp_fold = fold_books_1_to_3(chosen, RNG_SEED + 99)
        write_json(OUT_DIR / "wave45_amp_ultra_fold.json", amp_fold)

    best_cal_final = None
    if path_sims:
        best_cal_final = max(
            path_sims, key=lambda s: float(s["calib_demo_floor"]["final_p50"])
        )

    n_ultra_both = int(ultra_fold["n_both"])
    n_amp_both = int((amp_fold or {}).get("n_both") or 0)
    success = bool(n_ultra_both > 0 or n_amp_both > 0)
    # success_claim only if joint∧seal under frozen ultra process
    if success:
        status = "WAVE45_JP225_3DAY_FOLD_STRESS_SEAL_PASS"
        verdict_zh = "超短 3 日過程 joint∧seal 過；可討論 success_claim（期望≠保證）"
    elif amp_passers:
        status = "WAVE45_JP225_3DAY_FOLD_AMP_GATE_NO_SURGE"
        verdict_zh = (
            "摺入診斷完成；誠實放大網有線閘過但 3 日未達大幅增值／seal；"
            "success_claim=false"
        )
    else:
        status = "WAVE45_JP225_3DAY_FOLD_DIAG_AMP_ZERO"
        verdict_zh = (
            "摺入診斷完成；誠實放大網 0 線閘過；幾何缺口寫明；success_claim=false"
        )

    summary = {
        "tag": "WAVE45_JP225_3DAY_FOLD_SUMMARY",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "status": status,
        "success_claim": success,
        "upgrade_shiwan_claim": False,
        "oil_mass": 0.0,
        "account_usd_target": ACCOUNT_USD,
        "success_horizon": SUCCESS_HORIZON,
        "ultra_fold_process_locked": ULTRA_FOLD_PROCESS,
        "wave44_passers_n": len(passers),
        "declared_n": declared_n,
        "n_scanned": len(scanned),
        "n_pass_calib_primary": len(amp_passers),
        "forbid_post_hoc_grid_expand": True,
        "verdict_zh": verdict_zh,
        "fold_diagnosis_verdict_zh": diagnosis.get("verdict_zh"),
        "geometry_verdict_zh": geo.get("verdict_zh"),
        "ultra_fold_1to3": {
            "n_books": ultra_fold["n_books"],
            "n_stress_joint": ultra_fold["n_stress_joint"],
            "n_seal_core": ultra_fold["n_seal_core"],
            "n_both": ultra_fold["n_both"],
        },
        "legacy_w33_fold_contrast": {
            "n_stress_joint": legacy_fold["n_stress_joint"],
            "n_seal_core": legacy_fold["n_seal_core"],
            "n_both": legacy_fold["n_both"],
            "contrast_only": True,
        },
        "amp_fold": {
            "n_stress_joint": (amp_fold or {}).get("n_stress_joint"),
            "n_seal_core": (amp_fold or {}).get("n_seal_core"),
            "n_both": (amp_fold or {}).get("n_both"),
        }
        if amp_fold
        else None,
        "best_3day_calib": {
            "cell_id": (best_cal_final or {}).get("cell_id"),
            "axis": (best_cal_final or {}).get("axis"),
            "final_p50": ((best_cal_final or {}).get("calib_demo_floor") or {}).get(
                "final_p50"
            ),
            "mdd_p50": ((best_cal_final or {}).get("calib_demo_floor") or {}).get(
                "mdd_p50"
            ),
            "a6_final_p50": ((best_cal_final or {}).get("a6cost_x1p5") or {}).get(
                "final_p50"
            ),
        }
        if best_cal_final
        else None,
        "screens": {
            "n_declared": declared_n,
            "n_scanned": len(scanned),
            "n_pass": len(amp_passers),
            "passers": amp_passers,
            "rows": rows,
        },
        "path_sims_n": len(path_sims),
        "a6cost_install": cost_meta_a6,
        "bars": info,
        "declared_scope": str(scope_path),
        "sha256_scope": sha256_file(scope_path),
        "gate_line": scope["gate_line"],
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "oil_mass": 0.0,
            "EVENTS_written": False,
            "leverage_is_not_edge": True,
            "force_fetch": False,
            "e_is_floor_unchanged": E_IS_FLOOR,
            "is_ratio_min_unchanged": IS_RATIO_MIN,
            "no_fake_leverage_3day": True,
            "ultra_fold_process_locked_before_run": True,
        },
    }
    write_json(OUT_DIR / "wave45_jp225_3day_fold_summary.json", summary)
    handoff = {
        "handoff_id": "WAVE45-JP225-3DAY-FOLD-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "status": status,
        "success_claim": success,
        "verdict_zh": verdict_zh,
        "fold_diagnosis_verdict_zh": diagnosis.get("verdict_zh"),
        "geometry_verdict_zh": geo.get("verdict_zh"),
        "n_declared": declared_n,
        "n_scanned": len(scanned),
        "n_pass": len(amp_passers),
        "ultra_fold_n_both": n_ultra_both,
        "amp_fold_n_both": n_amp_both,
        "best_3day_calib_final_p50": (summary.get("best_3day_calib") or {}).get(
            "final_p50"
        ),
        "ENABLE": False,
        "oil_mass": 0.0,
        "forbid_post_hoc_grid_expand": True,
    }
    write_json(OUT_DIR / "wave45_jp225_3day_fold_handoff.json", handoff)
    write_json(
        OUT_DIR / "wave45_jp225_3day_fold_index.json",
        {
            "status": status,
            "success_claim": success,
            "n_pass": len(amp_passers),
            "n_scanned": len(scanned),
            "declared_n": declared_n,
            "declared_scope": str(scope_path),
            "sha256_scope": sha256_file(scope_path),
            "verdict_zh": verdict_zh,
            "geometry_verdict_zh": geo.get("verdict_zh"),
        },
    )
    print(
        f"WAVE45 DONE status={status} scanned={len(scanned)}/{declared_n} "
        f"pass={len(amp_passers)} ultra_both={n_ultra_both} amp_both={n_amp_both} "
        f"success_claim={success} verdict={verdict_zh}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
