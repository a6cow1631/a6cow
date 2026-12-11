"""Session-order risk sequencer (SORS) — L4 cloud scaffold.

Sequences a fixed daily risk_budget$ across Asia→London→NY slots by
consumption order + remaining headroom. Does NOT mint day-rate.

Orthogonal to:
  - SESSION_RANGE_PAUSE: asia/london/ny-range *entry* features (forbidden reopen)
  - cross_market_schedule_shell: SESSION_PAUSED routing shell (no risk allotment)
  - PRBA: cross-sleeve concentration/diversity; SORS = intra-day session order
  - RVB: bar-path regime/vol tokens on session_order sleeve

Cloud: synthetic allotment smoke; sealed multi-session book → BLOCKED_SELF_HOSTED.
ENABLE=false.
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
FAMILY = "session-order-risk-sequencer-htf"
CODE = "SORS"

# Session-range *entry* cousins are SKIP'd — do not implement breakout entry here.
SKIP_SESSION_RANGE_COUSIN = "session-range-entry-reopen-htf"

DEFAULT_ORDER = ("asia", "london", "ny")


@dataclass(frozen=True)
class SorsProfile:
    max_slot_share: float = 0.45  # hard cap per session slot
    min_reserve_share: float = 0.10  # keep for later slots when n≥2 remain
    forbid_session_range_entry: bool = True
    forbid_day_rate_mint: bool = True


@dataclass(frozen=True)
class SlotAsk:
    slot_id: str
    asked_share: float
    consumed_share: float = 0.0  # already spent this day


def sequence_session_risk(
    risk_budget_money: float,
    asks: Sequence[SlotAsk],
    *,
    order: Sequence[str] = DEFAULT_ORDER,
    profile: Optional[SorsProfile] = None,
) -> Dict[str, Any]:
    """Allot remaining risk$ in session order with caps + later-slot reserve."""
    profile = profile or SorsProfile()
    by_id = {a.slot_id: a for a in asks}
    ordered_ids = [s for s in order if s in by_id]
    for a in asks:
        if a.slot_id not in ordered_ids:
            ordered_ids.append(a.slot_id)

    if not ordered_ids:
        return {
            "ok": False,
            "reason": "empty_ask_set",
            "allotments": [],
            "money": {},
            "day_rate_minted": False,
        }

    remaining_share = 1.0
    allotments: List[Dict[str, Any]] = []
    for i, sid in enumerate(ordered_ids):
        ask = by_id[sid]
        n_later = len(ordered_ids) - i - 1
        reserve = profile.min_reserve_share * n_later if n_later > 0 else 0.0
        usable = max(0.0, remaining_share - reserve)
        want = max(0.0, float(ask.asked_share) - float(ask.consumed_share))
        raw = min(want, usable, profile.max_slot_share)
        allotted = min(raw, remaining_share)
        remaining_share = max(0.0, remaining_share - allotted)
        allotments.append(
            {
                "slot_id": sid,
                "order_rank": i,
                "asked_share": round(float(ask.asked_share), 6),
                "consumed_share": round(float(ask.consumed_share), 6),
                "allotted_share": round(allotted, 6),
                "reserve_held_for_later": round(reserve, 6),
                "capped_by_max_slot": bool(want > profile.max_slot_share + 1e-12),
            }
        )

    money = {
        row["slot_id"]: round(float(risk_budget_money) * float(row["allotted_share"]), 4)
        for row in allotments
    }
    return {
        "ok": True,
        "reason": "order_cap_reserve",
        "order": list(ordered_ids),
        "allotments": allotments,
        "money": money,
        "risk_budget_money": round(float(risk_budget_money), 4),
        "sum_allotted_share": round(sum(float(r["allotted_share"]) for r in allotments), 6),
        "remaining_share": round(remaining_share, 6),
        "profile": asdict(profile),
        "day_rate_minted": False,
        "session_range_entry": False,
        "routing_enabled": False,
    }


def assert_sors_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("SORS ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("SORS must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("SORS must not fake 24-cell")
    if pack.get("session_range_entry") or pack.get("reopens_session_range_pause"):
        raise AssertionError("SORS must not reopen SESSION_RANGE_PAUSE entry")
    seq = pack.get("sequence") or {}
    for row in seq.get("allotments") or []:
        if float(row["allotted_share"]) > float(pack.get("max_slot_share", 0.45)) + 1e-5:
            raise AssertionError(f"SORS slot cap breach on {row['slot_id']}")


def build_sors_scaffold_pack(
    risk_budget_money: float = 300.0,
    asks: Optional[Sequence[SlotAsk]] = None,
) -> Dict[str, Any]:
    """Cloud scaffold. Synthetic session asks only — not a sealed session book."""
    if asks is None:
        asks = (
            SlotAsk("asia", 0.40, consumed_share=0.05),
            SlotAsk("london", 0.50, consumed_share=0.0),
            SlotAsk("ny", 0.35, consumed_share=0.0),
        )
    profile = SorsProfile()
    sequence = sequence_session_risk(risk_budget_money, asks, profile=profile)
    pack = {
        "kind": "session_order_risk_sequencer",
        "family": FAMILY,
        "code": CODE,
        "status": "SORS_SCAFFOLD_CLOUD",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_session_range_pause": (
            "SESSION_RANGE_PAUSE = range breakout *entry*; SORS = risk$ order only"
        ),
        "vs_cross_market_shell": "shell is SESSION_PAUSED routing; SORS allotment≠routing",
        "vs_prba": "PRBA=sleeve concentration; SORS=intra-day session order",
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "day_rates_summed": False,
        "day_rate_minted": False,
        "session_range_entry": False,
        "reopens_session_range_pause": False,
        "max_slot_share": profile.max_slot_share,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "asks": [asdict(a) for a in asks],
        "sequence": sequence,
        "blocker_for_full_book": "BLOCKED_SELF_HOSTED",
        "note": (
            "Scaffold only. Sequences risk_budget$ across sessions — does not lift "
            "claimable PTISRC ≈0.2782%/day. Sealed multi-session book awaits local bars."
        ),
    }
    assert_sors_redlines(pack)
    return pack
