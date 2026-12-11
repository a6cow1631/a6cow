"""Portfolio risk-budget allocator (PRBA) — L3 cloud scaffold.

Allocates a fixed portfolio risk_budget$ across sleeves/markets with
concentration caps and diversity floors. Does NOT mint day-rate.

Orthogonal to:
  - ERS: per-account risk_fraction×equity×scale (single knob)
  - RVB: bar-path regime/vol token reweight on session_order
  - OSSO: corr-gated sleeve keep/drop weights
  - equal_weight_alloc: blind 1/N lines (PRBA adds hard caps + soft floors)

Cloud: synthetic allocation smoke; sealed multi-passer book → BLOCKED_SELF_HOSTED.
ENABLE=false.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Sequence

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEALED_DAILY_RATE,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "portfolio-risk-budget-allocator-htf"
CODE = "PRBA"


@dataclass(frozen=True)
class PrbaProfile:
    max_sleeve_share: float = 0.50  # concentration hard cap
    min_sleeve_share: float = 0.10  # diversity soft floor (when n≥2)
    forbid_day_rate_sum: bool = True
    forbid_scale_as_day_rate: bool = True


@dataclass(frozen=True)
class SleeveBudgetAsk:
    sleeve_id: str
    kind: str  # claimable | product | research
    asked_share: float  # prior ask before caps


def _clamp_shares(
    asks: Sequence[SleeveBudgetAsk],
    profile: PrbaProfile,
) -> Dict[str, Any]:
    if not asks:
        return {
            "shares": {},
            "money": {},
            "reason": "empty_ask_set",
            "capped": [],
            "floored": [],
        }
    # Seed from asks; claimable preferred if ties.
    ordered = sorted(
        asks,
        key=lambda a: (
            0 if a.kind == "claimable" else 1 if a.kind == "product" else 2,
            a.sleeve_id,
        ),
    )
    raw = {a.sleeve_id: max(0.0, float(a.asked_share)) for a in ordered}
    total = sum(raw.values())
    if total <= 1e-18:
        n = len(ordered)
        raw = {a.sleeve_id: 1.0 / n for a in ordered}
        total = 1.0
    shares = {k: v / total for k, v in raw.items()}

    capped: List[Dict[str, Any]] = []
    floored: List[Dict[str, Any]] = []
    # Concentration hard cap — redistribute overflow equally to uncapped.
    for _ in range(8):
        overflow = 0.0
        receivers: List[str] = []
        for sid, s in list(shares.items()):
            if s > profile.max_sleeve_share + 1e-12:
                overflow += s - profile.max_sleeve_share
                capped.append(
                    {
                        "sleeve_id": sid,
                        "from": round(s, 6),
                        "to": profile.max_sleeve_share,
                    }
                )
                shares[sid] = profile.max_sleeve_share
            elif s + 1e-12 < profile.max_sleeve_share:
                receivers.append(sid)
        if overflow <= 1e-12 or not receivers:
            break
        add = overflow / len(receivers)
        for sid in receivers:
            shares[sid] += add

    # Soft floor when n≥2 — take from largest above floor.
    if len(shares) >= 2:
        for sid, s in list(shares.items()):
            if s + 1e-12 < profile.min_sleeve_share:
                need = profile.min_sleeve_share - s
                donors = sorted(
                    (
                        (oid, ov)
                        for oid, ov in shares.items()
                        if oid != sid and ov > profile.min_sleeve_share + 1e-12
                    ),
                    key=lambda kv: -kv[1],
                )
                took = 0.0
                for oid, ov in donors:
                    give = min(need - took, ov - profile.min_sleeve_share)
                    if give <= 0:
                        continue
                    shares[oid] -= give
                    took += give
                    if took + 1e-12 >= need:
                        break
                if took > 0:
                    shares[sid] += took
                    floored.append(
                        {
                            "sleeve_id": sid,
                            "from": round(s, 6),
                            "to": round(shares[sid], 6),
                        }
                    )

    # Renorm to 1.0 after floors/caps.
    t2 = sum(shares.values())
    if t2 > 1e-18:
        shares = {k: v / t2 for k, v in shares.items()}
    return {
        "shares": {k: round(v, 6) for k, v in shares.items()},
        "capped": capped,
        "floored": floored,
        "reason": "cap_floor_renorm",
    }


def allocate_portfolio_risk_budget(
    risk_budget_money: float,
    asks: Sequence[SleeveBudgetAsk],
    profile: Optional[PrbaProfile] = None,
) -> Dict[str, Any]:
    """Split risk_budget$ by capped shares. Never claims a stacked day-rate."""
    profile = profile or PrbaProfile()
    base = _clamp_shares(asks, profile)
    money = {
        sid: round(float(risk_budget_money) * sh, 4)
        for sid, sh in base["shares"].items()
    }
    return {
        **base,
        "risk_budget_money": round(float(risk_budget_money), 4),
        "money": money,
        "sum_shares": round(sum(base["shares"].values()), 6) if base["shares"] else 0.0,
        "profile": asdict(profile),
        "day_rate_minted": False,
        "stacked_day_rate_claim": False,
    }


def assert_prba_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("PRBA ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed"):
        raise AssertionError("PRBA must not sum dual day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("PRBA must not fake 24-cell")
    if pack.get("stacked_day_rate_claim") not in (None, False, 0, 0.0):
        raise AssertionError("PRBA must not claim stacked day-rate")
    if pack.get("day_rate_minted"):
        raise AssertionError("PRBA must not mint day-rate")
    alloc = pack.get("alloc") or {}
    if alloc.get("shares"):
        s = sum(float(v) for v in alloc["shares"].values())
        if abs(s - 1.0) > 1e-5:
            raise AssertionError(f"PRBA shares must sum≈1, got {s}")
        for sid, sh in alloc["shares"].items():
            if float(sh) > float(pack.get("max_sleeve_share", 0.50)) + 1e-5:
                raise AssertionError(f"PRBA concentration breach on {sid}")


def build_prba_scaffold_pack(
    risk_budget_money: float = 300.0,
    asks: Optional[Sequence[SleeveBudgetAsk]] = None,
) -> Dict[str, Any]:
    """Cloud scaffold. Synthetic asks only — not a sealed multi-passer claim."""
    if asks is None:
        asks = (
            SleeveBudgetAsk("ptisrc_session_order", "claimable", 0.70),
            SleeveBudgetAsk("w33_product_core", "product", 0.40),
            SleeveBudgetAsk("research_orphan", "research", 0.05),
        )
    profile = PrbaProfile()
    alloc = allocate_portfolio_risk_budget(risk_budget_money, asks, profile)
    pack = {
        "kind": "portfolio_risk_budget_allocator",
        "family": FAMILY,
        "code": CODE,
        "status": "PRBA_SCAFFOLD_CLOUD",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_ers": "ERS scales one account knob; PRBA splits portfolio $ across sleeves",
        "vs_rvb": "RVB needs bars/regime ATR; PRBA is non-bar cap/floor allocator",
        "vs_osso": "OSSO corr keep/drop; PRBA concentration/diversity on budget$",
        "vs_pause_sets": "≠ calendar/session-range/bar-pattern/impact-share PAUSE reopen",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "stacked_day_rate_claim": False,
        "max_sleeve_share": profile.max_sleeve_share,
        "w33_sealed_daily_rate": W33_SEALED_DAILY_RATE,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "asks": [asdict(a) for a in asks],
        "alloc": alloc,
        "blocker_for_full_book": "BLOCKED_SELF_HOSTED",
        "note": (
            "Scaffold only. Allocates risk_budget$ — does not lift claimable "
            "PTISRC ≈0.2782%/day. Full multi-passer sealed book awaits local bars."
        ),
    }
    assert_prba_redlines(pack)
    return pack
