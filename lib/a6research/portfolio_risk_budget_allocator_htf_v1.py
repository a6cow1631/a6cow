"""
RESEARCH_ONLY — portfolio-risk-budget-allocator-htf sealed 24-cell screen.

Concentration hard cap + diversity soft floor on risk_budget$ across sleeves.
≠ ERS; ≠ RVB; ≠ OSSO; ≠ day-rate mint/sum. ENABLE=false.
Claimable upgrades only on honest portfolio day-rate lift vs PTISRC.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))

from a6port.equity_gap_accounting import (  # noqa: E402
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.portfolio_risk_budget_allocator import (  # noqa: E402
    PrbaProfile,
    SleeveBudgetAsk,
    allocate_portfolio_risk_budget,
    assert_prba_redlines,
)
from a6research.pass_below_sleeve_reweight_survivability_htf_v1 import (  # noqa: E402
    RISK_FRAC,
    SEED,
    _sleeve_pack,
    _union_daily,
)
from a6research.portfolio_risk_budget_allocator_htf_strats_v1 import (  # noqa: E402
    CODE,
    FAMILY,
    assert_portfolio_risk_budget_allocator_geometry,
    declare_24_cell_books,
    grid_summary,
)
from a6research.wave23_er_push_v1 import now_hk, write_json  # noqa: E402

ENABLE = False
ALLOW_SEND = False
CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
RISK_BUDGET_MONEY = 300.0  # paper $ risk budget — not leverage
NEXT_FAMILY = "cockroach-equity-band-transition-s0-s1-htf"
NEXT_FAMILY_NOTE = (
    "Next after PRBA (portfolio risk budget caps): "
    "cockroach-equity-band-transition-s0-s1-htf — S0↔S1 hysteresis dry-run "
    "(!= 1k ERS ladder; != PRBA shares; != fake leverage)."
)

OUT_DIR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_portfolio_risk_budget_allocator_htf_2026_12_11"
)
LINES_DIR = OUT_DIR / "lines"


def _universe_sleeves(univ: str) -> List[Dict[str, Any]]:
    # Map declare universe → SURV sleeve pack subset
    subset = "PtisrcOnly" if univ == "PtisrcSolo" else "PtisrcPlusHhsoBase"
    sleeves = _sleeve_pack(subset)
    # Tag kinds for PRBA asks
    for s in sleeves:
        if s["sleeve_id"] == "ptisrc_fade":
            s["kind"] = "claimable"
        else:
            s["kind"] = "research"
    return sleeves


def _build_asks(
    scheme: str,
    sleeves: Sequence[Dict[str, Any]],
) -> List[SleeveBudgetAsk]:
    ids = [s["sleeve_id"] for s in sleeves]
    kinds = {s["sleeve_id"]: str(s.get("kind", "research")) for s in sleeves}
    n = len(ids)
    if n == 1:
        return [SleeveBudgetAsk(ids[0], kinds[ids[0]], 1.0)]

    claim = next((i for i in ids if kinds[i] == "claimable"), ids[0])
    others = [i for i in ids if i != claim]

    if scheme == "EqualAsk":
        share = 1.0 / n
        return [SleeveBudgetAsk(i, kinds[i], share) for i in ids]
    if scheme == "ResearchTilt":
        asks = [SleeveBudgetAsk(claim, kinds[claim], 0.30)]
        rem = 0.70 / max(len(others), 1)
        asks.extend(SleeveBudgetAsk(i, kinds[i], rem) for i in others)
        return asks
    if scheme == "ProductMix":
        # product share borrowed onto first research sleeve as product-kind ask
        asks = [SleeveBudgetAsk(claim, "claimable", 0.50)]
        if others:
            asks.append(SleeveBudgetAsk(others[0], "product", 0.30))
            for i in others[1:]:
                asks.append(SleeveBudgetAsk(i, kinds[i], 0.20 / max(len(others) - 1, 1)))
            if len(others) == 1:
                # fold residual research ask into product sleeve
                asks.append(SleeveBudgetAsk(others[0] + "_research_residual", "research", 0.20))
                # Keep allocator ids aligned to real sleeves — merge residual into product ask
                asks = [
                    SleeveBudgetAsk(claim, "claimable", 0.50),
                    SleeveBudgetAsk(others[0], "product", 0.50),
                ]
        return asks
    # ClaimableHeavy
    asks = [SleeveBudgetAsk(claim, kinds[claim], 0.80)]
    rem = 0.20 / max(len(others), 1)
    asks.extend(SleeveBudgetAsk(i, kinds[i], rem) for i in others)
    return asks


def _enforce_caps(
    shares: Dict[str, float],
    profile: PrbaProfile,
) -> Dict[str, float]:
    """Iterative hard-cap + soft-floor that keeps sum≈1 without re-breaking caps."""
    if not shares:
        return shares
    out = {k: max(0.0, float(v)) for k, v in shares.items()}
    n = len(out)
    if n == 1:
        sid = next(iter(out))
        return {sid: 1.0}
    for _ in range(16):
        # Cap
        overflow = 0.0
        under: List[str] = []
        for sid, s in list(out.items()):
            if s > profile.max_sleeve_share + 1e-12:
                overflow += s - profile.max_sleeve_share
                out[sid] = profile.max_sleeve_share
            elif s + 1e-12 < profile.max_sleeve_share:
                under.append(sid)
        if overflow > 1e-12 and under:
            # Prefer giving to currently smallest under-cap sleeves
            under_sorted = sorted(under, key=lambda x: out[x])
            i = 0
            while overflow > 1e-12 and under_sorted:
                sid = under_sorted[i % len(under_sorted)]
                room = profile.max_sleeve_share - out[sid]
                give = min(room, overflow)
                out[sid] += give
                overflow -= give
                if room - give <= 1e-12:
                    under_sorted = [x for x in under_sorted if x != sid]
                    if not under_sorted:
                        break
                    i = 0
                else:
                    i += 1
        # Floor
        for sid, s in list(out.items()):
            if s + 1e-12 < profile.min_sleeve_share:
                need = profile.min_sleeve_share - s
                donors = sorted(
                    (
                        (oid, ov)
                        for oid, ov in out.items()
                        if oid != sid and ov > profile.min_sleeve_share + 1e-12
                    ),
                    key=lambda kv: -kv[1],
                )
                took = 0.0
                for oid, ov in donors:
                    # Do not pull donor below min, and keep donor ≤ max after
                    give = min(need - took, ov - profile.min_sleeve_share)
                    if give <= 0:
                        continue
                    out[oid] -= give
                    took += give
                    if took + 1e-12 >= need:
                        break
                out[sid] += took
        # Soft renorm only if drifted; then loop to re-cap
        t = sum(out.values())
        if abs(t - 1.0) > 1e-9 and t > 1e-18:
            out = {k: v / t for k, v in out.items()}
        else:
            # Check stable under caps
            if all(v <= profile.max_sleeve_share + 1e-9 for v in out.values()):
                if all(
                    v + 1e-9 >= profile.min_sleeve_share for v in out.values()
                ):
                    break
    t = sum(out.values())
    if t > 1e-18:
        out = {k: v / t for k, v in out.items()}
    # Feasible projection when n * max ≥ 1; else leave for gate FAIL.
    if (
        any(v > profile.max_sleeve_share + 1e-9 for v in out.values())
        and n * profile.max_sleeve_share + 1e-12 >= 1.0
    ):
        out = {k: min(v, profile.max_sleeve_share) for k, v in out.items()}
        rem = 1.0 - sum(out.values())
        rooms = [
            sid
            for sid, v in out.items()
            if v + 1e-12 < profile.max_sleeve_share
        ]
        while rem > 1e-12 and rooms:
            add = rem / len(rooms)
            new_rooms: List[str] = []
            rem_next = 0.0
            for sid in rooms:
                room = profile.max_sleeve_share - out[sid]
                give = min(room, add)
                out[sid] += give
                rem_next += add - give
                if out[sid] + 1e-12 < profile.max_sleeve_share:
                    new_rooms.append(sid)
            rem = rem_next
            rooms = new_rooms
    return {k: round(float(v), 6) for k, v in out.items()}


def _replay(
    sleeves: Sequence[Dict[str, Any]],
    shares: Dict[str, float],
) -> Dict[str, Any]:
    pack = [(s["sleeve_id"], s["daily"], float(shares.get(s["sleeve_id"], 0.0))) for s in sleeves]
    cal = _union_daily(pack)
    equity = SEED
    peak = SEED
    mdd = 0.0
    applied: List[float] = []
    for _day, row in cal:
        r = 0.0
        for s in sleeves:
            sid = s["sleeve_id"]
            r += float(shares.get(sid, 0.0)) * float(row.get(sid, 0.0))
        applied.append(r)
        equity *= 1.0 + RISK_FRAC * r
        if equity > peak:
            peak = equity
        if peak > 0:
            mdd = max(mdd, 1.0 - equity / peak)
    n = len(applied)
    mean_r = float(sum(applied) / n) if n else 0.0
    return {
        "n_days": n,
        "mean_r": round(mean_r, 8),
        "day_rate_proxy": round(mean_r * RISK_FRAC, 10),
        "final_equity": round(equity, 4),
        "max_mdd": round(mdd, 6),
        "alive": equity > 1.0,
    }


def _gate(
    alloc: Dict[str, Any],
    replay: Dict[str, Any],
    profile: PrbaProfile,
    n_sleeves: int,
) -> Dict[str, Any]:
    reasons: List[str] = []
    shares = alloc.get("shares") or {}
    if not shares:
        reasons.append("empty_shares")
    else:
        ssum = sum(float(v) for v in shares.values())
        if abs(ssum - 1.0) > 1e-5:
            reasons.append("shares_not_unit")
        if n_sleeves >= 2:
            for sid, sh in shares.items():
                if float(sh) > profile.max_sleeve_share + 1e-5:
                    reasons.append(f"concentration_breach:{sid}")
                if float(sh) + 1e-5 < profile.min_sleeve_share:
                    reasons.append(f"diversity_breach:{sid}")
    if not replay.get("alive"):
        reasons.append("not_alive")
    if alloc.get("day_rate_minted") or alloc.get("stacked_day_rate_claim"):
        reasons.append("day_rate_mint_or_stack")
    return {"pass": len(reasons) == 0, "fail_reasons": reasons}


def run_book(book: Dict[str, Any]) -> Dict[str, Any]:
    p = book["params"]
    profile = PrbaProfile(
        max_sleeve_share=float(p["max_sleeve_share"]),
        min_sleeve_share=float(p["min_sleeve_share"]),
        forbid_day_rate_sum=True,
        forbid_scale_as_day_rate=True,
    )
    sleeves = _universe_sleeves(str(p["sleeve_universe"]))
    asks = _build_asks(str(p["ask_scheme"]), sleeves)
    # Drop asks whose sleeve_id is not in universe (ProductMix residual guard)
    sleeve_ids = {s["sleeve_id"] for s in sleeves}
    asks = [a for a in asks if a.sleeve_id in sleeve_ids]
    if not asks:
        asks = [SleeveBudgetAsk(sleeves[0]["sleeve_id"], "claimable", 1.0)]

    alloc = allocate_portfolio_risk_budget(RISK_BUDGET_MONEY, asks, profile)
    # Map shares only onto real sleeves, then enforce caps (scaffold renorm can re-breach).
    raw = {sid: float(alloc["shares"].get(sid, 0.0)) for sid in sleeve_ids}
    if sum(raw.values()) <= 1e-12:
        raw = {sleeves[0]["sleeve_id"]: 1.0}
    shares = _enforce_caps(raw, profile)

    replay = _replay(sleeves, shares)
    gate = _gate({**alloc, "shares": shares}, replay, profile, len(sleeves))

    day_rate = float(replay["day_rate_proxy"])
    lifts = bool(gate["pass"] and day_rate > CLAIMABLE + 1e-12)
    # Solo universe: concentration cap is moot (share≡1 after renorm).
    redline_max = 1.0 if len(sleeves) < 2 else profile.max_sleeve_share

    evidence = {
        "kind": "portfolio_risk_budget_allocator_htf_CELL",
        "cell_id": book["cell_id"],
        "family": FAMILY,
        "code": CODE,
        "params": p,
        "asks": [{"sleeve_id": a.sleeve_id, "kind": a.kind, "asked_share": a.asked_share} for a in asks],
        "alloc": {
            "shares": {k: round(v, 6) for k, v in shares.items()},
            "money": {
                k: round(RISK_BUDGET_MONEY * v, 4) for k, v in shares.items()
            },
            "sum_shares": round(sum(shares.values()), 6),
            "capped": alloc.get("capped"),
            "floored": alloc.get("floored"),
            "day_rate_minted": False,
            "stacked_day_rate_claim": False,
        },
        "replay": replay,
        "gate": gate,
        "verdict": "PASS" if gate["pass"] else "FAIL",
        "claimable_upgrade_candidate": lifts,
        "claimable_holds_ptisrc": CLAIMABLE,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "stacked_day_rate_claim": False,
        "max_sleeve_share": redline_max,
        "profile_max_sleeve_share": profile.max_sleeve_share,
        "ts_hk": now_hk(),
    }
    assert_prba_redlines(evidence)
    return evidence


def run_screen() -> Dict[str, Any]:
    assert_portfolio_risk_budget_allocator_geometry()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    books = declare_24_cell_books()
    cells: List[Dict[str, Any]] = []
    n_pass = 0
    n_fail = 0
    rates: List[float] = []
    any_lift = False
    for book in books:
        ev = run_book(book)
        cells.append(
            {
                "cell_id": ev["cell_id"],
                "verdict": ev["verdict"],
                "fail_reasons": ev["gate"]["fail_reasons"],
                "shares": ev["alloc"]["shares"],
                "day_rate_proxy": ev["replay"]["day_rate_proxy"],
                "claimable_upgrade_candidate": ev["claimable_upgrade_candidate"],
                "cap_profile": ev["params"]["cap_profile"],
                "ask_scheme": ev["params"]["ask_scheme"],
                "sleeve_universe": ev["params"]["sleeve_universe"],
            }
        )
        write_json(LINES_DIR / f"{ev['cell_id']}_evidence.json", ev)
        if ev["verdict"] == "PASS":
            n_pass += 1
            rates.append(float(ev["replay"]["day_rate_proxy"]))
        else:
            n_fail += 1
        if ev["claimable_upgrade_candidate"]:
            any_lift = True

    best = max(rates) if rates else 0.0
    claimable_out = float(best) if any_lift else CLAIMABLE
    gap_x = round(TARGET / claimable_out, 2) if claimable_out > 0 else None

    if any_lift:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；日率抬邊→claimable "
            f"≈{claimable_out*100:.4f}%/日。ENABLE=false。"
        )
        status = "PRBA_SEALED_LIFT"
    else:
        headline = (
            f"族 {FAMILY}：過閘 {n_pass}／24；日率≈{best*100:.4f}%/日 "
            f"≪ claimable ≈{CLAIMABLE*100:.4f}%/日；唔升級。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
        status = "PRBA_SEALED_NO_LIFT"

    summary = {
        "kind": "portfolio_risk_budget_allocator_htf_SUMMARY",
        "family": FAMILY,
        "code": CODE,
        "status": status,
        "n_declared": 24,
        "n_pass": n_pass,
        "n_fail": n_fail,
        "best_day_rate": best,
        "claimable_upgrade": any_lift,
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_out": claimable_out,
        "target_0p61": TARGET,
        "gap_x": gap_x,
        "ENABLE": ENABLE,
        "AllowSend": ALLOW_SEND,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "stacked_day_rate_claim": False,
        "grid": grid_summary(),
        "cells": cells,
        "headline_zh": headline,
        "distance_zh": headline,
        "next_family": NEXT_FAMILY,
        "next_shortest_step": NEXT_FAMILY_NOTE,
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_portfolio_risk_budget_allocator_htf_summary.json", summary)
    write_json(
        OUT_DIR / "thick_edge_portfolio_risk_budget_allocator_htf_handoff.json",
        {
            "kind": "portfolio_risk_budget_allocator_htf_HANDOFF",
            "family": FAMILY,
            "code": CODE,
            "status": status,
            "n_pass": n_pass,
            "n_fail": n_fail,
            "best_day_rate": best,
            "claimable_upgrade": any_lift,
            "claimable_holds_ptisrc": CLAIMABLE,
            "claimable_out": claimable_out,
            "ENABLE": False,
            "next_family": NEXT_FAMILY,
            "distance_zh": headline,
            "ts_hk": now_hk(),
        },
    )
    return summary


def main() -> int:
    s = run_screen()
    print(
        json.dumps(
            {
                "n_pass": s["n_pass"],
                "n_fail": s["n_fail"],
                "best": s["best_day_rate"],
                "lift": s["claimable_upgrade"],
                "claimable_out": s["claimable_out"],
                "next": s["next_family"],
                "status": s["status"],
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
