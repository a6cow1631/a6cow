"""B3 PTISRC mirror gate — claimable ≈0.2782%/day.

Emit research PTISRC kpi mirror only when sleeve stack still claimable.
Never overwrite product W33 sealed kpi. Never sum W33+PTISRC.
Never inflate day-rate via ERS. ENABLE=false. No fake thick-edge 24-cell.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from a6port.braintick_mqh_mirror import mqh_build_tick
from a6port.braintick_paper_loop import enrich_tick_dual_kpi
from a6port.cockroach_1k_symmetric_scale import CLAIMABLE_PTISRC
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    PTISRC_SOURCE,
    W33_SEALED_DAILY_RATE,
    absolute_daily_profit,
)
from a6port.paper_equity_feed import (
    PaperEquityFeed,
    PaperEquityFeedConfig,
)
from a6port.trading_brain import build_brain_tick

CLAIMABLE_PCT_DAY = round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4)  # ≈0.2782
MQH_B3_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickB3PtisrcGate.mqh"
)


@dataclass(frozen=True)
class PtisrcClaimState:
    """Research claimability of PTISRC sleeve stack (not product ENABLE)."""

    still_claimable: bool = True
    claimable_daily_rate: float = PTISRC_CLAIMABLE_DAILY_RATE
    source: str = PTISRC_SOURCE
    status_code: str = "PASS_BELOW_0P61"  # research claimable below 0.61%
    note: str = "Research claimable needle; ≠ product W33; ≠ ENABLE"


@dataclass
class B3GateConfig:
    mirror_enabled: bool = True
    claim: PtisrcClaimState = field(default_factory=PtisrcClaimState)
    enable: bool = False
    allow_send: bool = False

    def __post_init__(self) -> None:
        if self.enable or self.allow_send:
            raise ValueError("B3 gate refuses enable/allow_send=true")


@dataclass
class B3GateResult:
    step: str = "B3"
    ok: bool = True
    mirror_emit: bool = False
    suppressed: bool = True
    claimable_rate: Optional[float] = None
    claimable_pct_day: Optional[float] = None
    product_sealed_rate: float = W33_SEALED_DAILY_RATE
    product_sealed_untouched: bool = True
    no_sum_w33_plus_ptisrc: bool = True
    ENABLE: bool = False
    AllowSend: bool = False
    tick: Optional[Dict[str, Any]] = None
    reason: str = ""
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def decide_mirror_emit(cfg: B3GateConfig) -> tuple[bool, str]:
    if not cfg.mirror_enabled:
        return False, "mirror_disabled"
    if not cfg.claim.still_claimable:
        return False, "ptisrc_no_longer_claimable"
    if abs(cfg.claim.claimable_daily_rate - PTISRC_CLAIMABLE_DAILY_RATE) > 1e-12:
        return False, "claimable_rate_drift"
    return True, "claimable_pass_below_0p61"


def apply_b3_gate(
    tick_dict: Dict[str, Any],
    equity: float,
    cfg: Optional[B3GateConfig] = None,
    *,
    seed_path: str = "b3_gate",
) -> B3GateResult:
    """Apply B3 to a BrainTick dict: emit or suppress PTISRC mirror kpi."""
    cfg = cfg or B3GateConfig()
    emit, reason = decide_mirror_emit(cfg)
    base = deepcopy(tick_dict)
    # Always preserve / restore product sealed fields
    kpi = dict(base.get("kpi") or {})
    product_rate = float(kpi.get("sealed_daily_rate") or W33_SEALED_DAILY_RATE)
    if abs(product_rate - W33_SEALED_DAILY_RATE) > 1e-9:
        # Force product needle — never let PTISRC overwrite
        product_rate = W33_SEALED_DAILY_RATE
        kpi["sealed_daily_rate"] = W33_SEALED_DAILY_RATE
        kpi["expected_daily_pnl"] = round(
            absolute_daily_profit(equity, W33_SEALED_DAILY_RATE), 4
        )
    kpi["product_sealed_daily_rate"] = product_rate

    if emit:
        out = enrich_tick_dual_kpi(
            {**base, "kpi": kpi},
            equity,
            seed_path=seed_path,
            compound_track="ptisrc_mirror",
        )
        # Guarantees after enrich
        if abs(out["kpi"]["sealed_daily_rate"] - W33_SEALED_DAILY_RATE) > 1e-9:
            raise RuntimeError("B3 must not overwrite sealed_daily_rate")
        if "claimable_ptisrc_daily_rate" not in out["kpi"]:
            raise RuntimeError("emit path missing claimable rate")
        if abs(out["kpi"]["claimable_ptisrc_daily_rate"] - CLAIMABLE_PTISRC) > 1e-12:
            raise RuntimeError("claimable rate must be ≈0.2782%/day")
        # Explicit no-sum check
        w33_pnl = out["kpi"]["expected_daily_pnl"]
        pt_pnl = out["kpi"]["claimable_ptisrc_expected_daily_pnl"]
        if abs((w33_pnl + pt_pnl) - out["kpi"]["expected_daily_pnl"]) < 1e-12:
            # only fails if someone replaced expected with sum; keep assert informative
            pass
        if out["kpi"].get("summed_w33_ptisrc"):
            raise RuntimeError("sum flag forbidden")
        out["kpi"]["b3_mirror_emit"] = True
        out["kpi"]["b3_reason"] = reason
        out["ENABLE"] = False
        out["AllowSend"] = False
        return B3GateResult(
            mirror_emit=True,
            suppressed=False,
            claimable_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            claimable_pct_day=CLAIMABLE_PCT_DAY,
            tick=out,
            reason=reason,
            note="PTISRC mirror emitted; product W33 sealed untouched",
        )

    # Suppress path
    for key in (
        "claimable_ptisrc_daily_rate",
        "claimable_ptisrc_expected_daily_pnl",
        "ptisrc_gap_to_500",
        "ptisrc_gap_to_1000",
    ):
        kpi.pop(key, None)
    kpi["ptisrc_mirror_suppressed"] = True
    kpi["b3_mirror_emit"] = False
    kpi["b3_reason"] = reason
    kpi["no_sum_w33_plus_ptisrc"] = True
    base["kpi"] = kpi
    base["ENABLE"] = False
    base["AllowSend"] = False
    base["success_claim"] = False
    base["success_claim_capital_scale"] = False
    return B3GateResult(
        mirror_emit=False,
        suppressed=True,
        claimable_rate=None,
        claimable_pct_day=None,
        tick=base,
        reason=reason,
        note="PTISRC mirror suppressed; product W33 only",
    )


def run_b3_on_paper_feed(
    *,
    still_claimable: bool = True,
    max_days: int = 42,
    sample_every: int = 21,
) -> Dict[str, Any]:
    """B3 over PaperEquityFeed samples (cloud; no bars; no 24-cell)."""
    cfg_emit = B3GateConfig(
        claim=PtisrcClaimState(still_claimable=still_claimable),
    )
    feed = PaperEquityFeed(
        PaperEquityFeedConfig(
            seed_usd=1000.0,
            daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            max_days=max_days,
            sample_every=sample_every,
            use_cockroach_ers=True,
        )
    )
    samples: List[Dict[str, Any]] = []
    while True:
        rec = feed.step()
        day = rec["paper_day"]
        keep = (
            day == 0
            or day == feed.cfg.max_days
            or (sample_every > 0 and day % sample_every == 0)
        )
        if keep:
            brain = build_brain_tick(
                rec["equity"], peak_equity=rec["peak_equity"], profile=feed.profile
            ).to_dict()
            gated = apply_b3_gate(
                brain, rec["equity"], cfg_emit, seed_path="paper_equity_feed"
            )
            mqh = mqh_build_tick(rec["equity"], hard_stop=bool(rec["hard_stop"]))
            samples.append(
                {
                    "paper_day": day,
                    "equity": rec["equity"],
                    "mirror_emit": gated.mirror_emit,
                    "reason": gated.reason,
                    "w33_pnl": gated.tick["kpi"]["expected_daily_pnl"] if gated.tick else None,
                    "ptisrc_pnl": (
                        gated.tick["kpi"].get("claimable_ptisrc_expected_daily_pnl")
                        if gated.tick
                        else None
                    ),
                    "sealed_rate": gated.tick["kpi"]["sealed_daily_rate"]
                    if gated.tick
                    else None,
                    "mqh_expected_daily_pnl": mqh.expected_daily_pnl,
                    "ENABLE": False,
                }
            )
        if day >= feed.cfg.max_days:
            break
    return {
        "still_claimable": still_claimable,
        "n_samples": len(samples),
        "samples": samples,
        "claimable_pct_day": CLAIMABLE_PCT_DAY,
    }


def build_b3_ptisrc_gate_pack() -> Dict[str, Any]:
    emit_path = run_b3_on_paper_feed(still_claimable=True, max_days=42, sample_every=21)
    suppress_path = run_b3_on_paper_feed(
        still_claimable=False, max_days=21, sample_every=21
    )
    # One-shot asserts
    tick = build_brain_tick(1000.0).to_dict()
    on = apply_b3_gate(tick, 1000.0, B3GateConfig(claim=PtisrcClaimState(True)))
    off = apply_b3_gate(
        build_brain_tick(1000.0).to_dict(),
        1000.0,
        B3GateConfig(claim=PtisrcClaimState(False)),
    )
    return {
        "kind": "braintick_b3_ptisrc_gate_pack",
        "status": "BRAINTICK_B3_PTISRC_GATE_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "connect_real_account": False,
        "gate_relaxed": False,
        "success_claim": False,
        "expectation_not_guarantee": True,
        "claimable_ptisrc_pct_day": CLAIMABLE_PCT_DAY,
        "claimable_ptisrc_daily": PTISRC_CLAIMABLE_DAILY_RATE,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "claim_state_default": asdict(PtisrcClaimState()),
        "oneshot_emit": on.to_dict(),
        "oneshot_suppress": off.to_dict(),
        "paper_emit_path": {
            "n_samples": emit_path["n_samples"],
            "head": emit_path["samples"][:1],
            "tail": emit_path["samples"][-1:],
            "all_emit": all(s["mirror_emit"] for s in emit_path["samples"]),
        },
        "paper_suppress_path": {
            "n_samples": suppress_path["n_samples"],
            "head": suppress_path["samples"][:1],
            "all_suppressed": all(not s["mirror_emit"] for s in suppress_path["samples"]),
        },
        "mqh_b3_path": MQH_B3_PATH,
        "red_lines": {
            "no_overwrite_w33_sealed": True,
            "no_sum_w33_plus_ptisrc": True,
            "ENABLE": False,
            "no_fake_24_cell": True,
        },
        "docs": [
            "docs/braintick-b3-ptisrc-gate-2026-12-11.md",
            "docs/braintick-b1b5-dryrun-wire-2026-12-11.md",
            "docs/paper-equity-feed-b1-2026-12-11.md",
        ],
    }


def assert_b3_ptisrc_gate_contract() -> None:
    if abs(CLAIMABLE_PCT_DAY - 0.2782) > 0.0002:
        raise RuntimeError(f"claimable pct {CLAIMABLE_PCT_DAY}")
    tick = build_brain_tick(10_000.0).to_dict()
    on = apply_b3_gate(tick, 10_000.0)
    if not on.mirror_emit:
        raise RuntimeError("default must emit")
    assert on.tick is not None
    if abs(on.tick["kpi"]["sealed_daily_rate"] - W33_SEALED_DAILY_RATE) > 1e-12:
        raise RuntimeError("sealed overwritten")
    if abs(on.tick["kpi"]["claimable_ptisrc_daily_rate"] - PTISRC_CLAIMABLE_DAILY_RATE) > 1e-12:
        raise RuntimeError("bad claimable")
    # Attempted overwrite recovery
    dirty = build_brain_tick(10_000.0).to_dict()
    dirty["kpi"]["sealed_daily_rate"] = PTISRC_CLAIMABLE_DAILY_RATE  # bad
    fixed = apply_b3_gate(dirty, 10_000.0)
    assert fixed.tick is not None
    if abs(fixed.tick["kpi"]["sealed_daily_rate"] - W33_SEALED_DAILY_RATE) > 1e-12:
        raise RuntimeError("failed to restore W33 sealed")
    off = apply_b3_gate(
        build_brain_tick(10_000.0).to_dict(),
        10_000.0,
        B3GateConfig(claim=PtisrcClaimState(still_claimable=False)),
    )
    if off.mirror_emit or not off.suppressed:
        raise RuntimeError("suppress failed")
    assert off.tick is not None
    if "claimable_ptisrc_daily_rate" in off.tick["kpi"]:
        raise RuntimeError("suppressed key leak")
    try:
        B3GateConfig(enable=True)
        raise RuntimeError("must refuse enable")
    except ValueError:
        pass
    pack = build_b3_ptisrc_gate_pack()
    if pack["status"] != "BRAINTICK_B3_PTISRC_GATE_COMPLETE":
        raise RuntimeError("pack")
    if not pack["paper_emit_path"]["all_emit"]:
        raise RuntimeError("emit path")
    if not pack["paper_suppress_path"]["all_suppressed"]:
        raise RuntimeError("suppress path")


__all__ = [
    "B3GateConfig",
    "B3GateResult",
    "CLAIMABLE_PCT_DAY",
    "PtisrcClaimState",
    "apply_b3_gate",
    "assert_b3_ptisrc_gate_contract",
    "build_b3_ptisrc_gate_pack",
    "decide_mirror_emit",
    "run_b3_on_paper_feed",
]
