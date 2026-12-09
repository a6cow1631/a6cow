"""
RESEARCH_ONLY — Wave32 fold non-oil passers into combo + joint stress/seal retest.

If Wave32 WF has passers:
  - Build equal/tilt books with non-oil edge replacing or stacking vs oil edges
  - Retest discovery joint stress gate (baseline hard≤24% ∧ beat W27 ∧ p50≥100k; ×1.5 same)
  - Retest sealed calendar core (alt-seed ∧ OOS-window ∧ thirds≥2/3)
  - success_claim only if BOTH stress joint AND seal core improve/pass vs W31

If ABSENT:
  - Honest record; success_claim=false; no「十萬已成」

ENABLE=false. AllowSend=false. Prod 8% untouched. Expectation ≠ guarantee.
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
    SIX_DIGIT,
)
from a6research.wave30_gap_close_v1 import (  # type: ignore
    run_pack,
)
from a6research.wave30_sealed_v1 import (  # type: ignore
    SEAL_THIRD_FRAC_MIN,
    gport_spirit_locked5,
    moment_pool,
    segment_joint,
)

N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3232

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "wave32_nonoil_2026_12_09"

UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W31_HANDOFF = EVIDENCE_ROOT / "wave31_oil_seal_2026_12_09" / "wave31_oil_seal_handoff.json"
W32_WF_HANDOFF = OUT_DIR / "wave32_nonoil_handoff.json"

# Frozen W30 discovery pack (VS=1) used as stress/seal process layer
PACK_DEG, PACK_TAP, PACK_FLOOR = 0.33, 0.30, 0.28
PACK_RISK, PACK_SCALE, PACK_VS = 0.05, 0.87, 1.0

# W31 nearest honest oil-reduced hard-ok pin (not a success claim)
W31_NEAREST_C15 = 91960.60066732686
W31_NEAREST_GAP = 8039.399332673143
W31_CALENDAR_CORE = False


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def nonoil_combo(
    e5: float,
    edges: Dict[str, Any],
    nonoil: Dict[str, Any],
    *,
    mode: str,
) -> Tuple[float, Dict[str, Any]]:
    """Build combo E_R with measured non-oil edge under disclosed accounting."""
    no_oos = float(nonoil["e_r_oos"])
    no_is = float(nonoil.get("e_r_is") or no_oos)
    ts = float(edges["usoil_ts96"]["e_r_oos"])
    mr = float(edges["best_meanrev"]["e_r_oos"])
    w = tilt_weights(e5, edges)
    w_ts = float(w["ts96"])
    w_mr = float(w["meanrev"])
    # Non-oil tilt mass mirrors how oil lines get mass vs locked5
    w_no = max(0.5, no_oos / max(1e-12, e5))

    meta: Dict[str, Any] = {
        "mode": mode,
        "nonoil_cell": nonoil.get("cell_id"),
        "nonoil_symbol": nonoil.get("symbol"),
        "nonoil_family": nonoil.get("family"),
        "nonoil_e_r_oos": no_oos,
        "nonoil_e_r_is": no_is,
        "oil_mass_full": w_ts + w_mr,
    }

    if mode == "eq6_replace_oil":
        # locked5 + non-oil only (drop both oil lines)
        combo = (5.0 * e5 + no_oos) / 6.0
        meta["kind"] = "EQ6_LOCKED5_PLUS_NONOIL"
        meta["weights"] = {"locked5_total": 5.0, "nonoil": 1.0}
        meta["oil_mass"] = 0.0
        return combo, meta

    if mode == "eq7_stack_nonoil":
        # locked5 + ts96 + meanrev + nonoil (1/8? no — equal 1/7 with oil collapse to one? )
        # Honest: locked5 + best oil (ts) + nonoil as 1/7
        combo = (5.0 * e5 + ts + no_oos) / 7.0
        meta["kind"] = "EQ7_LOCKED5_TS96_NONOIL"
        meta["weights"] = {"locked5_total": 5.0, "ts96": 1.0, "nonoil": 1.0}
        meta["oil_mass"] = 1.0
        return combo, meta

    if mode == "tilt_replace_meanrev":
        # Keep ts96 tilt; replace meanrev oil slot with non-oil
        combo = weighted_combo([(e5, 5.0), (ts, w_ts), (no_oos, w_no)])
        meta["kind"] = "TILT_TS96_PLUS_NONOIL"
        meta["weights"] = {"locked5_total": 5.0, "ts96": w_ts, "nonoil": w_no}
        meta["oil_mass"] = w_ts
        return combo, meta

    if mode == "tilt_full_plus_nonoil":
        combo = weighted_combo([(e5, 5.0), (ts, w_ts), (mr, w_mr), (no_oos, w_no)])
        meta["kind"] = "TILT_FULL_OIL_PLUS_NONOIL"
        meta["weights"] = {
            "locked5_total": 5.0,
            "ts96": w_ts,
            "meanrev": w_mr,
            "nonoil": w_no,
        }
        meta["oil_mass"] = w_ts + w_mr
        return combo, meta

    if mode == "tilt_nonoil_only":
        combo = weighted_combo([(e5, 5.0), (no_oos, w_no)])
        meta["kind"] = "TILT_LOCKED5_NONOIL"
        meta["weights"] = {"locked5_total": 5.0, "nonoil": w_no}
        meta["oil_mass"] = 0.0
        return combo, meta

    raise ValueError(f"unknown mode {mode}")


def eval_pack_pair(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_base: int,
) -> Dict[str, Any]:
    base = run_pack(
        daily_r,
        combo_e_r=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_base,
        deg=PACK_DEG,
        tap=PACK_TAP,
        floor=PACK_FLOOR,
        base_risk=PACK_RISK,
        max_scale=PACK_SCALE,
        vol_shrink=PACK_VS,
    )
    c15 = run_pack(
        daily_r,
        combo_e_r=haircut_combo(combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_base + 17,
        deg=PACK_DEG,
        tap=PACK_TAP,
        floor=PACK_FLOOR,
        base_risk=PACK_RISK,
        max_scale=PACK_SCALE,
        vol_shrink=PACK_VS,
    )
    joint = bool(
        base["hard_ok"]
        and base["beats_w27"]
        and base["p50_ge_100k"]
        and c15["hard_ok"]
        and c15["beats_w27"]
        and c15["p50_ge_100k"]
    )
    return {
        "combo_e_r": float(combo),
        "baseline": base,
        "cost_x1p5": c15,
        "joint_pass": joint,
        "gap_c15": float(SIX_DIGIT - c15["final_p50"]),
    }


def calendar_core(
    proxy: Dict[str, Any],
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed0: int,
) -> Dict[str, Any]:
    """Sealed calendar core: alt-seed ∧ OOS-window ∧ thirds≥2/3 (same spirit as W30)."""
    ctr = {"n": 0}

    def seed_fn() -> int:
        ctr["n"] += 1
        return int(seed0 + 1009 * ctr["n"])

    discovery = moment_matched_daily_r(proxy, seed=seed0)
    alt = moment_pool(proxy, seed=seed0 + 777)
    # OOS-window moments: shorter / OOS-mean pressure (same disclosed spirit)
    oos_mu = float(proxy.get("proxy_daily_r_mean_oos") or proxy["proxy_daily_r_mean"])
    oos_sd = float(proxy.get("proxy_daily_r_std_oos") or proxy["proxy_daily_r_std"])
    oos_n = max(80, int(proxy["proxy_daily_r_n"] * 0.35))
    oos_win = moment_pool(proxy, seed=seed0 + 888, n=oos_n, mu=oos_mu, sd=oos_sd)

    seg_alt = segment_joint(
        alt,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="alt_moment_seed",
        kind="sealed_alt_seed",
        sealed_flag=True,
    )
    seg_oos = segment_joint(
        oos_win,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="oos_window_moments",
        kind="sealed_oos_window",
        sealed_flag=True,
    )

    # thirds of discovery pool
    n = len(discovery)
    cuts = [0, n // 3, 2 * n // 3, n]
    thirds = []
    for i in range(3):
        chunk = discovery[cuts[i] : cuts[i + 1]]
        thirds.append(
            segment_joint(
                chunk,
                combo=combo,
                e5=e5,
                mdd_hard=mdd_hard,
                seed_fn=seed_fn,
                tag=f"calendar_third_{i}",
                kind="sealed_third",
                sealed_flag=True,
            )
        )
    third_pass_n = sum(1 for t in thirds if t.get("joint_pass"))
    thirds_ok = third_pass_n / 3.0 >= SEAL_THIRD_FRAC_MIN - 1e-12
    core_ok = bool(seg_alt.get("joint_pass") and seg_oos.get("joint_pass") and thirds_ok)

    # discovery fresh joint (knife-edge probe)
    disc = segment_joint(
        discovery,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="discovery_fresh",
        kind="discovery_rerun",
        sealed_flag=False,
    )

    return {
        "calendar_core_ok": core_ok,
        "alt_seed_pass": bool(seg_alt.get("joint_pass")),
        "oos_window_pass": bool(seg_oos.get("joint_pass")),
        "thirds_pass_n": third_pass_n,
        "thirds_ok": thirds_ok,
        "discovery_joint": bool(disc.get("joint_pass")),
        "discovery_c15_p50": float(disc["cost_x1p5"]["final_p50"]),
        "discovery_gap": float(SIX_DIGIT - disc["cost_x1p5"]["final_p50"]),
        "segments": {
            "alt": seg_alt,
            "oos_window": seg_oos,
            "thirds": thirds,
            "discovery": disc,
        },
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")
    if not W32_WF_HANDOFF.is_file():
        raise SystemExit(f"missing Wave32 WF handoff: {W32_WF_HANDOFF}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()
    w32 = load_json(W32_WF_HANDOFF)
    w31 = load_json(W31_HANDOFF)

    passers: List[Dict[str, Any]] = list(w32.get("passers") or [])
    # Safety: drop any USOIL that slipped in
    passers = [p for p in passers if str(p.get("symbol", "")).upper() != "USOIL"]

    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    gport = gport_spirit_locked5(proxy)

    # Baseline oil-full control under same process layer (honesty anchor)
    full_combo, full_meta = scheme_combo(e5, edges, oil_scale=1.0)
    baseline_full = eval_pack_pair(
        daily_r, combo=full_combo, e5=e5, mdd_hard=mdd_hard, seed_base=RNG_SEED + 3
    )
    baseline_full_seal = calendar_core(
        proxy, combo=full_combo, e5=e5, mdd_hard=mdd_hard, seed0=RNG_SEED + 30
    )

    fold_rows: List[Dict[str, Any]] = []
    best_row: Optional[Dict[str, Any]] = None

    modes = [
        "eq6_replace_oil",
        "tilt_nonoil_only",
        "tilt_replace_meanrev",
        "eq7_stack_nonoil",
        "tilt_full_plus_nonoil",
    ]

    if passers:
        # Rank by OOS E_R; fold top 3
        ranked = sorted(passers, key=lambda p: float(p["e_r_oos"]), reverse=True)[:3]
        for pi, p in enumerate(ranked):
            for mode in modes:
                combo, meta = nonoil_combo(e5, edges, p, mode=mode)
                stress = eval_pack_pair(
                    daily_r,
                    combo=combo,
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed_base=RNG_SEED + 100 + 17 * pi + modes.index(mode),
                )
                seal = calendar_core(
                    proxy,
                    combo=combo,
                    e5=e5,
                    mdd_hard=mdd_hard,
                    seed0=RNG_SEED + 500 + 31 * pi + 7 * modes.index(mode),
                )
                # IS structure probe for non-oil line
                is_ratio = None
                if float(p.get("e_r_oos") or 0) > 0:
                    is_ratio = float(p.get("e_r_is") or 0.0) / float(p["e_r_oos"])
                stress_improved = bool(
                    stress["joint_pass"]
                    or (
                        stress["cost_x1p5"]["final_p50"] > W31_NEAREST_C15 + 500
                        and stress["baseline"]["hard_ok"]
                        and stress["cost_x1p5"]["hard_ok"]
                    )
                )
                seal_improved = bool(
                    seal["calendar_core_ok"]
                    or (
                        (seal["alt_seed_pass"] or seal["oos_window_pass"])
                        and not W31_CALENDAR_CORE
                        and seal["discovery_c15_p50"] > W31_NEAREST_C15
                    )
                )
                # Strict success: BOTH must pass gates (not merely improve)
                both_pass = bool(stress["joint_pass"] and seal["calendar_core_ok"])
                row = {
                    "id": f"{p['cell_id']}__{mode}",
                    "passer": {
                        "cell_id": p["cell_id"],
                        "symbol": p["symbol"],
                        "family": p["family"],
                        "e_r_oos": p["e_r_oos"],
                        "e_r_is": p.get("e_r_is"),
                        "n_is": p.get("n_is"),
                        "evidence_sha256": p.get("evidence_sha256"),
                    },
                    "mode": mode,
                    "combo_meta": meta,
                    "combo_e_r": float(combo),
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
                    "nonoil_is_ratio": is_ratio,
                    "stress_joint_pass": stress["joint_pass"],
                    "seal_core_pass": seal["calendar_core_ok"],
                    "stress_improved_vs_w31": stress_improved,
                    "seal_improved_vs_w31": seal_improved,
                    "both_gates_pass": both_pass,
                    "claim_eligible": both_pass,
                }
                fold_rows.append(row)
                if best_row is None:
                    best_row = row
                else:
                    # Prefer both_pass; else higher c15 p50 under dual hard_ok
                    def _key(r: Dict[str, Any]) -> Tuple:
                        return (
                            1 if r["both_gates_pass"] else 0,
                            1 if r["stress_joint_pass"] else 0,
                            1 if r["seal_core_pass"] else 0,
                            float(r["stress"]["cost_x1p5"]["final_p50"]),
                        )

                    if _key(row) > _key(best_row):
                        best_row = row

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])

    if not passers:
        status = "NONOIL_ABSENT_MEASURED"
        success_claim = False
        distance_zh = (
            "非油真 bar 新線 WF 0 passer（ABSENT_MEASURED）；"
            "唔摺入；聯合抗壓／密封唔升級；W31 最近針仍≈92k。"
        )
    elif n_both > 0:
        status = "NONOIL_STRESS_SEAL_PASS"
        success_claim = True
        distance_zh = (
            f"非油 passer 摺入後聯合抗壓＋密封同時過閘（n_both={n_both}）；"
            "先可報 success_claim（仍 RESEARCH_ONLY ≠ 生產）。"
        )
    elif n_joint > 0 or n_seal > 0:
        status = "NONOIL_PARTIAL_GATE"
        success_claim = False
        distance_zh = (
            f"有非油 passer，但抗壓聯合={n_joint}／密封核心={n_seal}／雙過={n_both}；"
            "未同時過 → 唔升級十萬。"
        )
    else:
        status = "NONOIL_FOLD_FAIL_GATES"
        success_claim = False
        best_c15 = (
            float(best_row["stress"]["cost_x1p5"]["final_p50"]) if best_row else None
        )
        distance_zh = (
            f"有非油 passer 但摺入後抗壓＋密封皆未過；"
            f"最佳 c1.5≈{best_c15:.0f}" if best_c15 is not None else
            "有非油 passer 但摺入後抗壓＋密封皆未過。"
        )

    sealed_joint = bool(best_row and best_row["both_gates_pass"])
    upgrade = bool(success_claim and sealed_joint)

    summary = {
        "tag": "WAVE32_NONOIL_SUMMARY",
        "claim_id": "WAVE32-NONOIL-V1",
        "ts_hk": now_hk(),
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_joint,
        "six_digit_claim": bool(upgrade),
        "upgrade_shiwan_claim": bool(upgrade),
        "n_paths_note": N_PATHS_NOTE,
        "wf": {
            "n_books": w32.get("n_books"),
            "n_passers": len(passers),
            "non_oil_edge_status": w32.get("non_oil_edge_status"),
            "passers": [
                {
                    "cell_id": p["cell_id"],
                    "symbol": p["symbol"],
                    "family": p["family"],
                    "e_r_oos": p["e_r_oos"],
                    "e_r_is": p.get("e_r_is"),
                    "n_is": p.get("n_is"),
                }
                for p in passers
            ],
            "near_misses": (w32.get("near_misses") or [])[:5],
        },
        "baseline_full_oil": {
            "combo_meta": full_meta,
            "combo_e_r": float(full_combo),
            "stress": baseline_full,
            "seal_core": baseline_full_seal["calendar_core_ok"],
            "seal_discovery_c15": baseline_full_seal["discovery_c15_p50"],
        },
        "gport_spirit_locked5": gport,
        "fold": {
            "n_rows": len(fold_rows),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both_gates": n_both,
            "best": best_row,
            "rows": fold_rows,
        },
        "w31_anchor": {
            "status": w31.get("status"),
            "nearest_c15": W31_NEAREST_C15,
            "nearest_gap": W31_NEAREST_GAP,
            "calendar_core_ok": W31_CALENDAR_CORE,
        },
        "headline": {
            "status": status,
            "success_claim": success_claim,
            "n_passers": len(passers),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_id": best_row["id"] if best_row else None,
            "best_c15_p50": (
                float(best_row["stress"]["cost_x1p5"]["final_p50"]) if best_row else None
            ),
            "best_gap": (
                float(best_row["stress"]["gap_c15"]) if best_row else None
            ),
            "best_seal_core": best_row["seal_core_pass"] if best_row else False,
            "distance_summary_zh": distance_zh,
        },
        "gates": {
            "non_oil_measured": len(passers) > 0,
            "stress_joint_any": n_joint > 0,
            "seal_core_any": n_seal > 0,
            "both_any": n_both > 0,
            "gport_spirit_pass": bool(gport.get("pass")),
            "success_claim": success_claim,
            "upgrade_shiwan_claim": bool(upgrade),
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_shiwan_without_stress_and_seal": True,
        },
    }

    handoff = {
        "handoff_id": "WAVE32-NONOIL-FOLD-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_joint,
        "six_digit_claim": bool(upgrade),
        "upgrade_shiwan_claim": bool(upgrade),
        "gaps": {
            "n_passers": len(passers),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_c15": summary["headline"]["best_c15_p50"],
            "best_gap": summary["headline"]["best_gap"],
            "w31_nearest_c15": W31_NEAREST_C15,
            "distance_summary_zh": distance_zh,
        },
        "gates": summary["gates"],
        "best": best_row,
        "wf_passers": summary["wf"]["passers"],
    }

    cal_path = OUT_DIR / "wave32_nonoil_calibration.json"
    sum_path = OUT_DIR / "wave32_nonoil_summary.json"
    hand_path = OUT_DIR / "wave32_nonoil_fold_handoff.json"
    idx_path = OUT_DIR / "wave32_nonoil_index.json"

    write_json(
        cal_path,
        {
            "tag": "WAVE32_NONOIL_CALIBRATION",
            "ts_hk": summary["ts_hk"],
            "pack_process": {
                "deg": PACK_DEG,
                "tap": PACK_TAP,
                "floor": PACK_FLOOR,
                "risk": PACK_RISK,
                "scale": PACK_SCALE,
                "vol_shrink": PACK_VS,
            },
            "modes": modes,
            "baseline_full": summary["baseline_full_oil"],
            "fold_rows": fold_rows,
            "gport": gport,
            "e5_oos": e5,
            "e5_is": e5_is,
            "rng_seed": RNG_SEED,
        },
    )
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE32_NONOIL_INDEX",
            "ts_hk": summary["ts_hk"],
            "files": {
                "wf_handoff": str(W32_WF_HANDOFF),
                "calibration": str(cal_path),
                "summary": str(sum_path),
                "fold_handoff": str(hand_path),
                "cost_probe": str(OUT_DIR / "wave32_live_cost_probe.json"),
            },
            "sha256": {
                "wf_handoff": sha256_file(W32_WF_HANDOFF) if W32_WF_HANDOFF.is_file() else None,
                "calibration": sha256_file(cal_path),
                "summary": sha256_file(sum_path),
                "fold_handoff": sha256_file(hand_path),
            },
            "status": status,
            "success_claim": success_claim,
            "ENABLE": False,
        },
    )

    print(
        f"WAVE32 fold status={status} passers={len(passers)} "
        f"joint={n_joint} seal={n_seal} both={n_both} "
        f"success_claim={success_claim} ENABLE=false"
    )
    return summary


if __name__ == "__main__":
    main()
