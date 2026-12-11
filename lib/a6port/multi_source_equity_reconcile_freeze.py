"""Multi-source equity reconcile → risk freeze (MSER) — L4 cloud scaffold.

Reconciles broker / paper / ledger equity feeds; on drift → RISK_FREEZE intent.
Does NOT mint day-rate. Never ENABLE / AllowSend.

Orthogonal to:
  - hub multi_source_sync: freeze-doc/ERS/equity agree for BrainTick (diagnostic)
  - MSER: numeric multi-feed reconcile + actionable RISK_FREEZE
  - CEBT: S0↔S1 band hysteresis (stage protocol)
  - PSIA: soak tape integrity (orphans/dupes/jumps on one stream)

Cloud: synthetic feed smoke. ENABLE=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "multi-source-equity-reconcile-freeze-htf"
CODE = "MSER"

# Rename of hub sync without freeze action is SKIP'd isomorphic cousin.
SKIP_SYNC_RENAME_COUSIN = "multi-source-sync-rename-htf"


@dataclass(frozen=True)
class MserProfile:
    max_rel_drift: float = 0.002  # 20 bp across feeds
    max_abs_drift: float = 25.0  # $ hard floor for tiny books
    forbid_enable: bool = True
    forbid_day_rate_mint: bool = True


@dataclass(frozen=True)
class EquityFeed:
    source: str  # broker | paper | ledger
    equity: float


def reconcile_equity_feeds(
    feeds: Sequence[EquityFeed],
    profile: Optional[MserProfile] = None,
) -> Dict[str, Any]:
    """Compare feeds; emit RISK_FREEZE when pairwise drift exceeds thresholds."""
    profile = profile or MserProfile()
    if len(feeds) < 2:
        return {
            "ok": False,
            "reason": "need_ge_2_feeds",
            "risk_freeze": True,
            "drifts": [],
            "day_rate_minted": False,
        }

    vals = {f.source: float(f.equity) for f in feeds}
    sources = list(vals.keys())
    drifts: List[Dict[str, Any]] = []
    breach = False
    for i in range(len(sources)):
        for j in range(i + 1, len(sources)):
            a, b = sources[i], sources[j]
            ea, eb = vals[a], vals[b]
            abs_d = abs(ea - eb)
            base = max(abs(ea), abs(eb), 1e-9)
            rel_d = abs_d / base
            hit = (abs_d > profile.max_abs_drift + 1e-12) and (
                rel_d > profile.max_rel_drift + 1e-12
            )
            # Also freeze on pure relative breach for large books
            if rel_d > profile.max_rel_drift + 1e-12:
                hit = True
            if hit:
                breach = True
            drifts.append(
                {
                    "a": a,
                    "b": b,
                    "abs_drift": round(abs_d, 6),
                    "rel_drift": round(rel_d, 8),
                    "breach": hit,
                }
            )

    intent = "RISK_FREEZE" if breach else "RISK_OK"
    return {
        "ok": True,
        "feeds": {k: round(v, 4) for k, v in vals.items()},
        "drifts": drifts,
        "risk_freeze": breach,
        "intent": intent,
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "affects": "risk_scale_increase_blocked" if breach else "none",
        "affects_day_rate": False,
        "vs_hub_sync": "hub sync=doc/ERS agree; MSER=feed$ reconcile→freeze",
    }


def assert_mser_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("MSER ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("MSER must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("MSER must not fake 24-cell")
    if pack.get("is_hub_sync_rename"):
        raise AssertionError("MSER must not collapse into hub sync rename")


def build_mser_scaffold_pack(
    feeds: Optional[Sequence[EquityFeed]] = None,
) -> Dict[str, Any]:
    """Synthetic: aligned feeds then drifted broker vs paper → freeze."""
    if feeds is None:
        feeds = (
            EquityFeed("broker", 10_050.0),
            EquityFeed("paper", 10_048.0),
            EquityFeed("ledger", 10_049.0),
        )
    aligned = reconcile_equity_feeds(feeds)
    drifted = reconcile_equity_feeds(
        (
            EquityFeed("broker", 10_050.0),
            EquityFeed("paper", 9_800.0),  # ~2.5% drift
            EquityFeed("ledger", 10_040.0),
        )
    )
    pack = {
        "kind": "multi_source_equity_reconcile_freeze",
        "family": FAMILY,
        "code": CODE,
        "status": "MSER_SMOKE_OK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_hub_multi_source_sync": (
            "hub sync checks freeze/ERS/equity agree for tick; "
            "MSER reconciles feed$ and emits RISK_FREEZE"
        ),
        "vs_cebt": "CEBT=band hysteresis; MSER=cross-feed drift freeze",
        "vs_psia": "PSIA=single-stream soak faults; MSER=cross-source $ reconcile",
        "is_hub_sync_rename": False,
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "aligned_case": aligned,
        "drift_case": drifted,
        "blocker_for_live_feeds": "BLOCKED_SELF_HOSTED",
        "note": (
            "Smoke only. RISK_FREEZE blocks risk increases — does not mint day-rate; "
            "claimable stays PTISRC ≈0.2782%/day."
        ),
    }
    assert_mser_redlines(pack)
    return pack
