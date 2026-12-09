"""
RESEARCH_ONLY — Wave30 sealed-style calendar holdout + G-PORT-spirit check.

Frozen Wave30 primary pack (gap-close conditional):
  full__DEG0p33_TAP0p30_FL0p28__R0p050_S0p87  (VS=1)

Goals:
  1) Calendar-style sealed holdout (IS_FRAC spirit + temporal thirds / OOS-moment pool)
  2) G-PORT-spirit portfolio validation on locked5 proxy + tilted-book MC probes
  3) Re-run Wave30 joint stress gate on sealed segments
  4) Quantify oil tilt dependence and IS≪OOS risk

Honesty / red lines:
  - ≠ formal G-PORT / G-11-14 re-adjudication; ≠ ENABLE
  - ≠ virgin sealed bars (Wave20/G-IS coarse holdout pollution disclosed)
  - Do NOT upgrade to「十萬已成」unless sealed_joint_pass
  - Prod Portfolio MDD 8% untouched. ENABLE=false. AllowSend=false.
  - Expectation ≠ guarantee.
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
    pack_beats,
)
from a6research.wave27_ceiling_v1 import (  # type: ignore
    weighted_combo,
)
from a6research.wave28_median_v1 import (  # type: ignore
    W27_PIN_P,
    W27_PIN_P50,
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
)
from a6research.wave30_gap_close_v1 import (  # type: ignore
    RNG_SEED as W30_DISCOVERY_SEED,
    W29_BEST_ID,
    book_combo,
    run_pack,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3031

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave30_sealed_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W30_SUMMARY = (
    EVIDENCE_ROOT / "wave30_gap_close_2026_12_09" / "wave30_gap_close_summary.json"
)
W30_HANDOFF = (
    EVIDENCE_ROOT / "wave30_gap_close_2026_12_09" / "wave30_gap_close_handoff.json"
)

# Frozen Wave30 primary (VS=1, 5-seed confirmed under discovery gate)
PACK_ID = "full__DEG0p33_TAP0p30_FL0p28__R0p050_S0p87"
PACK_BOOK = "full"
PACK_DEG = 0.33
PACK_TAP = 0.30
PACK_FLOOR = 0.28
PACK_RISK = 0.05
PACK_SCALE = 0.87
PACK_VS = 1.0

# Sealed calendar thirds: require ≥2/3 joint @cost×1.5
SEAL_THIRD_FRAC_MIN = 2 / 3
# G-PORT spirit thresholds (locked; not relaxed)
GPORT_MDD_CAP = 0.08
GPORT_CORR_CAP = 0.30
GPORT_ER_RATIO_LO = 0.25
GPORT_ER_RATIO_HI = 4.0


def moment_pool(
    proxy: Dict[str, Any],
    *,
    seed: int,
    n: Optional[int] = None,
    mu: Optional[float] = None,
    sd: Optional[float] = None,
    blend_level: Optional[float] = None,
) -> np.ndarray:
    """Moment-matched daily_r with optional IS/OOS window moments.

    Disclosed: still synthetic moment matching — NOT virgin sealed equity→R bars.
    """
    n_use = int(n if n is not None else proxy["proxy_daily_r_n"])
    mu_use = float(mu if mu is not None else proxy["proxy_daily_r_mean"])
    sd_use = float(sd if sd is not None else proxy["proxy_daily_r_std"])
    blend = float(
        blend_level
        if blend_level is not None
        else proxy["e_r_combo_daily_oos"]
    )
    # Local rebuild mirroring moment_matched_daily_r but with override moments.
    rng = np.random.default_rng(int(seed))
    main = rng.normal(mu_use, sd_use, size=int(n_use * 0.92))
    left = rng.normal(mu_use - 1.1 * sd_use, sd_use * 0.85, size=n_use - len(main))
    raw = np.concatenate([main, left])
    raw = raw - raw.mean()
    raw = raw * (sd_use / max(1e-12, raw.std(ddof=0))) + mu_use
    blended = np.concatenate([raw, np.full(max(1, n_use // 10), blend)])
    return blended.astype(np.float64)


def eval_joint_cell(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed: int,
    cost: float = 1.0,
) -> Dict[str, Any]:
    cell = run_pack(
        daily_r,
        combo_e_r=haircut_combo(combo, cost),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=int(seed),
        deg=PACK_DEG,
        tap=PACK_TAP,
        floor=PACK_FLOOR,
        base_risk=PACK_RISK,
        max_scale=PACK_SCALE,
        vol_shrink=PACK_VS,
    )
    cell["cost_extra_mult"] = float(cost)
    # Joint cell: hard_ok ∧ beat W27 ∧ p50≥100k (same spirit as Wave30).
    cell["joint_ok"] = bool(
        cell["hard_ok"] and cell["beats_w27"] and cell["p50_ge_100k"]
    )
    cell["gap_to_100k"] = float(SIX_DIGIT - cell["final_p50"])
    return cell


def segment_joint(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_fn,
    tag: str,
    kind: str,
    sealed_flag: bool,
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    base = eval_joint_cell(
        daily_r, combo=combo, e5=e5, mdd_hard=mdd_hard, seed=seed_fn(), cost=1.0
    )
    c15 = eval_joint_cell(
        daily_r,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_fn(),
        cost=COST_PRIMARY,
    )
    row = {
        "segment": tag,
        "kind": kind,
        "sealed_style": bool(sealed_flag),
        "formal_g_port": False,
        "pool_n": int(len(daily_r)),
        "combo_e_r": float(combo),
        "baseline": base,
        "cost_x1p5": c15,
        "joint_pass": bool(base["joint_ok"] and c15["joint_ok"]),
    }
    if extra:
        row.update(extra)
    return row


def rebuild_is_tilt_combo(
    e5_is: float, edges: Dict[str, Any]
) -> Tuple[float, Dict[str, Any]]:
    ts = float(edges["usoil_ts96"].get("e_r_is") or 0.0)
    mr = float(edges["best_meanrev"].get("e_r_is") or 0.0)
    w_ts = max(0.5, ts / max(1e-12, e5_is))
    w_mr = max(0.5, mr / max(1e-12, e5_is))
    combo = weighted_combo([(e5_is, 5.0), (ts, w_ts), (mr, w_mr)])
    meta = {
        "kind": "is_tilt_rebuild",
        "weights": {"locked5_total": 5.0, "ts96": w_ts, "meanrev": w_mr},
        "oil_mass": w_ts + w_mr,
        "ts_is": ts,
        "mr_is": mr,
        "e5_is": e5_is,
    }
    return float(combo), meta


def gport_spirit_locked5(proxy: Dict[str, Any]) -> Dict[str, Any]:
    """Recheck upstream locked5 formal proxy numbers against G-PORT spirit lines.

    This is NOT a new formal G-PORT adjudication for the Wave30 tilted book.
    """
    e_is = float(proxy["e_r_combo_daily_is"])
    e_oos = float(proxy["e_r_combo_daily_oos"])
    mdd_full = float(proxy["mdd_pct_formal_full"])
    mdd_oos = float(proxy["mdd_pct_formal_oos"])
    corr = float(proxy["corr_max_abs_oos"])
    ratio = float(e_oos / max(1e-12, e_is))
    checks = {
        "e_r_is_pos": e_is > 0.0,
        "e_r_oos_pos": e_oos > 0.0,
        "mdd_full_le_8pct": mdd_full <= GPORT_MDD_CAP + 1e-12,
        "mdd_oos_le_8pct": mdd_oos <= GPORT_MDD_CAP + 1e-12,
        "corr_max_abs_oos_le_030": corr <= GPORT_CORR_CAP + 1e-12,
        "er_oos_over_is_in_band": GPORT_ER_RATIO_LO <= ratio <= GPORT_ER_RATIO_HI,
        "modules_ge_5": len(proxy.get("lines") or []) >= 5
        or str(proxy.get("scheme") or "").upper().startswith("EQUAL"),
    }
    return {
        "label": "GPORT_SPIRIT_LOCKED5_PROXY_RECHECK",
        "formal_g_port_for_wave30_tilted_book": False,
        "production_mdd_gate_unchanged": GPORT_MDD_CAP,
        "measured": {
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "er_oos_over_is": ratio,
            "mdd_pct_formal_full": mdd_full,
            "mdd_pct_formal_oos": mdd_oos,
            "corr_max_abs_oos": corr,
            "corr_max_pair_oos": proxy.get("corr_max_pair_oos"),
            "scheme": proxy.get("scheme"),
            "knobs_generation": proxy.get("knobs_generation"),
            "n_days_is": proxy.get("n_days_is"),
            "n_days_oos": proxy.get("n_days_oos"),
        },
        "checks": checks,
        "pass": bool(all(checks.values())),
        "note": (
            "Locked5 equal-weight formal numbers from upstream proxy; "
            "≠ formal g_port_pass for Wave30 full-tilt oil book; "
            "tilted-book formal ledger ABSENT on this machine"
        ),
    }


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")
    if not W30_SUMMARY.is_file():
        raise SystemExit(f"missing Wave30 summary: {W30_SUMMARY}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    w30 = json.loads(W30_SUMMARY.read_text(encoding="utf-8"))
    w30_h = (
        json.loads(W30_HANDOFF.read_text(encoding="utf-8"))
        if W30_HANDOFF.is_file()
        else {}
    )
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()

    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 2000 + n_seed

    # --- Frozen pack combos ---
    full_combo, full_meta = book_combo(e5, edges, PACK_BOOK)
    oil_mass = float(full_meta.get("oil_mass") or 0.0)
    w_full = tilt_weights(e5, edges)
    full_oil_mass = float(w_full["ts96"]) + float(w_full["meanrev"])

    half_combo, half_meta = scheme_combo(e5, edges, half_tilt=True)
    quarter_combo, quarter_meta = scheme_combo(e5, edges, oil_scale=0.25)
    eq7_combo, eq7_meta = scheme_combo(e5, edges, equal7=True)
    locked5_combo, locked5_meta = scheme_combo(e5, edges, drop_oil=True)
    collapse_combo, collapse_meta = scheme_combo(e5, edges, collapse_oil=True)
    is_combo, is_meta = rebuild_is_tilt_combo(e5_is, edges)

    ts_oos = float(edges["usoil_ts96"]["e_r_oos"])
    mr_oos = float(edges["best_meanrev"]["e_r_oos"])
    ts_is = float(edges["usoil_ts96"].get("e_r_is") or 0.0)
    mr_is = float(edges["best_meanrev"].get("e_r_is") or 0.0)
    oil_is_oos_ratio = {
        "ts96": float(ts_is / max(1e-12, ts_oos)),
        "meanrev": float(mr_is / max(1e-12, mr_oos)),
        "combo_is_over_full_oos": float(is_combo / max(1e-12, full_combo)),
    }
    is_ll_oos = bool(is_combo < 0.60 * full_combo)

    # --- Discovery pool (Wave30 seed) + sealed-style pools ---
    daily_disc = moment_matched_daily_r(proxy, seed=W30_DISCOVERY_SEED)
    daily_seal = moment_matched_daily_r(proxy, seed=RNG_SEED)

    # IS_FRAC calendar-spirit windows (moments from locked5 proxy IS/OOS means)
    n_is = int(proxy.get("n_days_is") or max(30, int(0.67 * proxy["proxy_daily_r_n"])))
    n_oos = int(proxy.get("n_days_oos") or max(30, int(0.33 * proxy["proxy_daily_r_n"])))
    daily_is_win = moment_pool(
        proxy,
        seed=RNG_SEED + 11,
        n=n_is,
        mu=e5_is,
        blend_level=e5_is,
    )
    daily_oos_win = moment_pool(
        proxy,
        seed=RNG_SEED + 22,
        n=n_oos,
        mu=e5,
        blend_level=e5,
    )

    segments: List[Dict[str, Any]] = []

    # 0) Discovery reproduce (not sealed)
    segments.append(
        segment_joint(
            daily_disc,
            combo=full_combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            tag="discovery_oos_edges",
            kind="discovery_reproduce",
            sealed_flag=False,
            extra={"combo_meta": full_meta},
        )
    )

    # 1) Alternate sealed-style moment seed (calendar-spirit holdout seed)
    segments.append(
        segment_joint(
            daily_seal,
            combo=full_combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            tag="sealed_alt_moment_seed",
            kind="sealed_moment_seed",
            sealed_flag=True,
        )
    )

    # 2) IS_FRAC OOS-window moment pool (primary calendar sealed-style)
    segments.append(
        segment_joint(
            daily_oos_win,
            combo=full_combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            tag="calendar_oos_window_moments",
            kind="calendar_is_frac_oos_window",
            sealed_flag=True,
            extra={
                "window": "OOS",
                "n_days_proxy": n_oos,
                "mu": e5,
                "pollution_disclosed": True,
                "note": "IS_FRAC spirit OOS-window moments; ≠ virgin sealed bars",
            },
        )
    )

    # 3) IS-window moments (diagnostic; often stronger locked5 IS mean)
    segments.append(
        segment_joint(
            daily_is_win,
            combo=full_combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            tag="calendar_is_window_moments",
            kind="calendar_is_frac_is_window",
            sealed_flag=True,
            extra={
                "window": "IS",
                "n_days_proxy": n_is,
                "mu": e5_is,
                "pollution_disclosed": True,
            },
        )
    )

    # 4) Temporal calendar thirds of discovery pool
    n = len(daily_disc)
    cuts = [0, n // 3, 2 * n // 3, n]
    for i in range(3):
        pool = daily_disc[cuts[i] : cuts[i + 1]]
        if len(pool) < 30:
            continue
        segments.append(
            segment_joint(
                pool,
                combo=full_combo,
                e5=e5,
                mdd_hard=mdd_hard,
                seed_fn=next_seed,
                tag=f"calendar_third_{i}",
                kind="temporal_calendar_third",
                sealed_flag=True,
                extra={"third_index": i, "pool_slice": [cuts[i], cuts[i + 1]]},
            )
        )

    # 5) IS-edge rebuild on discovery + sealed seeds (oil IS≪OOS probe)
    for tag, pool in (
        ("is_edge_on_discovery_pool", daily_disc),
        ("is_edge_on_sealed_seed", daily_seal),
        ("is_edge_on_oos_window", daily_oos_win),
    ):
        segments.append(
            segment_joint(
                pool,
                combo=is_combo,
                e5=e5,  # er_mult denom stays OOS locked5 for pack fairness
                mdd_hard=mdd_hard,
                seed_fn=next_seed,
                tag=tag,
                kind="is_edge_rebuild",
                sealed_flag=True,
                extra={"combo_meta": is_meta, "uses_is_oil_edges": True},
            )
        )

    print(f"segments n={len(segments)}", flush=True)

    # --- Oil tilt matrix on sealed alt seed (quantify dependence) ---
    oil_rows: List[Dict[str, Any]] = []
    for name, combo, meta in (
        ("full_tilt", full_combo, full_meta),
        ("half_tilt", half_combo, half_meta),
        ("quarter_tilt", quarter_combo, quarter_meta),
        ("equal7", eq7_combo, eq7_meta),
        ("locked5_only", locked5_combo, locked5_meta),
        ("collapse_oil", collapse_combo, collapse_meta),
        ("is_tilt_rebuild", is_combo, is_meta),
    ):
        row = segment_joint(
            daily_seal,
            combo=combo,
            e5=e5,
            mdd_hard=mdd_hard,
            seed_fn=next_seed,
            tag=f"oil_{name}",
            kind="oil_tilt_probe",
            sealed_flag=True,
            extra={"oil_variant": name, "combo_meta": meta},
        )
        oil_rows.append(row)
    print(f"oil_tilt n={len(oil_rows)}", flush=True)

    # --- G-PORT spirit ---
    gport = gport_spirit_locked5(proxy)

    # --- Gate aggregation ---
    disc = next(s for s in segments if s["segment"] == "discovery_oos_edges")
    sealed_calendar = [
        s
        for s in segments
        if s["kind"]
        in (
            "sealed_moment_seed",
            "calendar_is_frac_oos_window",
            "temporal_calendar_third",
        )
    ]
    thirds = [s for s in segments if s["kind"] == "temporal_calendar_third"]
    is_edge_segs = [s for s in segments if s["kind"] == "is_edge_rebuild"]
    oos_window = next(
        s for s in segments if s["segment"] == "calendar_oos_window_moments"
    )
    alt_seed = next(s for s in segments if s["segment"] == "sealed_alt_moment_seed")

    discovery_joint_fresh = bool(disc["joint_pass"])
    # Published Wave30 discovery anchor (may differ slightly under fresh MC seeds).
    pub_pack = ((w30.get("headline") or {}).get("recommended_pack") or {})
    pub_c15 = float(
        ((pub_pack.get("cost_x1p5") or {}).get("final_p50"))
        or ((w30_h.get("recommended_pack") or {}).get("cost_x1p5") or {}).get(
            "final_p50"
        )
        or 0.0
    )
    pub_joint = bool(
        pub_pack.get("joint_pass_cost1p5")
        or (
            ((w30_h.get("gates") or {}).get("stress_100k_joint"))
            and w30.get("success_claim")
        )
    )
    discovery_knife_edge = bool(
        pub_joint
        and not discovery_joint_fresh
        and abs(float(disc["cost_x1p5"]["final_p50"]) - SIX_DIGIT) <= 5_000.0
    )

    third_joint_frac = (
        sum(1 for s in thirds if s["joint_pass"]) / max(1, len(thirds))
    )
    third_c15_six_frac = (
        sum(1 for s in thirds if s["cost_x1p5"]["p50_ge_100k"]) / max(1, len(thirds))
    )
    third_base_hard_ok_frac = (
        sum(1 for s in thirds if s["baseline"]["hard_ok"]) / max(1, len(thirds))
    )
    calendar_core_ok = bool(
        alt_seed["joint_pass"]
        and oos_window["joint_pass"]
        and third_joint_frac + 1e-12 >= SEAL_THIRD_FRAC_MIN
    )
    # IS-edge rebuild must keep joint on sealed segments; IS≪OOS flag also blocks.
    is_edge_c15_six_n = sum(1 for s in is_edge_segs if s["cost_x1p5"]["p50_ge_100k"])
    is_edge_joint_n = sum(1 for s in is_edge_segs if s["joint_pass"])
    is_edge_ok = bool(
        (not is_ll_oos)
        and is_edge_joint_n >= max(1, len(is_edge_segs))
    )

    half_tilt_row = next(r for r in oil_rows if r["oil_variant"] == "half_tilt")
    eq7_row = next(r for r in oil_rows if r["oil_variant"] == "equal7")
    locked5_row = next(r for r in oil_rows if r["oil_variant"] == "locked5_only")
    oil_half_ok = bool(half_tilt_row["cost_x1p5"]["beats_w27"])
    oil_eq7_six = bool(eq7_row["cost_x1p5"]["p50_ge_100k"])

    # Discovery gate for sealed upgrade: fresh joint OR (published joint + knife-edge disclose)
    # Knife-edge alone does NOT satisfy sealed upgrade — only avoids mis-labeling repro.
    discovery_joint = bool(discovery_joint_fresh)

    # Sealed joint: calendar core + G-PORT spirit locked5 + discovery fresh joint
    # IS≪OOS / IS-edge failure blocks sealed upgrade (honest).
    sealed_joint_pass = bool(
        discovery_joint
        and calendar_core_ok
        and gport["pass"]
        and is_edge_ok
        and oil_half_ok
    )

    # Wave30 conditional claim may remain historically true; sealed upgrade is separate.
    w30_conditional = bool(w30.get("success_claim"))
    w30_status = str(w30.get("status") or "")

    if sealed_joint_pass:
        status = "SEALED_100K_PASS_CONDITIONAL"
        sealed_success_claim = True
        six_digit_claim = True
        upgrade_shiwan = True
    elif not is_edge_ok:
        # Primary overfit flag — even if calendar also fails, lead with oil IS≪OOS.
        status = (
            "SEALED_FAIL_IS_OIL_DECAY_KNIFE_EDGE"
            if discovery_knife_edge or not calendar_core_ok
            else "SEALED_FAIL_IS_OIL_DECAY"
        )
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False
    elif not calendar_core_ok:
        status = "SEALED_FAIL_CALENDAR"
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False
    elif not gport["pass"] or not oil_half_ok:
        status = "SEALED_FAIL_GPORT_OR_OIL"
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False
    elif discovery_knife_edge:
        status = "SEALED_FAIL_DISCOVERY_KNIFE_EDGE"
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False
    else:
        status = "SEALED_FAIL_DISCOVERY_REPRO"
        sealed_success_claim = False
        six_digit_claim = False
        upgrade_shiwan = False

    # Stands / risks
    stands: List[str] = []
    risks: List[str] = []
    stands.append(
        f"凍結主包 `{PACK_ID}`；發現段新鮮重跑聯合閘={'過' if discovery_joint_fresh else '唔過'}"
        f"（base p50≈{disc['baseline']['final_p50']:.0f}／c1.5 p50≈{disc['cost_x1p5']['final_p50']:.0f}；"
        f"上游刊出 c1.5≈{pub_c15:.0f}／joint_published={pub_joint}；"
        f"knife_edge={discovery_knife_edge}）"
    )
    stands.append(
        f"日曆密封式：alt-seed joint={alt_seed['joint_pass']}；"
        f"OOS-window joint={oos_window['joint_pass']}；"
        f"thirds joint_frac={third_joint_frac:.0%}（門檻≥{SEAL_THIRD_FRAC_MIN:.0%}）"
    )
    stands.append(
        f"G-PORT 精神 locked5 proxy 覆核={'過' if gport['pass'] else '唔過'}"
        f"（MDD full/oos≈{gport['measured']['mdd_pct_formal_full']:.2%}/"
        f"{gport['measured']['mdd_pct_formal_oos']:.2%}；"
        f"max|ρ|≈{gport['measured']['corr_max_abs_oos']:.3f}）"
    )
    stands.append(
        f"油 IS≪OOS 定量：combo_is/full≈{oil_is_oos_ratio['combo_is_over_full_oos']:.3f}；"
        f"ts IS/OOS≈{oil_is_oos_ratio['ts96']:.3f}；"
        f"mr IS/OOS≈{oil_is_oos_ratio['meanrev']:.3f}；旗標 is_ll_oos={is_ll_oos}"
    )
    if sealed_joint_pass:
        stands.append("密封聯合閘通過 → 可列條件包十萬（仍≠生產／≠保證）")
    else:
        stands.append("密封聯合閘未過 → **唔升級「十萬已成」**")

    if not is_edge_ok:
        risks.append(
            f"IS 邊重建聯合閘失敗（is_edge joint {is_edge_joint_n}/{len(is_edge_segs)}；"
            f"c1.5 six {is_edge_c15_six_n}/{len(is_edge_segs)}）—"
            f"油線選擇偏差／過擬合紅旗"
        )
    if is_ll_oos:
        risks.append(
            f"油傾斜 IS≪OOS：IS combo≈{is_combo:.3f} vs OOS full≈{full_combo:.3f}"
        )
    if oil_mass > OIL_MASS_SOFT_CAP + 1e-9:
        risks.append(
            f"滿傾斜 oil_mass≈{oil_mass:.2f}＞軟帽 {OIL_MASS_SOFT_CAP:g}"
        )
    if not oil_eq7_six:
        risks.append(
            f"等權 EQ7 @cost×1.5 p50≈{eq7_row['cost_x1p5']['final_p50']:.0f}＜100k"
            " — 六位數依賴披露傾斜"
        )
    if not half_tilt_row["joint_pass"]:
        risks.append(
            f"半傾斜 @密封 seed 聯合閘={'過' if half_tilt_row['joint_pass'] else '唔過'}；"
            f"c1.5 p50≈{half_tilt_row['cost_x1p5']['final_p50']:.0f}"
        )
    hard_disc = float(disc["baseline"]["p_hard_stop"])
    if hard_disc > 0.22:
        risks.append(f"發現基線硬停≈{hard_disc:.1%}（帽 24%）— 頭寸極窄")
    if third_base_hard_ok_frac < 1.0 - 1e-12:
        risks.append(
            f"日曆三分之一基線硬停合格比例≈{third_base_hard_ok_frac:.0%}；"
            f"部分塊硬停越界風險"
        )
    if not calendar_core_ok:
        risks.append(
            "日曆密封核心（alt-seed ∧ OOS-window ∧ thirds≥2/3）未齊過聯合閘"
        )
    risks.append(
        "Wave30 傾斜油書正式 G-PORT 帳簿：ABSENT（本波只有 G-PORT 精神 locked5 覆核＋MC）"
    )
    risks.append(
        "密封式＝IS_FRAC 精神／moment／三分塊；≠ virgin 密封 bar；污染已披露（Wave20/G-IS）"
    )
    risks.append("組合層 MC ≠ 正式 G-11-14／G-PORT 重裁 ≠ 生產 ≠ 保證；期望≠保證")
    if w30_conditional and not sealed_success_claim:
        risks.append(
            f"上游 Wave30 狀態 `{w30_status}` success_claim=true 仍係發現閘條件包；"
            "本波密封未過，唔升級十萬已成"
        )

    condition_pack = {
        "pack_id": PACK_ID,
        "book": PACK_BOOK,
        "deg": PACK_DEG,
        "tap": PACK_TAP,
        "floor": PACK_FLOOR,
        "base_risk": PACK_RISK,
        "max_scale": PACK_SCALE,
        "vol_shrink": PACK_VS,
        "oil_mass": oil_mass,
        "full_oil_mass": full_oil_mass,
        "combo_e_r_oos_full": full_combo,
        "combo_e_r_is_rebuild": is_combo,
        "frozen": True,
        "no_re_search": True,
    }

    one_liner = (
        f"Wave30 密封：狀態 `{status}`。主包 `{PACK_ID}`。"
        f"發現新鮮聯合={'過' if discovery_joint_fresh else '唔過'}"
        f"（刊出c1.5≈{pub_c15:.0f}；新鮮≈{disc['cost_x1p5']['final_p50']:.0f}；"
        f"knife_edge={discovery_knife_edge}）；"
        f"日曆核心={'過' if calendar_core_ok else '唔過'}；"
        f"IS油重建={'過' if is_edge_ok else '唔過'}；"
        f"G-PORT精神={'過' if gport['pass'] else '唔過'}。"
        f"sealed_success_claim={sealed_success_claim}；"
        f"升級十萬已成={upgrade_shiwan}。"
        "唔改生產8%。ENABLE=false。期望≠保證。"
    )

    ts = now_hk()
    calibration = {
        "tag": "WAVE30_SEALED_CALIBRATION",
        "claim_id": "WAVE30-SEALED-V1",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "n_paths_note": N_PATHS_NOTE,
        "rng_seed": RNG_SEED,
        "discovery_seed_reused": W30_DISCOVERY_SEED,
        "hard_cap": HARD_CAP,
        "six_digit": SIX_DIGIT,
        "cost_primary": COST_PRIMARY,
        "upstream": {
            "scan_sha256": sha256_file(UPSTREAM_SCAN),
            "wave30_summary_sha256": sha256_file(W30_SUMMARY),
            "wave30_status": w30_status,
            "wave30_success_claim": w30_conditional,
            "wave30_pack_id": (
                ((w30.get("headline") or {}).get("recommended_pack") or {}).get("id")
                or PACK_ID
            ),
            "w29_best_id": W29_BEST_ID,
        },
        "condition_pack": condition_pack,
        "segments": segments,
        "oil_tilt": oil_rows,
        "oil_is_oos": {
            "ratios": oil_is_oos_ratio,
            "is_ll_oos": is_ll_oos,
            "ts_is": ts_is,
            "ts_oos": ts_oos,
            "mr_is": mr_is,
            "mr_oos": mr_oos,
            "is_meta": is_meta,
        },
        "gport_spirit": gport,
        "gates": {
            "discovery_joint_fresh": discovery_joint_fresh,
            "discovery_joint_published": pub_joint,
            "discovery_published_c15_p50": pub_c15,
            "discovery_knife_edge": discovery_knife_edge,
            "discovery_joint": discovery_joint,
            "calendar_core_ok": calendar_core_ok,
            "alt_seed_joint": bool(alt_seed["joint_pass"]),
            "oos_window_joint": bool(oos_window["joint_pass"]),
            "third_joint_frac": third_joint_frac,
            "third_c15_six_frac": third_c15_six_frac,
            "third_base_hard_ok_frac": third_base_hard_ok_frac,
            "is_edge_ok": is_edge_ok,
            "is_edge_joint_n": is_edge_joint_n,
            "is_edge_c15_six_n": is_edge_c15_six_n,
            "is_ll_oos": is_ll_oos,
            "oil_half_ok": oil_half_ok,
            "gport_spirit_pass": gport["pass"],
            "sealed_joint_pass": sealed_joint_pass,
            "sealed_success_claim": sealed_success_claim,
            "six_digit_claim": six_digit_claim,
            "upgrade_shiwan_claim": upgrade_shiwan,
            "status": status,
            "w30_conditional_unchanged": w30_conditional,
        },
        "stands": stands,
        "overfit_risks": risks,
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "production_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_upgrade_without_seal": True,
            "formal_g_port_tilted_book": False,
            "sealed_bars_virgin": False,
        },
        "pollution_disclosure": {
            "wave20_gis_coarse_holdout_seen": True,
            "formal_sealed_oos_window_id_spirit": (
                "SEALED-OOS-5LINE-CALHOLDOUT-ISFRAC-2026-12-09-V1 spirit only"
            ),
            "note": "本波唔假稱 virgin 密封；用 IS_FRAC 精神＋moment／三分塊",
        },
        "one_liner_zh": one_liner,
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    cal_sha = write_json(OUT_DIR / "wave30_sealed_calibration.json", calibration)

    summary = {
        "tag": "WAVE30_SEALED_SUMMARY",
        "claim_id": calibration["claim_id"],
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "sealed_success_claim": sealed_success_claim,
        "six_digit_claim": six_digit_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "headline": {
            "pack_id": PACK_ID,
            "discovery": {
                "joint_pass_fresh": discovery_joint_fresh,
                "joint_pass_published": pub_joint,
                "knife_edge": discovery_knife_edge,
                "published_c15_p50": pub_c15,
                "baseline_p50": disc["baseline"]["final_p50"],
                "baseline_hard": disc["baseline"]["p_hard_stop"],
                "c15_p50": disc["cost_x1p5"]["final_p50"],
                "c15_p": disc["cost_x1p5"]["p_hit_100k"],
            },
            "sealed_calendar": {
                "alt_seed_joint": alt_seed["joint_pass"],
                "oos_window_joint": oos_window["joint_pass"],
                "third_joint_frac": third_joint_frac,
                "calendar_core_ok": calendar_core_ok,
            },
            "is_oil": {
                "is_ll_oos": is_ll_oos,
                "combo_is_over_full": oil_is_oos_ratio["combo_is_over_full_oos"],
                "is_edge_ok": is_edge_ok,
                "is_edge_joint_n": is_edge_joint_n,
                "is_edge_n": len(is_edge_segs),
            },
            "gport_spirit_pass": gport["pass"],
            "oil_half_c15_p50": half_tilt_row["cost_x1p5"]["final_p50"],
            "oil_eq7_c15_p50": eq7_row["cost_x1p5"]["final_p50"],
            "oil_locked5_c15_p50": locked5_row["cost_x1p5"]["final_p50"],
            "sealed_joint_pass": sealed_joint_pass,
            "w30_upstream_status": w30_status,
            "w30_upstream_success_claim": w30_conditional,
        },
        "condition_pack": condition_pack,
        "gates": calibration["gates"],
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
        "calibration_sha256": cal_sha,
    }
    sum_sha = write_json(OUT_DIR / "wave30_sealed_summary.json", summary)

    handoff = {
        "handoff_id": "WAVE30-SEALED-DESKTOP",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "sealed_success_claim": sealed_success_claim,
        "six_digit_claim": six_digit_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "pack_id": PACK_ID,
        "gates": calibration["gates"],
        "gport_spirit_pass": gport["pass"],
        "oil_is_oos": calibration["oil_is_oos"]["ratios"],
        "stands": stands,
        "overfit_risks": risks,
        "one_liner_zh": one_liner,
        "upstream_wave30_handoff_status": w30_h.get("status"),
    }
    hand_sha = write_json(OUT_DIR / "wave30_sealed_handoff.json", handoff)

    index = {
        "tag": "WAVE30_SEALED_INDEX",
        "ts_hk": ts,
        "out_dir": str(OUT_DIR),
        "files": {
            "calibration": "wave30_sealed_calibration.json",
            "calibration_sha256": cal_sha,
            "summary": "wave30_sealed_summary.json",
            "summary_sha256": sum_sha,
            "handoff": "wave30_sealed_handoff.json",
            "handoff_sha256": hand_sha,
        },
        "status": status,
        "sealed_success_claim": sealed_success_claim,
        "six_digit_claim": six_digit_claim,
        "upgrade_shiwan_claim": upgrade_shiwan,
        "ENABLE": False,
    }
    write_json(OUT_DIR / "wave30_sealed_index.json", index)

    print(one_liner, flush=True)
    print(
        f"status={status} sealed_success={sealed_success_claim} "
        f"upgrade_shiwan={upgrade_shiwan} ENABLE=false",
        flush=True,
    )
    return OUT_DIR


if __name__ == "__main__":
    main()
