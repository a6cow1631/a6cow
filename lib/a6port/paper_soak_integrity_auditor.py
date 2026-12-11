"""Paper-soak integrity auditor (PSIA) — L4 cloud scaffold.

Audits paper soak streams for integrity faults (orphan fills, equity jumps,
duplicate ticks, ENABLE latch drift). Diagnostic+freeze recommend; ≠ day-rate.

Orthogonal to:
  - DPS: underwater time×depth survivability path
  - SURV: pass-below sleeve reweight
  - CEBT: equity band transition intents
  - ECWA: post-entry participation adapt from slip

Cloud: synthetic soak tape smoke. ENABLE=false.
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
FAMILY = "paper-soak-integrity-auditor-htf"
CODE = "PSIA"


@dataclass(frozen=True)
class PsiaProfile:
    max_equity_jump_frac: float = 0.05  # >5% single-step jump → fault
    max_duplicate_ticks: int = 0
    forbid_enable_true: bool = True
    forbid_day_rate_mint: bool = True


@dataclass(frozen=True)
class SoakTick:
    ts_i: int
    equity: float
    fill_id: Optional[str] = None
    orphan_fill: bool = False
    enable_flag: bool = False
    allow_send: bool = False


def audit_soak_ticks(
    ticks: Sequence[SoakTick],
    profile: Optional[PsiaProfile] = None,
) -> Dict[str, Any]:
    """Scan paper soak ticks; emit faults + recommended freeze."""
    profile = profile or PsiaProfile()
    faults: List[Dict[str, Any]] = []
    seen_fills: Dict[str, int] = {}
    prev_eq: Optional[float] = None
    for t in ticks:
        if t.enable_flag or t.allow_send:
            faults.append(
                {
                    "ts_i": t.ts_i,
                    "kind": "enable_latch_drift",
                    "detail": "ENABLE/AllowSend true on paper soak",
                }
            )
        if t.orphan_fill:
            faults.append(
                {
                    "ts_i": t.ts_i,
                    "kind": "orphan_fill",
                    "detail": f"fill_id={t.fill_id}",
                }
            )
        if t.fill_id:
            seen_fills[t.fill_id] = seen_fills.get(t.fill_id, 0) + 1
        if prev_eq is not None and prev_eq > 1e-12:
            jump = abs(float(t.equity) - prev_eq) / prev_eq
            if jump > profile.max_equity_jump_frac + 1e-12:
                faults.append(
                    {
                        "ts_i": t.ts_i,
                        "kind": "equity_jump",
                        "detail": round(jump, 6),
                    }
                )
        prev_eq = float(t.equity)

    dupes = {fid: n for fid, n in seen_fills.items() if n > 1 + profile.max_duplicate_ticks}
    for fid, n in dupes.items():
        faults.append({"ts_i": -1, "kind": "duplicate_fill", "detail": f"{fid}×{n}"})

    freeze = len(faults) > 0
    return {
        "ok": True,
        "n_ticks": len(ticks),
        "n_faults": len(faults),
        "faults": faults,
        "recommend_risk_freeze": freeze,
        "integrity_pass": not freeze,
        "profile": asdict(profile),
        "ENABLE": False,
        "AllowSend": False,
        "day_rate_minted": False,
        "affects_day_rate": False,
    }


def assert_psia_redlines(pack: Dict[str, Any]) -> None:
    if pack.get("ENABLE") or pack.get("AllowSend"):
        raise AssertionError("PSIA ENABLE/AllowSend must be false")
    if pack.get("day_rates_summed") or pack.get("day_rate_minted"):
        raise AssertionError("PSIA must not mint/sum day-rates")
    if pack.get("fake_24_cell"):
        raise AssertionError("PSIA must not fake 24-cell")
    if pack.get("success_claim") or pack.get("success_claim_3y_100x"):
        raise AssertionError("PSIA must not claim success")


def build_psia_scaffold_pack(
    ticks: Optional[Sequence[SoakTick]] = None,
) -> Dict[str, Any]:
    """Synthetic soak: clean ticks then jump + orphan + enable drift."""
    if ticks is None:
        ticks = (
            SoakTick(0, 10_000.0),
            SoakTick(1, 10_020.0, fill_id="f1"),
            SoakTick(2, 10_040.0, fill_id="f2"),
            SoakTick(3, 11_000.0, fill_id="f3"),  # jump
            SoakTick(4, 11_010.0, fill_id="f2"),  # duplicate
            SoakTick(5, 11_015.0, orphan_fill=True, fill_id="orphan_x"),
            SoakTick(6, 11_020.0, enable_flag=True),  # latch drift
        )
    audit = audit_soak_ticks(ticks)
    pack = {
        "kind": "paper_soak_integrity_auditor",
        "family": FAMILY,
        "code": CODE,
        "status": "PSIA_SMOKE_OK" if audit.get("ok") else "PSIA_SMOKE_WEAK",
        "geom_verdict": "NOT_ISOMORPHIC",
        "vs_dps": "DPS=underwater time×depth; PSIA=soak tape integrity faults",
        "vs_surv": "SURV=sleeve reweight; PSIA=audit+freeze recommend",
        "vs_cebt": "CEBT=band transition; PSIA=integrity faults on paper path",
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
        "audit": audit,
        "blocker_for_live_soak": "BLOCKED_SELF_HOSTED",
        "note": (
            "Smoke only. Integrity audit does not mint day-rate; claimable stays "
            "PTISRC ≈0.2782%/day."
        ),
    }
    assert_psia_redlines(pack)
    return pack
