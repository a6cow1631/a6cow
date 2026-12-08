"""Phase-2 densify: oil-reduced × hard-ok frontier under Wave30 + Wave31 seeds."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from a6research.explosive_40pct_maintrack_calibrate_v1 import moment_matched_daily_r
from a6research.wave23_er_push_v1 import EXPLOSIVE, now_hk, write_json
from a6research.wave26_compound_v1 import extract_measured_edges
from a6research.wave28_robust_v1 import COST_PRIMARY, haircut_combo
from a6research.wave29_stress_100k_v1 import HARD_CAP, SIX_DIGIT
from a6research.wave30_gap_close_v1 import RNG_SEED as W30_SEED
from a6research.wave30_sealed_v1 import moment_pool, gport_spirit_locked5, SEAL_THIRD_FRAC_MIN
from a6research.wave31_oil_seal_v1 import (
    OIL_TARGET,
    RNG_SEED,
    book_combo,
    eval_joint,
    oil_mass_of,
    pack_id,
    rebuild_is_combo_for_book,
    sealed_calendar_for_pack,
    five_seed,
)

OUT = Path("research/evidence/wave31_oil_seal_2026_12_09")
SCAN = Path(
    "research/evidence/relaxed_mdd_100k_theory_2026_12_09/relaxed_mdd_100k_theory_scan.json"
)


def main() -> None:
    scan = json.loads(SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    edges = extract_measured_edges()

    books = [
        "cap6",
        "cap6p5",
        "cap7",
        "oil0p70",
        "oil0p75",
        "oil0p80",
        "oil0p85",
        "oil0p90",
        "half",
        "collapse",
        "full",
    ]
    micros = [
        (0.33, 0.30, 0.28),
        (0.34, 0.30, 0.28),
        (0.35, 0.32, 0.28),
        (0.35, 0.35, 0.28),
        (0.36, 0.40, 0.30),
        (0.32, 0.32, 0.30),
        (0.30, 0.28, 0.30),
        (0.31, 0.29, 0.29),
        (0.37, 0.42, 0.32),
        (0.34, 0.38, 0.32),
        (0.33, 0.36, 0.34),
        (0.38, 0.40, 0.28),
    ]
    scales = [0.80, 0.82, 0.83, 0.84, 0.85, 0.86, 0.87, 0.88, 0.89, 0.90]
    # vol_shrink diagnostic only
    vol_shrinks = [1.0, 0.97, 0.95]

    n_seed = 0

    def next_seed() -> int:
        nonlocal n_seed
        n_seed += 1
        return RNG_SEED + 7000 + n_seed

    # Dual discovery pools
    pools = {
        "w31": moment_matched_daily_r(proxy, seed=RNG_SEED),
        "w30": moment_matched_daily_r(proxy, seed=W30_SEED),
    }

    book_cache = {}
    rows = []
    print("phase2 densify…", flush=True)
    for book in books:
        if book not in book_cache:
            c, m = book_combo(e5, edges, book)
            book_cache[book] = (c, m)
        combo, meta = book_cache[book]
        om = oil_mass_of(meta)
        for deg, tap, floor in micros:
            for scale in scales:
                for vs in vol_shrinks:
                    # skip VS sweep for non-frontier books to save time
                    if abs(vs - 1.0) > 1e-12 and book not in (
                        "cap7",
                        "oil0p80",
                        "oil0p85",
                        "half",
                        "full",
                    ):
                        continue
                    for pool_name, daily in pools.items():
                        if pool_name == "w30" and abs(vs - 1.0) > 1e-12:
                            continue  # only VS=1 on W30 pool
                        cell = eval_joint(
                            daily,
                            combo=float(combo),
                            e5=e5,
                            mdd_hard=mdd_hard,
                            seed_fn=next_seed,
                            deg=deg,
                            tap=tap,
                            floor=floor,
                            scale=scale,
                            risk=0.05,
                            vol_shrink=vs,
                        )
                        rows.append(
                            {
                                "id": pack_id(
                                    book,
                                    deg,
                                    tap,
                                    floor,
                                    scale,
                                    risk=0.05,
                                    vol_shrink=vs,
                                ),
                                "pool": pool_name,
                                "book": book,
                                "deg": deg,
                                "tap": tap,
                                "floor": floor,
                                "max_scale": scale,
                                "vol_shrink": vs,
                                "oil_mass": om,
                                "oil_reduced": om <= OIL_TARGET + 1e-9,
                                "combo_e_r": float(combo),
                                "meta": meta,
                                **cell,
                            }
                        )

    print(f"phase2 n={len(rows)}", flush=True)
    joints = [r for r in rows if r["joint_pass"]]
    oil_j = [r for r in joints if r["oil_reduced"] and abs(r["vol_shrink"] - 1) < 1e-12]
    print(
        f"joint={len(joints)} oil_reduced_vs1_joint={len(oil_j)}",
        flush=True,
    )
    for r in oil_j[:10]:
        print(
            "JOINT",
            r["pool"],
            r["id"],
            "c15",
            round(r["cost_x1p5"]["final_p50"]),
            "hard",
            round(r["baseline"]["p_hard_stop"], 4),
            flush=True,
        )

    # Hard-ok oil-reduced VS=1 frontier
    hard_ok_oil = [
        r
        for r in rows
        if r["oil_reduced"]
        and abs(r["vol_shrink"] - 1) < 1e-12
        and r["baseline"]["hard_ok"]
        and r["baseline"]["beats_w27"]
        and r["baseline"]["p50_ge_100k"]
    ]
    hard_ok_oil.sort(
        key=lambda r: (
            -float(r["cost_x1p5"]["final_p50"]),
            float(r["baseline"]["p_hard_stop"]),
        )
    )
    print(f"hard_ok_oil_base_six n={len(hard_ok_oil)}", flush=True)
    for r in hard_ok_oil[:15]:
        print(
            "FRONTIER",
            r["pool"],
            r["id"][:64],
            "c15",
            round(r["cost_x1p5"]["final_p50"]),
            "gap",
            round(r["cost_x1p5"]["gap_to_100k"]),
            "hard",
            round(r["baseline"]["p_hard_stop"], 4),
            "c15_hard",
            round(r["cost_x1p5"]["p_hard_stop"], 4),
            "beats",
            r["cost_x1p5"]["beats_w27"],
            "six",
            r["cost_x1p5"]["p50_ge_100k"],
            flush=True,
        )

    # Best close: oil reduced, hard ok both, max c15
    close = [
        r
        for r in rows
        if r["oil_reduced"]
        and abs(r["vol_shrink"] - 1) < 1e-12
        and r["baseline"]["hard_ok"]
        and r["cost_x1p5"]["hard_ok"]
        and r["baseline"]["beats_w27"]
        and r["cost_x1p5"]["beats_w27"]
    ]
    close.sort(key=lambda r: -float(r["cost_x1p5"]["final_p50"]))
    print(f"close_hardok_both n={len(close)}", flush=True)
    for r in close[:12]:
        print(
            "CLOSE",
            r["pool"],
            r["id"][:64],
            "c15",
            round(r["cost_x1p5"]["final_p50"]),
            "gap",
            round(r["cost_x1p5"]["gap_to_100k"]),
            "hard",
            round(r["baseline"]["p_hard_stop"], 4),
            flush=True,
        )

    # Pick primary phase2: prefer oil_j, else best close on w31 pool
    primary = None
    if oil_j:
        primary = sorted(
            oil_j,
            key=lambda r: (
                0 if r["pool"] == "w31" else 1,
                -float(r["cost_x1p5"]["final_p50"]),
            ),
        )[0]
    elif close:
        primary = next((r for r in close if r["pool"] == "w31"), close[0])

    sealed = None
    seed_confirm = None
    if primary is not None:
        print("primary", primary["id"], primary["pool"], flush=True)
        n_seed2 = 0

        def ns() -> int:
            nonlocal n_seed2
            n_seed2 += 1
            return RNG_SEED + 90000 + n_seed2

        daily = pools[primary["pool"]]
        sealed = sealed_calendar_for_pack(
            proxy=proxy,
            combo=float(primary["combo_e_r"]),
            e5=e5,
            e5_is=e5_is,
            mdd_hard=mdd_hard,
            seed_fn=ns,
            deg=float(primary["deg"]),
            tap=float(primary["tap"]),
            floor=float(primary["floor"]),
            scale=float(primary["max_scale"]),
            risk=0.05,
            vol_shrink=float(primary["vol_shrink"]),
            disc_daily=daily,
            pack_seed=RNG_SEED + 12345,
        )
        is_combo, is_meta = rebuild_is_combo_for_book(
            e5_is, edges, primary["book"], primary.get("meta") or {}
        )
        is_ratio = float(is_combo / max(1e-12, float(primary["combo_e_r"])))
        seed_confirm = five_seed(
            daily,
            combo=float(primary["combo_e_r"]),
            e5=e5,
            mdd_hard=mdd_hard,
            deg=float(primary["deg"]),
            tap=float(primary["tap"]),
            floor=float(primary["floor"]),
            scale=float(primary["max_scale"]),
            risk=0.05,
            vol_shrink=float(primary["vol_shrink"]),
            label="phase2_" + primary["id"][:40],
        )
        primary = {
            **{k: primary[k] for k in primary if k != "meta"},
            "is_combo": is_combo,
            "is_ratio": is_ratio,
            "is_ll_oos": is_ratio < 0.60,
            "calendar": sealed,
            "seed_confirm": seed_confirm,
        }
        print(
            "sealed_core",
            sealed["calendar_core_ok"],
            "is_ratio",
            round(is_ratio, 3),
            "seed",
            seed_confirm,
            flush=True,
        )

    # Pareto: hard vs c15 for oil-reduced VS1 w31
    pareto = []
    for r in rows:
        if r["pool"] != "w31" or abs(r["vol_shrink"] - 1) > 1e-12 or not r["oil_reduced"]:
            continue
        pareto.append(
            {
                "id": r["id"],
                "book": r["book"],
                "oil_mass": r["oil_mass"],
                "base_hard": r["baseline"]["p_hard_stop"],
                "base_p50": r["baseline"]["final_p50"],
                "c15_p50": r["cost_x1p5"]["final_p50"],
                "c15_gap": r["cost_x1p5"]["gap_to_100k"],
                "hard_ok": r["baseline"]["hard_ok"],
                "joint": r["joint_pass"],
            }
        )
    pareto.sort(key=lambda x: (x["base_hard"], -x["c15_p50"]))

    out = {
        "tag": "WAVE31_OIL_SEAL_PHASE2",
        "ts_hk": now_hk(),
        "n_rows": len(rows),
        "n_joint": len(joints),
        "n_oil_vs1_joint": len(oil_j),
        "n_hard_ok_oil_base_six": len(hard_ok_oil),
        "n_close_hardok_both": len(close),
        "primary": primary,
        "top_oil_joint": [
            {
                "pool": r["pool"],
                "id": r["id"],
                "oil_mass": r["oil_mass"],
                "c15": r["cost_x1p5"]["final_p50"],
                "hard": r["baseline"]["p_hard_stop"],
                "vs": r["vol_shrink"],
            }
            for r in oil_j[:20]
        ],
        "top_close": [
            {
                "pool": r["pool"],
                "id": r["id"],
                "oil_mass": r["oil_mass"],
                "c15": r["cost_x1p5"]["final_p50"],
                "gap": r["cost_x1p5"]["gap_to_100k"],
                "hard": r["baseline"]["p_hard_stop"],
            }
            for r in close[:20]
        ],
        "pareto_head": pareto[:40],
        "vs_diag_joints": [
            {
                "pool": r["pool"],
                "id": r["id"],
                "vs": r["vol_shrink"],
                "oil": r["oil_mass"],
                "c15": r["cost_x1p5"]["final_p50"],
                "hard": r["baseline"]["p_hard_stop"],
            }
            for r in joints
            if abs(r["vol_shrink"] - 1) > 1e-12
        ][:20],
    }
    write_json(OUT / "wave31_oil_seal_phase2.json", out)
    print("wrote phase2", flush=True)


if __name__ == "__main__":
    main()
