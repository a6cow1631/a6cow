"""
RESEARCH_ONLY — Wave31 oil-dependence reduction + sealed holdout (AC-126).

Upstream Wave30 sealed verdict:
  SEALED_FAIL_IS_OIL_DECAY_KNIFE_EDGE
  - Discovery published ×1.5≈100.4k; fresh≈98.4k (knife edge)
  - Calendar core FAIL; oil IS≪OOS; half-tilt ×1.5≈62.6k
  - locked5 G-PORT proxy PASS ≠ tilted-oil formal G-PORT

Wave31 goals:
  1) Reduce oil dependence (mass cap / de-tilt / locked5-dominant books).
     Measured sixth/seventh lines are ALL USOIL — no fabricated non-oil WF.
  2) Keep joint anti-stress gate AND sealed calendar core.
  3) success_claim only if sealed core + discovery joint + ×1.5 p50≥100k
     with oil_mass ≤ OIL_TARGET and IS not ≪ OOS for THAT book.
  4) Else success_claim=false and quantify remaining gaps.

Red lines:
  ENABLE=false; AllowSend=false; prod Portfolio MDD 8% untouched.
  Do NOT upgrade「十萬已成」unless sealed_success_claim.
  Expectation ≠ guarantee. RESEARCH_ONLY ≠ production.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore
    moment_matched_daily_r,
)
from a6research.wave23_er_push_v1 import (  # type: ignore
    EXPLOSIVE,
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave26_compound_v1 import (  # type: ignore
    extract_measured_edges,
)
from a6research.wave27_ceiling_v1 import (  # type: ignore
    weighted_combo,
)
from a6research.wave28_robust_v1 import (  # type: ignore
    COST_PRIMARY,
    haircut_combo,
    scheme_combo,
    tilt_weights,
)
from a6research.wave29_stress_100k_v1 import (  # type: ignore
    HARD_CAP,
    OIL_MASS_SOFT_CAP,
    SIX_DIGIT,
    oil_capped_combo,
)
from a6research.wave30_gap_close_v1 import (  # type: ignore
    W29_BEST_DEG,
    W29_BEST_FLOOR,
    W29_BEST_RISK,
    W29_BEST_SCALE,
    W29_BEST_TAP,
    asymmetric_oil_combo,
    pack_id as w30_pack_id,
    run_pack,
)
from a6research.wave30_sealed_v1 import (  # type: ignore
    SEAL_THIRD_FRAC_MIN,
    gport_spirit_locked5,
    moment_pool,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3131

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave31_oil_seal_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W30_SEALED_SUMMARY = (
    EVIDENCE_ROOT / "wave30_sealed_2026_12_09" / "wave30_sealed_summary.json"
)
W30_GAP_SUMMARY = (
    EVIDENCE_ROOT / "wave30_gap_close_2026_12_09" / "wave30_gap_close_summary.json"
)

# Frozen W30 primary (oil-heavy control — expect sealed fail)
W30_PACK_ID = "full__DEG0p33_TAP0p30_FL0p28__R0p050_S0p87"
W30_DEG, W30_TAP, W30_FLOOR = 0.33, 0.30, 0.28
W30_SCALE, W30_RISK, W30_VS = 0.87, 0.05, 1.0

# Oil reduction targets (honest): soft ≤7; Wave31 primary prefers ≤ OIL_TARGET
OIL_TARGET = 7.0
OIL_STRICT = 5.5  # diagnostic preference band
SCALE_TRAP_SOFT = 0.95
# IS combo must be ≥ this fraction of the pack's own OOS combo
IS_RATIO_MIN = 0.60


def pack_id(
    book: str,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    *,
    risk: float = W30_RISK,
    vol_shrink: float = 1.0,
) -> str:
    return w30_pack_id(
        book, deg, tap, floor, scale, risk=risk, vol_shrink=vol_shrink
    )


def book_combo(
    e5: float, edges: Dict[str, Any], book: str
) -> Tuple[float, Dict[str, Any]]:
    """Oil-aware books. Measured edges only; no fabricated non-oil WF."""
    if book == "full":
        return scheme_combo(e5, edges, oil_scale=1.0)
    if book == "half":
        return scheme_combo(e5, edges, half_tilt=True)
    if book == "eq7":
        return scheme_combo(e5, edges, equal7=True)
    if book == "locked5":
        return scheme_combo(e5, edges, drop_oil=True)
    if book == "collapse":
        return scheme_combo(e5, edges, collapse_oil=True)
    if book.startswith("cap"):
        raw = book[3:].replace("p", ".")
        return oil_capped_combo(e5, edges, float(raw))
    if book.startswith("oil"):
        raw = book[3:].replace("p", ".")
        return scheme_combo(e5, edges, oil_scale=float(raw))
    if book == "ts_boost":
        return asymmetric_oil_combo(e5, edges, ts_mult=1.08, mr_mult=1.0)
    if book == "mr_boost":
        return asymmetric_oil_combo(e5, edges, ts_mult=1.0, mr_mult=1.08)
    if book == "failfade_eq7":
        # Alternative oil line (still USOIL) — disclosed; not non-oil.
        ff = float(edges["usoil_failfade"]["e_r_oos"])
        mr = float(edges["best_meanrev"]["e_r_oos"])
        combo = (5.0 * e5 + ff + mr) / 7.0
        meta = {
            "kind": "EQ7_FAILFADE_PLUS_MEANREV",
            "weights": {"locked5_total": 5.0, "failfade": 1.0, "meanrev": 1.0},
            "oil_mass": 2.0,
            "note": "still_oil_lines_disclosed",
        }
        return combo, meta
    if book == "locked5_plus_mr_half":
        # Locked5-dominant + half meanrev only (drop ts96).
        mr = float(edges["best_meanrev"]["e_r_oos"])
        w_mr = 0.5 * max(0.5, mr / max(1e-12, e5))
        combo = weighted_combo([(e5, 5.0), (mr, w_mr)])
        meta = {
            "kind": "locked5_plus_mr_half",
            "weights": {"locked5_total": 5.0, "meanrev": w_mr},
            "oil_mass": w_mr,
            "note": "drop_ts96_half_mr_still_usoil",
        }
        return combo, meta
    if book == "locked5_plus_ts_half":
        ts = float(edges["usoil_ts96"]["e_r_oos"])
        w_ts = 0.5 * max(0.5, ts / max(1e-12, e5))
        combo = weighted_combo([(e5, 5.0), (ts, w_ts)])
        meta = {
            "kind": "locked5_plus_ts_half",
            "weights": {"locked5_total": 5.0, "ts96": w_ts},
            "oil_mass": w_ts,
            "note": "drop_mr_half_ts_still_usoil",
        }
        return combo, meta
    raise ValueError(f"unknown book={book}")


def oil_mass_of(meta: Dict[str, Any]) -> float:
    if "oil_mass" in meta and meta["oil_mass"] is not None:
        return float(meta["oil_mass"])
    w = meta.get("weights") or {}
    return float(
        sum(float(v) for k, v in w.items() if k != "locked5_total")
    )


def rebuild_is_combo_for_book(
    e5_is: float, edges: Dict[str, Any], book: str, oos_meta: Dict[str, Any]
) -> Tuple[float, Dict[str, Any]]:
    """IS-edge rebuild matching the pack's oil structure (not full-tilt only)."""
    ts_is = float(edges["usoil_ts96"].get("e_r_is") or 0.0)
    mr_is = float(edges["best_meanrev"].get("e_r_is") or 0.0)
    ff_is = float(edges["usoil_failfade"].get("e_r_is") or 0.0)

    if book == "locked5":
        return float(e5_is), {"kind": "is_locked5", "oil_mass": 0.0}
    if book == "eq7":
        combo = (5.0 * e5_is + ts_is + mr_is) / 7.0
        return combo, {"kind": "is_eq7", "oil_mass": 2.0}
    if book == "failfade_eq7":
        combo = (5.0 * e5_is + ff_is + mr_is) / 7.0
        return combo, {"kind": "is_failfade_eq7", "oil_mass": 2.0}
    if book == "collapse":
        w_ts = float((oos_meta.get("weights") or {}).get("oil_collapsed") or 1.0)
        # collapse used mass-weighted avg; approximate with max of IS tilts
        w = tilt_weights(e5_is, edges)
        mass = max(float(w["ts96"]), float(w["meanrev"])) * float(
            oos_meta.get("oil_scale") or 1.0
        )
        # Prefer disclosed collapsed mass from OOS path when present
        if "oil_collapsed" in (oos_meta.get("weights") or {}):
            mass = float(oos_meta["weights"]["oil_collapsed"])
        e_oil = (ts_is * w["ts96"] + mr_is * w["meanrev"]) / max(
            1e-12, w["ts96"] + w["meanrev"]
        )
        combo = weighted_combo([(e5_is, 5.0), (e_oil, mass)])
        return combo, {"kind": "is_collapse", "oil_mass": mass, "e_oil": e_oil}
    if book == "locked5_plus_mr_half":
        w_mr = float((oos_meta.get("weights") or {}).get("meanrev") or 0.5)
        combo = weighted_combo([(e5_is, 5.0), (mr_is, w_mr)])
        return combo, {"kind": "is_l5_mr_half", "oil_mass": w_mr}
    if book == "locked5_plus_ts_half":
        w_ts = float((oos_meta.get("weights") or {}).get("ts96") or 0.5)
        combo = weighted_combo([(e5_is, 5.0), (ts_is, w_ts)])
        return combo, {"kind": "is_l5_ts_half", "oil_mass": w_ts}

    # Generic: reuse OOS weights on IS edges
    w = oos_meta.get("weights") or {}
    w_ts = float(w.get("ts96") or 0.0)
    w_mr = float(w.get("meanrev") or 0.0)
    if book == "half" and w_ts == 0 and w_mr == 0:
        tw = tilt_weights(e5_is, edges)
        w_ts = 0.5 * float(tw["ts96"])
        w_mr = 0.5 * float(tw["meanrev"])
    if book.startswith("oil") and (w_ts == 0 and w_mr == 0):
        scale = float(book[3:].replace("p", "."))
        tw = tilt_weights(e5_is, edges)
        w_ts = scale * float(tw["ts96"])
        w_mr = scale * float(tw["meanrev"])
    if book.startswith("cap") and (w_ts == 0 and w_mr == 0):
        # fall back to OOS cap_scale on IS tilt ratios
        tw = tilt_weights(e5_is, edges)
        cap_scale = float(oos_meta.get("cap_scale") or 1.0)
        w_ts = cap_scale * float(tw["ts96"])
        w_mr = cap_scale * float(tw["meanrev"])
    combo = weighted_combo([(e5_is, 5.0), (ts_is, w_ts), (mr_is, w_mr)])
    return combo, {
        "kind": f"is_rebuild_{book}",
        "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
        "oil_mass": w_ts + w_mr,
    }


def eval_joint(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_fn,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    risk: float,
    vol_shrink: float = 1.0,
) -> Dict[str, Any]:
    base = run_pack(
        daily_r,
        combo_e_r=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_fn(),
        deg=deg,
        tap=tap,
        floor=floor,
        base_risk=risk,
        max_scale=scale,
        vol_shrink=vol_shrink,
    )
    c15 = run_pack(
        daily_r,
        combo_e_r=haircut_combo(combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_fn(),
        deg=deg,
        tap=tap,
        floor=floor,
        base_risk=risk,
        max_scale=scale,
        vol_shrink=vol_shrink,
    )
    joint = bool(
        base["hard_ok"]
        and base["beats_w27"]
        and base["p50_ge_100k"]
        and c15["p50_ge_100k"]
        and c15["beats_w27"]
        and c15["hard_ok"]
    )
    return {
        "baseline": base,
        "cost_x1p5": {
            **{k: c15[k] for k in (
                "p_hit_100k",
                "final_p50",
                "final_p10",
                "p_hard_stop",
                "beats_w27",
                "p50_ge_100k",
                "hard_ok",
                "combo_e_r",
            )},
            "cost_extra_mult": COST_PRIMARY,
            "gap_to_100k": float(SIX_DIGIT - c15["final_p50"]),
        },
        "joint_pass": joint,
    }


def sealed_calendar_for_pack(
    *,
    proxy: Dict[str, Any],
    combo: float,
    e5: float,
    e5_is: float,
    mdd_hard: float,
    seed_fn,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    risk: float,
    vol_shrink: float,
    disc_daily: np.ndarray,
    pack_seed: int,
) -> Dict[str, Any]:
    daily_seal = moment_matched_daily_r(proxy, seed=pack_seed)
    n_oos = int(proxy.get("n_days_oos") or max(30, int(0.33 * proxy["proxy_daily_r_n"])))
    n_is = int(proxy.get("n_days_is") or max(30, int(0.67 * proxy["proxy_daily_r_n"])))
    daily_oos_win = moment_pool(
        proxy, seed=pack_seed + 22, n=n_oos, mu=e5, blend_level=e5
    )
    daily_is_win = moment_pool(
        proxy, seed=pack_seed + 11, n=n_is, mu=e5_is, blend_level=e5_is
    )

    def seg(tag: str, kind: str, pool: np.ndarray, sealed: bool) -> Dict[str, Any]:
        cell = eval_joint(
            pool,
            combo=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=seed_fn,
            deg=deg,
            tap=tap,
            floor=floor,
            scale=scale,
            risk=risk,
            vol_shrink=vol_shrink,
        )
        return {
            "segment": tag,
            "kind": kind,
            "sealed_style": sealed,
            "pool_n": int(len(pool)),
            **cell,
        }

    segments = [
        seg("sealed_alt_moment_seed", "sealed_moment_seed", daily_seal, True),
        seg(
            "calendar_oos_window_moments",
            "calendar_is_frac_oos_window",
            daily_oos_win,
            True,
        ),
        seg(
            "calendar_is_window_moments",
            "calendar_is_frac_is_window",
            daily_is_win,
            True,
        ),
    ]
    n = len(disc_daily)
    cuts = [0, n // 3, 2 * n // 3, n]
    thirds = []
    for i in range(3):
        pool = disc_daily[cuts[i] : cuts[i + 1]]
        if len(pool) < 30:
            continue
        row = seg(f"calendar_third_{i}", "temporal_calendar_third", pool, True)
        row["third_index"] = i
        thirds.append(row)
        segments.append(row)

    alt = next(s for s in segments if s["segment"] == "sealed_alt_moment_seed")
    oos_w = next(s for s in segments if s["segment"] == "calendar_oos_window_moments")
    third_joint_frac = sum(1 for s in thirds if s["joint_pass"]) / max(1, len(thirds))
    calendar_core_ok = bool(
        alt["joint_pass"]
        and oos_w["joint_pass"]
        and third_joint_frac + 1e-12 >= SEAL_THIRD_FRAC_MIN
    )
    return {
        "segments": segments,
        "alt_seed_joint": bool(alt["joint_pass"]),
        "oos_window_joint": bool(oos_w["joint_pass"]),
        "third_joint_frac": float(third_joint_frac),
        "calendar_core_ok": calendar_core_ok,
        "alt_c15_p50": float(alt["cost_x1p5"]["final_p50"]),
        "oos_c15_p50": float(oos_w["cost_x1p5"]["final_p50"]),
        "alt_base_hard": float(alt["baseline"]["p_hard_stop"]),
        "oos_base_hard": float(oos_w["baseline"]["p_hard_stop"]),
    }


def five_seed(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    deg: float,
    tap: float,
    floor: float,
    scale: float,
    risk: float,
    vol_shrink: float,
    label: str,
) -> Dict[str, Any]:
    rows = []
    for i in range(5):
        cell = run_pack(
            daily_r,
            combo_e_r=haircut_combo(combo, COST_PRIMARY),
            e5=e5,
            mdd_hard=mdd_hard,
            seed=RNG_SEED + 9000 + i * 23 + (sum(ord(ch) for ch in label) % 97),
            deg=deg,
            tap=tap,
            floor=floor,
            base_risk=risk,
            max_scale=scale,
            vol_shrink=vol_shrink,
        )
        rows.append(cell)
    p50s = [r["final_p50"] for r in rows]
    return {
        "label": label,
        "n": 5,
        "p50_mean": float(np.mean(p50s)),
        "p50_std": float(np.std(p50s)),
        "hard_mean": float(np.mean([r["p_hard_stop"] for r in rows])),
        "all_six": all(r["p50_ge_100k"] for r in rows),
        "all_hard_ok": all(r["hard_ok"] for r in rows),
        "all_beat_w27": all(r["beats_w27"] for r in rows),
        "n_six": int(sum(1 for r in rows if r["p50_ge_100k"])),
        "confirmed": bool(
            all(r["p50_ge_100k"] for r in rows)
            or (
                float(np.mean(p50s)) >= SIX_DIGIT - 1e-9
                and sum(1 for r in rows if r["p50_ge_100k"]) >= 3
            )
        ),
    }


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")
    if not W30_SEALED_SUMMARY.is_file():
        raise SystemExit(f"missing Wave30 sealed summary: {W30_SEALED_SUMMARY}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    w30s = json.loads(W30_SEALED_SUMMARY.read_text(encoding="utf-8"))
    w30g = (
        json.loads(W30_GAP_SUMMARY.read_text(encoding="utf-8"))
        if W30_GAP_SUMMARY.is_file()
        else {}
    )
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()

    w_full = tilt_weights(e5, edges)
    full_oil_mass = float(w_full["ts96"]) + float(w_full["meanrev"])

    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 1000 + n_seed

    daily_disc = moment_matched_daily_r(proxy, seed=RNG_SEED)

    # --- Books: oil reduction first; full as control ---
    books = [
        "cap4",
        "cap5",
        "cap5p5",
        "cap6",
        "cap6p5",
        "cap7",
        "oil0p40",
        "oil0p50",
        "oil0p55",
        "oil0p60",
        "oil0p65",
        "oil0p70",
        "oil0p75",
        "oil0p80",
        "oil0p85",
        "oil0p90",
        "half",
        "collapse",
        "eq7",
        "failfade_eq7",
        "locked5_plus_mr_half",
        "locked5_plus_ts_half",
        "locked5",
        "full",  # oil-heavy control
    ]
    micros = [
        (0.33, 0.30, 0.28),  # W30
        (0.34, 0.30, 0.28),
        (0.32, 0.30, 0.28),
        (0.33, 0.32, 0.28),
        (0.33, 0.28, 0.30),
        (0.35, 0.35, 0.28),
        (0.36, 0.40, 0.30),
        (0.30, 0.28, 0.30),  # W29
        (0.31, 0.28, 0.30),
        (0.32, 0.29, 0.29),
        (0.28, 0.35, 0.35),
        (0.38, 0.45, 0.30),
        (0.40, 0.50, 0.35),
        (0.30, 0.40, 0.40),
    ]
    scales = [0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90, 0.92]
    risks = [0.050]

    book_cache: Dict[str, Dict[str, Any]] = {}
    pack_rows: List[Dict[str, Any]] = []

    print(
        f"wave31 search books={len(books)} micros={len(micros)} "
        f"scales={len(scales)} full_oil_mass≈{full_oil_mass:.2f}",
        flush=True,
    )

    for book in books:
        if book not in book_cache:
            combo, meta = book_combo(e5, edges, book)
            book_cache[book] = {"combo": combo, "meta": meta}
        combo = float(book_cache[book]["combo"])
        meta = book_cache[book]["meta"]
        om = oil_mass_of(meta)
        for deg, tap, floor in micros:
            for scale in scales:
                for risk in risks:
                    pid = pack_id(book, deg, tap, floor, scale, risk=risk)
                    cell = eval_joint(
                        daily_disc,
                        combo=combo,
                        e5=e5,
                        mdd_hard=mdd_hard,
                        seed_fn=next_seed,
                        deg=deg,
                        tap=tap,
                        floor=floor,
                        scale=scale,
                        risk=risk,
                    )
                    row = {
                        "id": pid,
                        "book": book,
                        "deg": deg,
                        "tap": tap,
                        "floor": floor,
                        "max_scale": scale,
                        "base_risk": risk,
                        "vol_shrink": 1.0,
                        "oil_mass": om,
                        "full_oil_mass": full_oil_mass,
                        "oil_reduced": bool(om <= OIL_TARGET + 1e-9),
                        "oil_strict": bool(om <= OIL_STRICT + 1e-9),
                        "combo_e_r": combo,
                        "meta": meta,
                        "scale_trap_zone": bool(scale >= SCALE_TRAP_SOFT - 1e-12),
                        **cell,
                    }
                    pack_rows.append(row)

    print(f"pack_search n={len(pack_rows)}", flush=True)
    joint_passers = [r for r in pack_rows if r.get("joint_pass")]
    oil_joint = [r for r in joint_passers if r.get("oil_reduced")]
    print(
        f"joint_pass={len(joint_passers)} oil_reduced_joint={len(oil_joint)} "
        f"(target oil_mass≤{OIL_TARGET:g})",
        flush=True,
    )

    def rank_key(r: Dict[str, Any]) -> Tuple:
        oil_pen = 0 if r.get("oil_reduced") else 1
        strict_pen = 0 if r.get("oil_strict") else 1
        trap_pen = 1 if r.get("scale_trap_zone") else 0
        gap = float((r.get("cost_x1p5") or {}).get("gap_to_100k") or 1e9)
        return (
            0 if r.get("joint_pass") else 1,
            oil_pen,
            strict_pen,
            gap,
            trap_pen,
            float(r["oil_mass"]),
            float(r["baseline"]["p_hard_stop"]),
            -float(r["baseline"]["final_p50"]),
        )

    ranked = sorted(pack_rows, key=rank_key)
    # Top oil-reduced joint candidates for sealed probe (plus best overall / W30 control)
    sealed_candidates: List[Dict[str, Any]] = []
    seen_ids = set()

    def push_cand(r: Optional[Dict[str, Any]]) -> None:
        if r is None:
            return
        if r["id"] in seen_ids:
            return
        seen_ids.add(r["id"])
        sealed_candidates.append(r)

    for r in oil_joint[:18]:
        push_cand(r)
    for r in joint_passers[:6]:
        push_cand(r)
    # Always include W30 frozen control
    w30_ctrl = next(
        (
            r
            for r in pack_rows
            if r["book"] == "full"
            and abs(r["deg"] - W30_DEG) < 1e-12
            and abs(r["tap"] - W30_TAP) < 1e-12
            and abs(r["floor"] - W30_FLOOR) < 1e-12
            and abs(r["max_scale"] - W30_SCALE) < 1e-12
        ),
        None,
    )
    push_cand(w30_ctrl)
    # Best oil-reduced by c15 even if not joint (gap honesty)
    best_oil_c15 = sorted(
        [r for r in pack_rows if r.get("oil_reduced")],
        key=lambda r: (
            -float(r["cost_x1p5"]["final_p50"]),
            float(r["baseline"]["p_hard_stop"]),
        ),
    )
    for r in best_oil_c15[:4]:
        push_cand(r)

    print(f"sealed_probe n={len(sealed_candidates)}", flush=True)

    sealed_reports: List[Dict[str, Any]] = []
    for i, cand in enumerate(sealed_candidates):
        is_combo, is_meta = rebuild_is_combo_for_book(
            e5_is, edges, cand["book"], cand.get("meta") or {}
        )
        is_ratio = float(is_combo / max(1e-12, float(cand["combo_e_r"])))
        is_ll = bool(is_ratio < IS_RATIO_MIN)
        cal = sealed_calendar_for_pack(
            proxy=proxy,
            combo=float(cand["combo_e_r"]),
            e5=e5,
            e5_is=e5_is,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            deg=float(cand["deg"]),
            tap=float(cand["tap"]),
            floor=float(cand["floor"]),
            scale=float(cand["max_scale"]),
            risk=float(cand["base_risk"]),
            vol_shrink=1.0,
            disc_daily=daily_disc,
            pack_seed=RNG_SEED + 50_000 + i * 97,
        )
        # IS-edge joint on discovery + sealed alt (same structure)
        is_edge_rows = []
        for tag, pool, seed_off in (
            ("is_edge_discovery", daily_disc, 1),
            (
                "is_edge_sealed",
                moment_matched_daily_r(proxy, seed=RNG_SEED + 50_000 + i * 97),
                2,
            ),
        ):
            cell = eval_joint(
                pool,
                combo=is_combo,
                e5=e5,
                mdd_hard=mdd_hard,
                seed_fn=next_seed,
                deg=float(cand["deg"]),
                tap=float(cand["tap"]),
                floor=float(cand["floor"]),
                scale=float(cand["max_scale"]),
                risk=float(cand["base_risk"]),
            )
            is_edge_rows.append({"tag": tag, **cell})
        is_edge_joint_n = sum(1 for x in is_edge_rows if x["joint_pass"])
        is_edge_ok = bool((not is_ll) and is_edge_joint_n >= len(is_edge_rows))

        report = {
            "id": cand["id"],
            "book": cand["book"],
            "deg": cand["deg"],
            "tap": cand["tap"],
            "floor": cand["floor"],
            "max_scale": cand["max_scale"],
            "base_risk": cand["base_risk"],
            "oil_mass": cand["oil_mass"],
            "oil_reduced": cand["oil_reduced"],
            "combo_e_r": cand["combo_e_r"],
            "discovery_joint": bool(cand["joint_pass"]),
            "discovery_c15_p50": float(cand["cost_x1p5"]["final_p50"]),
            "discovery_c15_gap": float(cand["cost_x1p5"]["gap_to_100k"]),
            "discovery_base_hard": float(cand["baseline"]["p_hard_stop"]),
            "is_combo": is_combo,
            "is_ratio": is_ratio,
            "is_ll_oos": is_ll,
            "is_edge_ok": is_edge_ok,
            "is_edge_joint_n": is_edge_joint_n,
            "is_edge_n": len(is_edge_rows),
            "is_meta": is_meta,
            "calendar": {
                k: cal[k]
                for k in (
                    "alt_seed_joint",
                    "oos_window_joint",
                    "third_joint_frac",
                    "calendar_core_ok",
                    "alt_c15_p50",
                    "oos_c15_p50",
                    "alt_base_hard",
                    "oos_base_hard",
                )
            },
            "calendar_segments": cal["segments"],
            "is_edge_rows": is_edge_rows,
        }
        report["sealed_joint_candidate"] = bool(
            report["discovery_joint"]
            and cal["calendar_core_ok"]
            and is_edge_ok
            and report["oil_reduced"]
        )
        sealed_reports.append(report)
        print(
            f"  sealed {cand['id'][:56]} oil={cand['oil_mass']:.2f} "
            f"disc_j={cand['joint_pass']} cal={cal['calendar_core_ok']} "
            f"is_ll={is_ll} c15≈{cand['cost_x1p5']['final_p50']:.0f}",
            flush=True,
        )

    gport = gport_spirit_locked5(proxy)

    # Rank sealed reports: sealed_joint first, then oil-reduced close
    def sealed_rank(r: Dict[str, Any]) -> Tuple:
        return (
            0 if r.get("sealed_joint_candidate") else 1,
            0 if r.get("discovery_joint") and r.get("oil_reduced") else 1,
            0 if r["calendar"]["calendar_core_ok"] else 1,
            0 if r.get("oil_reduced") else 1,
            0 if not r.get("is_ll_oos") else 1,
            float(r.get("discovery_c15_gap") or 1e9),
            float(r.get("oil_mass") or 99),
        )

    sealed_ranked = sorted(sealed_reports, key=sealed_rank)
    primary = sealed_ranked[0] if sealed_ranked else None

    # 5-seed confirm primary if discovery joint
    seed_confirm = None
    if primary is not None and primary.get("discovery_joint"):
        seed_confirm = five_seed(
            daily_disc,
            combo=float(primary["combo_e_r"]),
            e5=e5,
            mdd_hard=mdd_hard,
            deg=float(primary["deg"]),
            tap=float(primary["tap"]),
            floor=float(primary["floor"]),
            scale=float(primary["max_scale"]),
            risk=float(primary["base_risk"]),
            vol_shrink=1.0,
            label=f"w31_{primary['id'][:40]}",
        )
        primary["seed_confirm"] = seed_confirm

    # W30 control snapshot from sealed reports
    w30_rep = next(
        (r for r in sealed_reports if r["id"].startswith("full__DEG0p33")),
        None,
    )

    sealed_joint_pass = bool(
        primary is not None
        and primary.get("sealed_joint_candidate")
        and gport["pass"]
        and (
            seed_confirm is None
            or seed_confirm.get("confirmed")
            or not primary.get("discovery_joint")
        )
    )
    # Require seed confirm when discovery joint claimed
    if (
        primary is not None
        and primary.get("sealed_joint_candidate")
        and seed_confirm is not None
        and not seed_confirm.get("confirmed")
    ):
        sealed_joint_pass = False

    # Success adjudication
    if sealed_joint_pass and primary is not None:
        status = "OIL_SEAL_100K_PASS_CONDITIONAL"
        success_claim = True
        sealed_success_claim = True
        six_digit_claim = True
        upgrade_shiwan = True
    else:
        success_claim = False
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False
        # Diagnose leading failure mode
        if primary is None:
            status = "OIL_SEAL_FAIL_NO_CANDIDATE"
        elif not primary.get("oil_reduced"):
            status = "OIL_SEAL_FAIL_STILL_OIL_HEAVY"
        elif not primary.get("discovery_joint"):
            # Close?
            gap = float(primary.get("discovery_c15_gap") or 1e9)
            if abs(gap) <= 5_000 and gap > 0:
                status = "OIL_SEAL_FAIL_DISCOVERY_KNIFE_GAP"
            else:
                status = "OIL_SEAL_FAIL_DISCOVERY_GAP"
        elif not primary["calendar"]["calendar_core_ok"]:
            status = "OIL_SEAL_FAIL_CALENDAR"
        elif primary.get("is_ll_oos") or not primary.get("is_edge_ok"):
            status = "OIL_SEAL_FAIL_IS_DECAY"
        elif seed_confirm is not None and not seed_confirm.get("confirmed"):
            status = "OIL_SEAL_FAIL_SEED_CONFIRM"
        elif not gport["pass"]:
            status = "OIL_SEAL_FAIL_GPORT_SPIRIT"
        else:
            status = "OIL_SEAL_FAIL_JOINT"

    # Gap quantification
    best_oil_joint = oil_joint[0] if oil_joint else None
    best_oil_any = best_oil_c15[0] if best_oil_c15 else None
    gaps = {
        "six_digit": SIX_DIGIT,
        "oil_target": OIL_TARGET,
        "full_oil_mass": full_oil_mass,
        "n_joint": len(joint_passers),
        "n_oil_reduced_joint": len(oil_joint),
        "primary_id": primary["id"] if primary else None,
        "primary_oil_mass": primary["oil_mass"] if primary else None,
        "primary_discovery_c15_p50": (
            primary["discovery_c15_p50"] if primary else None
        ),
        "primary_discovery_gap_to_100k": (
            primary["discovery_c15_gap"] if primary else None
        ),
        "primary_calendar_core_ok": (
            primary["calendar"]["calendar_core_ok"] if primary else None
        ),
        "primary_is_ratio": primary["is_ratio"] if primary else None,
        "best_oil_joint_c15_p50": (
            float(best_oil_joint["cost_x1p5"]["final_p50"]) if best_oil_joint else None
        ),
        "best_oil_joint_gap": (
            float(best_oil_joint["cost_x1p5"]["gap_to_100k"]) if best_oil_joint else None
        ),
        "best_oil_any_c15_p50": (
            float(best_oil_any["cost_x1p5"]["final_p50"]) if best_oil_any else None
        ),
        "best_oil_any_gap": (
            float(best_oil_any["cost_x1p5"]["gap_to_100k"]) if best_oil_any else None
        ),
        "w30_control_c15_p50": (
            w30_rep["discovery_c15_p50"] if w30_rep else None
        ),
        "w30_control_calendar_ok": (
            w30_rep["calendar"]["calendar_core_ok"] if w30_rep else None
        ),
        "non_oil_measured_edge_available": False,
        "non_oil_note": (
            "W23–W25 measured sixth/seventh lines are all USOIL "
            "(failfade/ts96/meanrev); Wave31 cannot invent non-oil WF bars"
        ),
    }

    stands: List[str] = []
    risks: List[str] = []
    if primary is not None:
        stands.append(
            f"主針 `{primary['id']}`；oil_mass≈{primary['oil_mass']:.2f}"
            f"（滿傾斜≈{full_oil_mass:.2f}；目標≤{OIL_TARGET:g}；"
            f"oil_reduced={primary['oil_reduced']}）"
        )
        stands.append(
            f"發現聯合={'過' if primary['discovery_joint'] else '唔過'}；"
            f"c1.5 p50≈{primary['discovery_c15_p50']:.0f}；"
            f"差距≈{primary['discovery_c15_gap']:.0f}；"
            f"基線硬停≈{primary['discovery_base_hard']:.1%}"
        )
        stands.append(
            f"日曆密封核心={'過' if primary['calendar']['calendar_core_ok'] else '唔過'}"
            f"（alt={primary['calendar']['alt_seed_joint']}；"
            f"oos_win={primary['calendar']['oos_window_joint']}；"
            f"thirds={primary['calendar']['third_joint_frac']:.0%}）"
        )
        stands.append(
            f"IS 比（本包結構）≈{primary['is_ratio']:.3f}；"
            f"is_ll_oos={primary['is_ll_oos']}；"
            f"is_edge_ok={primary['is_edge_ok']}"
        )
    stands.append(
        f"G-PORT 精神 locked5={'過' if gport['pass'] else '唔過'} "
        f"（≠ 傾斜油書正式 G-PORT）"
    )
    stands.append(
        f"搜尋：{len(pack_rows)} 包；聯合過 {len(joint_passers)}；"
        f"油減聯合過 {len(oil_joint)}"
    )
    if sealed_joint_pass:
        stands.append("密封＋去油聯合閘過 → 條件包十萬（仍≠生產／≠保證）")
    else:
        stands.append("密封＋去油聯合閘未過 → **唔升級「十萬已成」**；success_claim=false")

    risks.append(gaps["non_oil_note"])
    if len(oil_joint) == 0:
        risks.append(
            f"油減（oil_mass≤{OIL_TARGET:g}）包聯合閘 0 過 — "
            f"最佳油減 c1.5≈{(gaps['best_oil_any_c15_p50'] or 0):.0f}；"
            f"距 100k≈{(gaps['best_oil_any_gap'] or 0):.0f}"
        )
    if primary and not primary["calendar"]["calendar_core_ok"]:
        risks.append(
            f"日曆核心未過：alt c1.5≈{primary['calendar']['alt_c15_p50']:.0f}／"
            f"hard≈{primary['calendar']['alt_base_hard']:.1%}；"
            f"oos_win c1.5≈{primary['calendar']['oos_c15_p50']:.0f}"
        )
    if primary and primary.get("is_ll_oos"):
        risks.append(
            f"本包 IS≪OOS：is_ratio≈{primary['is_ratio']:.3f}＜{IS_RATIO_MIN:g}"
        )
    if primary and primary["discovery_base_hard"] > 0.22:
        risks.append(
            f"基線硬停≈{primary['discovery_base_hard']:.1%}（帽 {HARD_CAP:.0%}）— 頭寸窄"
        )
    risks.append(
        "密封式＝IS_FRAC 精神／moment／三分塊；≠ virgin 密封 bar；污染已披露"
    )
    risks.append(
        "組合層 MC ≠ 正式 G-11-14／傾斜書 G-PORT ≠ 生產 ≠ 保證；期望≠保證"
    )
    risks.append(
        f"上游 Wave30 sealed `{w30s.get('status')}` sealed_success_claim=false 仍成立"
        "（本波若未過亦不升級）"
    )

    one_liner = (
        f"Wave31 去油密封：狀態 `{status}`。"
        f"主針 `{primary['id'] if primary else 'NONE'}`；"
        f"oil_mass≈{(primary['oil_mass'] if primary else float('nan')):.2f}；"
        f"發現c1.5≈{(primary['discovery_c15_p50'] if primary else float('nan')):.0f}；"
        f"日曆={'過' if primary and primary['calendar']['calendar_core_ok'] else '唔過'}；"
        f"sealed_success_claim={sealed_success_claim}；"
        f"success_claim={success_claim}。"
        "唔改生產8%。ENABLE=false。期望≠保證。"
    )

    ts = now_hk()
    condition_pack = None
    if primary is not None:
        condition_pack = {
            "pack_id": primary["id"],
            "book": primary["book"],
            "deg": primary["deg"],
            "tap": primary["tap"],
            "floor": primary["floor"],
            "base_risk": primary["base_risk"],
            "max_scale": primary["max_scale"],
            "vol_shrink": 1.0,
            "oil_mass": primary["oil_mass"],
            "full_oil_mass": full_oil_mass,
            "oil_reduced": primary["oil_reduced"],
            "combo_e_r_oos": primary["combo_e_r"],
            "combo_e_r_is": primary["is_combo"],
            "is_ratio": primary["is_ratio"],
        }

    calibration = {
        "tag": "WAVE31_OIL_SEAL_CALIBRATION",
        "claim_id": "WAVE31-OIL-SEAL-V1",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "n_paths_note": N_PATHS_NOTE,
        "rng_seed": RNG_SEED,
        "hard_cap": HARD_CAP,
        "six_digit": SIX_DIGIT,
        "cost_primary": COST_PRIMARY,
        "oil_target": OIL_TARGET,
        "oil_strict": OIL_STRICT,
        "is_ratio_min": IS_RATIO_MIN,
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave30_sealed_sha256": sha256_file(W30_SEALED_SUMMARY),
            "wave30_sealed_status": w30s.get("status"),
            "wave30_gap_status": w30g.get("status"),
            "w30_pack_id": W30_PACK_ID,
        },
        "search": {
            "n_packs": len(pack_rows),
            "n_joint": len(joint_passers),
            "n_oil_reduced_joint": len(oil_joint),
            "books": books,
            "micros": micros,
            "scales": scales,
            "risks": risks,
        },
        "pack_rows_slim": [
            {
                "id": r["id"],
                "book": r["book"],
                "oil_mass": r["oil_mass"],
                "oil_reduced": r["oil_reduced"],
                "joint_pass": r["joint_pass"],
                "base_p50": r["baseline"]["final_p50"],
                "base_hard": r["baseline"]["p_hard_stop"],
                "c15_p50": r["cost_x1p5"]["final_p50"],
                "c15_gap": r["cost_x1p5"]["gap_to_100k"],
                "c15_p": r["cost_x1p5"]["p_hit_100k"],
            }
            for r in ranked[:80]
        ],
        "sealed_reports": sealed_reports,
        "gport_spirit": gport,
        "gaps": gaps,
        "condition_pack": condition_pack,
        "seed_confirm": seed_confirm,
        "gates": {
            "sealed_joint_pass": sealed_joint_pass,
            "success_claim": success_claim,
            "sealed_success_claim": sealed_success_claim,
            "six_digit_claim": six_digit_claim,
            "upgrade_shiwan_claim": upgrade_shiwan,
            "gport_spirit_pass": gport["pass"],
            "status": status,
        },
        "stands": stands,
        "overfit_risks": risks,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_upgrade_without_seal": True,
            "no_fabricated_non_oil_wf": True,
            "formal_g_port_tilted_book": False,
            "sealed_bars_virgin": False,
        },
        "one_liner_zh": one_liner,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave31_oil_seal_calibration.json", calibration)

    summary = {
        "tag": "WAVE31_OIL_SEAL_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_success_claim,
        "six_digit_claim": six_digit_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "headline": {
            "pack_id": primary["id"] if primary else None,
            "oil_mass": primary["oil_mass"] if primary else None,
            "full_oil_mass": full_oil_mass,
            "oil_reduced": primary["oil_reduced"] if primary else None,
            "discovery_joint": primary["discovery_joint"] if primary else None,
            "discovery_c15_p50": primary["discovery_c15_p50"] if primary else None,
            "discovery_c15_gap": primary["discovery_c15_gap"] if primary else None,
            "calendar_core_ok": (
                primary["calendar"]["calendar_core_ok"] if primary else None
            ),
            "is_ratio": primary["is_ratio"] if primary else None,
            "is_ll_oos": primary["is_ll_oos"] if primary else None,
            "is_edge_ok": primary["is_edge_ok"] if primary else None,
            "gport_spirit_pass": gport["pass"],
            "sealed_joint_pass": sealed_joint_pass,
            "seed_confirm": seed_confirm,
            "gaps": gaps,
            "w30_upstream_sealed_status": w30s.get("status"),
            "non_oil_edge": "ABSENT_MEASURED",
        },
        "stands": stands,
        "overfit_risks": risks,
        "condition_pack": condition_pack,
        "one_liner_zh": one_liner,
        "calibration_sha256": cal_sha,
    }
    write_json(OUT_DIR / "wave31_oil_seal_summary.json", summary)

    handoff = {
        "handoff_id": "WAVE31-OIL-SEAL-DESKTOP",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_success_claim,
        "six_digit_claim": six_digit_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "pack_id": primary["id"] if primary else None,
        "gates": summary["headline"],
        "gaps": gaps,
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
        "upstream_wave30_sealed_status": w30s.get("status"),
    }
    write_json(OUT_DIR / "wave31_oil_seal_handoff.json", handoff)

    index = {
        "tag": "WAVE31_OIL_SEAL_INDEX",
        "ts_hk": ts,
        "files": [
            "wave31_oil_seal_calibration.json",
            "wave31_oil_seal_summary.json",
            "wave31_oil_seal_handoff.json",
            "wave31_oil_seal_index.json",
        ],
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_success_claim,
        "calibration_sha256": cal_sha,
    }
    write_json(OUT_DIR / "wave31_oil_seal_index.json", index)

    print(one_liner, flush=True)
    print(f"out={OUT_DIR}", flush=True)
    return OUT_DIR


if __name__ == "__main__":
    main()
