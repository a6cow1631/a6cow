"""BrainTick B1–B5 DryRun wire scaffold.

Aligns docs/braintick-paper-loop-contract-2026-12-11.md §4.
Cloud: exercise with paper equity feed (no bars; no fake 24-cell).
Local-with-bars: swap EquityFeed to account/equity snapshot — still DryRun.

ENABLE=false. AllowSend=false. Never OrderSend. Expectation ≠ guarantee.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Protocol

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
)
from a6port.equity_risk_scale import PROD_PROFILE, RiskScaleProfile
from a6port.paper_equity_feed import PaperEquitySnapshot
from a6port.product_core_freeze import load_freeze, validate_freeze
from a6port.trading_brain import build_brain_tick

# Backward-compatible alias: static one-shot B1 snapshot
PaperEquityFeed = PaperEquitySnapshot


class WireStep(str, Enum):
    B1_EQUITY_FEED = "B1"
    B2_MQH_MIRROR = "B2"
    B3_PTISRC_MIRROR = "B3"
    B4_ORTHOGONAL_HOOKS = "B4"
    B5_ENABLE_LATCH = "B5"


class EquityFeed(Protocol):
    def snapshot(self) -> Dict[str, float]:
        """Return {equity, peak_equity}."""


@dataclass
class LocalAccountEquityFeed:
    """B1 local landing: inject account equity when bars/runtime online.

    Still DryRun — does not OrderSend. Placeholder until local wires AccountInfo.
    """

    equity: float
    peak_equity: float
    source: str = "local_account_stub"

    def snapshot(self) -> Dict[str, float]:
        if self.equity <= 0 or self.peak_equity <= 0:
            raise ValueError("local equity feed requires positive equity/peak")
        return {
            "equity": float(self.equity),
            "peak_equity": float(max(self.peak_equity, self.equity)),
        }


@dataclass
class OrthogonalHook:
    """B4: survivability / HHSO hooks — may adjust weights/horizon, NEVER day-rate."""

    name: str
    kind: str  # survivability_reweight | hhso_horizon | other
    applied: bool = False
    day_rate_touched: bool = False
    detail: str = ""


@dataclass
class DryRunWireConfig:
    ptisrc_mirror_enabled: bool = True  # B3: only if sleeve stack still claimable
    ptisrc_still_claimable: bool = True
    mqh_mirror_path: str = (
        "ea/portfolio_skeleton/Include/A6PortSkel/Brain/TradingBrainTick.mqh"
    )
    profile: RiskScaleProfile = field(default_factory=lambda: PROD_PROFILE)
    enable: bool = False
    allow_send: bool = False


@dataclass
class DryRunWireResult:
    steps: Dict[str, Dict[str, Any]]
    tick: Dict[str, Any]
    ENABLE: bool = False
    AllowSend: bool = False
    order_send: bool = False
    fake_24_cell: bool = False
    status: str = "BRAINTICK_DRYRUN_WIRE_OK"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _b1_bind_feed(feed: EquityFeed) -> Dict[str, Any]:
    snap = feed.snapshot()
    return {
        "step": WireStep.B1_EQUITY_FEED.value,
        "ok": True,
        "feed_type": type(feed).__name__,
        "equity": snap["equity"],
        "peak_equity": snap["peak_equity"],
        "dry_run": True,
        "note": "Paper or local equity snapshot; no OrderSend",
    }


def _b2_mqh_mirror(cfg: DryRunWireConfig, equity: float = 10_000.0) -> Dict[str, Any]:
    from pathlib import Path

    from a6port.braintick_mqh_mirror import (
        MQH_B2_PATH,
        MQH_TICK_PATH,
        assert_mqh_source_red_lines,
        mqh_build_tick,
    )

    root = Path(__file__).resolve().parents[2]
    path = root / cfg.mqh_mirror_path
    b2_path = root / MQH_B2_PATH
    exists = path.is_file()
    b2_exists = b2_path.is_file()
    assert_mqh_source_red_lines()
    tick = mqh_build_tick(equity, hard_stop=False, core_ok=True)
    line = tick.to_mqh_json()
    return {
        "step": WireStep.B2_MQH_MIRROR.value,
        "ok": exists and b2_exists and (not tick.ENABLE) and tick.dry_run,
        "mqh_path": cfg.mqh_mirror_path,
        "mqh_b2_path": MQH_B2_PATH,
        "mqh_tick_path": MQH_TICK_PATH,
        "exists": exists,
        "b2_exists": b2_exists,
        "order_send_forbidden": True,
        "mirror_only": True,
        "events_json": line,
        "mqh_stage_id": tick.stage_id,
        "note": "B2 MQH twin JSON emit; never OrderSend",
    }


def _b3_ptisrc_mirror_gate(cfg: DryRunWireConfig) -> Dict[str, Any]:
    from a6port.braintick_b3_ptisrc_gate import (
        B3GateConfig,
        PtisrcClaimState,
        decide_mirror_emit,
    )

    b3cfg = B3GateConfig(
        mirror_enabled=cfg.ptisrc_mirror_enabled,
        claim=PtisrcClaimState(still_claimable=cfg.ptisrc_still_claimable),
    )
    allow, reason = decide_mirror_emit(b3cfg)
    return {
        "step": WireStep.B3_PTISRC_MIRROR.value,
        "ok": True,
        "mirror_emit": allow,
        "reason": reason,
        "ptisrc_still_claimable": cfg.ptisrc_still_claimable,
        "claimable_rate": PTISRC_CLAIMABLE_DAILY_RATE if allow else None,
        "claimable_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4)
        if allow
        else None,
        "product_sealed_untouched": True,
        "product_sealed_rate": W33_SEALED_DAILY_RATE,
        "no_sum_w33_plus_ptisrc": True,
        "note": "B3 PTISRC gate; mirror kpi only; never overwrite W33 sealed",
    }


def _b4_orthogonal_hooks(
    hooks: Optional[List[OrthogonalHook]] = None,
    *,
    equity: Optional[float] = None,
    peak_equity: Optional[float] = None,
    applied: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if hooks is not None and any(h.day_rate_touched for h in hooks):
        raise RuntimeError("B4 hooks must not touch day-rate")
    if applied is not None:
        out = {
            "step": WireStep.B4_ORTHOGONAL_HOOKS.value,
            "ok": True,
            "hooks": applied.get("hooks") or [],
            "day_rate_injected": False,
            "day_rate_touched": False,
            "day_rate_summed": False,
            "survivability": applied.get("survivability"),
            "hhso": applied.get("hhso"),
            "applied": True,
            "note": "B4 orthogonal weights/horizon; sealed day-rate untouched; no rate sum",
        }
        return out
    # Probe-only stub when called without equity (legacy path)
    hooks = hooks or [
        OrthogonalHook(
            name="survivability_reweight",
            kind="survivability_reweight",
            applied=False,
            detail="sleeve weights; ≠ day-rate",
        ),
        OrthogonalHook(
            name="hhso_horizon",
            kind="hhso_horizon",
            applied=False,
            detail="holding-horizon stack-opt; ≠ day-rate; ≠ HCW entry reopen",
        ),
    ]
    return {
        "step": WireStep.B4_ORTHOGONAL_HOOKS.value,
        "ok": True,
        "hooks": [asdict(h) for h in hooks],
        "day_rate_injected": False,
        "day_rate_touched": False,
        "day_rate_summed": False,
        "equity": equity,
        "peak_equity": peak_equity,
        "note": "Hooks reserved; not folded into tick sealed rate",
    }


def _b5_enable_latch(
    cfg: DryRunWireConfig,
    *,
    applied: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    from a6port.braintick_b5_enable_latch import refuse_enable_request

    refuse_enable_request(
        enable=cfg.enable, allow_send=cfg.allow_send, order_send=False
    )
    out: Dict[str, Any] = {
        "step": WireStep.B5_ENABLE_LATCH.value,
        "ok": True,
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "latched_by_tick": True,
        "live_trading_opened": False,
        "note": "B5 hard latch; ENABLE never opened by BrainTick wire",
    }
    if applied is not None:
        out["applied"] = True
        out["unlock_attempt_rejected"] = applied.get("unlock_attempt_rejected", False)
        out["rejected_fields"] = applied.get("rejected_fields") or []
        out["reason"] = applied.get("reason")
        out["parent_signed"] = applied.get("parent_signed", False)
    return out


def run_dryrun_wire(
    feed: EquityFeed,
    cfg: Optional[DryRunWireConfig] = None,
    hooks: Optional[List[OrthogonalHook]] = None,
) -> DryRunWireResult:
    """Execute B1→B5 once against an equity feed. Always DryRun."""
    cfg = cfg or DryRunWireConfig()
    if cfg.enable or cfg.allow_send:
        raise ValueError("dryrun wire refuses enable/allow_send=true")

    freeze = load_freeze()
    core_ok, core_errors = validate_freeze(freeze)
    if not core_ok:
        raise RuntimeError(f"freeze failed: {core_errors}")

    from a6port.braintick_b3_ptisrc_gate import (
        B3GateConfig,
        PtisrcClaimState,
        apply_b3_gate,
    )
    from a6port.braintick_b4_orthogonal_hooks import apply_b4_hooks
    from a6port.braintick_b5_enable_latch import apply_b5_latch

    if hooks is not None and any(h.day_rate_touched for h in hooks):
        raise RuntimeError("B4 hooks must not touch day-rate")

    b1 = _b1_bind_feed(feed)
    snap = feed.snapshot()
    b2 = _b2_mqh_mirror(cfg, equity=snap["equity"])

    tick = build_brain_tick(
        snap["equity"],
        peak_equity=snap["peak_equity"],
        profile=cfg.profile,
        freeze_doc=freeze,
    )
    tick_d = tick.to_dict()
    b3cfg = B3GateConfig(
        mirror_enabled=cfg.ptisrc_mirror_enabled,
        claim=PtisrcClaimState(still_claimable=cfg.ptisrc_still_claimable),
    )
    gated = apply_b3_gate(tick_d, snap["equity"], b3cfg, seed_path="dryrun_wire")
    tick_d = gated.tick or tick_d
    b3 = _b3_ptisrc_mirror_gate(cfg)
    b3["mirror_emit"] = gated.mirror_emit
    b3["reason"] = gated.reason
    b3["applied"] = True
    b3["claimable_rate"] = gated.claimable_rate
    b3["claimable_pct_day"] = gated.claimable_pct_day

    b4_res = apply_b4_hooks(
        tick_d, snap["equity"], snap["peak_equity"]
    )
    tick_d = b4_res.tick or tick_d
    b4 = _b4_orthogonal_hooks(
        hooks,
        equity=snap["equity"],
        peak_equity=snap["peak_equity"],
        applied=b4_res.to_dict(),
    )

    tick_d["exec"] = {
        **dict(tick_d.get("exec") or {}),
        "dry_run": True,
        "allow_send": False,
        "order_send": False,
        "wire": "B1-B5",
        "b3_reason": gated.reason,
        "b4_surv_event": (b4_res.survivability or {}).get("event"),
        "b4_hhso_mode": (b4_res.hhso or {}).get("mode"),
    }
    b5_res = apply_b5_latch(tick_d)
    tick_d = b5_res.tick or tick_d
    b5 = _b5_enable_latch(cfg, applied=b5_res.to_dict())

    if not b2["ok"]:
        status = "BRAINTICK_DRYRUN_WIRE_MQH_MISSING"
    else:
        status = "BRAINTICK_DRYRUN_WIRE_OK"

    return DryRunWireResult(
        steps={
            "B1": b1,
            "B2": b2,
            "B3": b3,
            "B4": b4,
            "B5": b5,
        },
        tick=tick_d,
        ENABLE=False,
        AllowSend=False,
        order_send=False,
        fake_24_cell=False,
        status=status,
    )


def build_dryrun_wire_pack() -> Dict[str, Any]:
    """Cloud pack: paper-feed wire + local-stub contract + landing checklist."""
    # B1 cycling feed (claimable 0.2782%/day) → one snapshot for single wire smoke
    from a6port.paper_equity_feed import PaperEquityFeed as CyclingFeed
    from a6port.paper_equity_feed import PaperEquityFeedConfig

    cycle = CyclingFeed(
        PaperEquityFeedConfig(
            seed_usd=1000.0,
            daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            max_days=63,
            sample_every=63,
            use_cockroach_ers=True,
        )
    ).run_cycle(wire_each_day=False)
    final = cycle["final"]
    feed = PaperEquitySnapshot(equity=final["equity"], peak_equity=final["peak_equity"])
    wired = run_dryrun_wire(feed)

    # Claimable off → B3 suppresses mirror
    suppressed = run_dryrun_wire(
        feed,
        DryRunWireConfig(ptisrc_still_claimable=False),
    )

    # Local stub shape (no real account — scaffold only)
    local_stub = LocalAccountEquityFeed(
        equity=10_000.0, peak_equity=10_000.0, source="scaffold_stub"
    )
    local_wired = run_dryrun_wire(local_stub)

    landing = [
        {
            "step": "B1",
            "when_bars": "Replace PaperEquityFeed with LocalAccountEquityFeed(AccountInfo equity)",
        },
        {
            "step": "B2",
            "when_bars": "Log A6BrainTickToJson each day; MQH never OrderSend",
        },
        {
            "step": "B3",
            "when_bars": "Emit PTISRC mirror only if sleeve stack still claimable",
        },
        {
            "step": "B4",
            "when_bars": "Optionally call survivability/HHSO hooks; forbid day-rate write",
        },
        {
            "step": "B5",
            "when_bars": "Assert ENABLE=false / AllowSend=false every tick before any exec path",
        },
    ]

    return {
        "kind": "braintick_b1b5_dryrun_wire_pack",
        "status": "BRAINTICK_DRYRUN_WIRE_SCAFFOLD_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "expectation_not_guarantee": True,
        "claimable_holds_ptisrc": PTISRC_CLAIMABLE_DAILY_RATE,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "aligned_paper_loop": "docs/braintick-paper-loop-contract-2026-12-11.md",
        "wire_paper_feed": wired.to_dict(),
        "wire_ptisrc_suppressed": {
            "status": suppressed.status,
            "B3": suppressed.steps["B3"],
            "kpi_flags": {
                "ptisrc_mirror_suppressed": suppressed.tick["kpi"].get(
                    "ptisrc_mirror_suppressed"
                ),
                "has_claimable_ptisrc_daily_rate": "claimable_ptisrc_daily_rate"
                in suppressed.tick["kpi"],
            },
        },
        "wire_local_stub": local_wired.to_dict(),
        "landing_when_bars": landing,
        "mqh": {
            "path": "ea/portfolio_skeleton/Include/A6PortSkel/Brain/TradingBrainTick.mqh",
            "wire_header": "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickDryRunWire.mqh",
            "b2_mirror": "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickB2MqhMirror.mqh",
        },
        "docs": [
            "docs/braintick-b1b5-dryrun-wire-2026-12-11.md",
            "docs/braintick-b2-mqh-mirror-2026-12-11.md",
            "docs/braintick-paper-loop-contract-2026-12-11.md",
        ],
    }


def assert_dryrun_wire_contract() -> None:
    pack = build_dryrun_wire_pack()
    if pack["status"] != "BRAINTICK_DRYRUN_WIRE_SCAFFOLD_COMPLETE":
        raise RuntimeError("status")
    if pack["ENABLE"] or pack["AllowSend"] or pack["fake_24_cell"]:
        raise RuntimeError("red line")
    w = pack["wire_paper_feed"]
    if w["tick"]["ENABLE"] or w["tick"]["AllowSend"]:
        raise RuntimeError("tick enable leak")
    if not w["steps"]["B2"]["ok"]:
        raise RuntimeError("MQH mirror missing")
    if not w["steps"]["B5"]["ok"]:
        raise RuntimeError("B5 latch")
    if pack["wire_ptisrc_suppressed"]["kpi_flags"]["has_claimable_ptisrc_daily_rate"]:
        raise RuntimeError("suppressed path must not emit claimable rate key")
    # B4 day-rate touch must raise
    try:
        run_dryrun_wire(
            PaperEquitySnapshot(10_000.0, 10_000.0),
            hooks=[
                OrthogonalHook(
                    name="bad",
                    kind="other",
                    day_rate_touched=True,
                )
            ],
        )
        raise RuntimeError("B4 must reject day_rate_touched")
    except RuntimeError as e:
        if "day-rate" not in str(e):
            raise


__all__ = [
    "DryRunWireConfig",
    "DryRunWireResult",
    "LocalAccountEquityFeed",
    "OrthogonalHook",
    "PaperEquityFeed",
    "PaperEquitySnapshot",
    "WireStep",
    "assert_dryrun_wire_contract",
    "build_dryrun_wire_pack",
    "run_dryrun_wire",
]
