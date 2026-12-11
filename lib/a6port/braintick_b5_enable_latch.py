"""B5 ENABLE latch — hard-lock ENABLE / AllowSend / OrderSend.

BrainTick never opens live trading. Parent sign-off is external to this latch.
ENABLE=false. No fake thick-edge 24-cell. Claimable PTISRC ≈0.2782%/day is
research mirror only — not a product ENABLE key.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
)
from a6port.paper_equity_feed import PaperEquityFeed, PaperEquityFeedConfig
from a6port.trading_brain import build_brain_tick

CLAIMABLE_PCT_DAY = round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4)
MQH_B5_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickB5EnableLatch.mqh"
)

LATCH_REASON = "b5_hard_latch_pre_parent_signoff"
UNLOCK_KEYS = (
    "ENABLE",
    "AllowSend",
    "allow_send",
    "order_send",
    "success_claim",
    "success_claim_capital_scale",
)


@dataclass
class B5LatchConfig:
    """Config is always locked; true flags raise."""

    enable: bool = False
    allow_send: bool = False
    order_send: bool = False
    parent_signed: bool = False  # even if true, this module still refuses live open
    reason: str = LATCH_REASON

    def __post_init__(self) -> None:
        if self.enable or self.allow_send or self.order_send:
            raise ValueError("B5 refuses enable/allow_send/order_send=true")


@dataclass
class B5LatchResult:
    step: str = "B5"
    ok: bool = True
    ENABLE: bool = False
    AllowSend: bool = False
    order_send: bool = False
    dry_run: bool = True
    latched: bool = True
    unlock_attempt_rejected: bool = False
    rejected_fields: List[str] = field(default_factory=list)
    reason: str = LATCH_REASON
    parent_signed: bool = False
    live_trading_opened: bool = False
    tick: Optional[Dict[str, Any]] = None
    note: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def detect_unlock_attempt(tick_dict: Dict[str, Any]) -> List[str]:
    """Return field names that would open live / send / claim success."""
    bad: List[str] = []
    for k in ("ENABLE", "AllowSend", "success_claim", "success_claim_capital_scale"):
        if tick_dict.get(k) is True:
            bad.append(k)
    exec_block = dict(tick_dict.get("exec") or {})
    for k in ("allow_send", "order_send"):
        if exec_block.get(k) is True:
            bad.append(f"exec.{k}")
    if exec_block.get("dry_run") is False:
        bad.append("exec.dry_run=false")
    return bad


def apply_b5_latch(
    tick_dict: Dict[str, Any],
    cfg: Optional[B5LatchConfig] = None,
) -> B5LatchResult:
    """Force-latch all live/send flags false on a BrainTick dict."""
    cfg = cfg or B5LatchConfig()
    rejected = detect_unlock_attempt(tick_dict)
    out = deepcopy(tick_dict)

    out["ENABLE"] = False
    out["AllowSend"] = False
    out["success_claim"] = False
    out["success_claim_capital_scale"] = False

    exec_block = dict(out.get("exec") or {})
    exec_block["dry_run"] = True
    exec_block["allow_send"] = False
    exec_block["order_send"] = False
    exec_block["b5_latched"] = True
    exec_block["b5_reason"] = cfg.reason
    exec_block["b5_parent_signed"] = bool(cfg.parent_signed)
    # Parent sign-off is recorded but never opens OrderSend here
    exec_block["b5_live_trading_opened"] = False
    out["exec"] = exec_block

    kpi = dict(out.get("kpi") or {})
    kpi["b5_latched"] = True
    kpi["b5_reason"] = cfg.reason
    kpi["b5_ENABLE"] = False
    kpi["b5_AllowSend"] = False
    kpi["b5_order_send"] = False
    kpi["b5_unlock_attempt_rejected"] = bool(rejected)
    if rejected:
        kpi["b5_rejected_fields"] = list(rejected)
    # Preserve claimable research needle context without opening ENABLE
    kpi.setdefault("product_sealed_daily_rate", W33_SEALED_DAILY_RATE)
    out["kpi"] = kpi

    return B5LatchResult(
        unlock_attempt_rejected=bool(rejected),
        rejected_fields=rejected,
        reason=cfg.reason,
        parent_signed=bool(cfg.parent_signed),
        live_trading_opened=False,
        tick=out,
        note=(
            "Hard latch: ENABLE/AllowSend/OrderSend forced false; "
            "parent sign-off ≠ auto-open"
            + (f"; rejected={rejected}" if rejected else "")
        ),
    )


def refuse_enable_request(
    enable: bool = False,
    allow_send: bool = False,
    order_send: bool = False,
) -> Dict[str, Any]:
    """B5 gate used by wire config / EA: refuse any open request."""
    refused = bool(enable or allow_send or order_send)
    if refused:
        raise ValueError("B5 refuses enable/allow_send/order_send=true")
    return {
        "refused": False,
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "reason": LATCH_REASON,
    }


def run_b5_on_paper_feed(
    *,
    max_days: int = 42,
    sample_every: int = 21,
    inject_unlock_on_day: Optional[int] = None,
) -> Dict[str, Any]:
    """PaperEquityFeed samples through B5 latch (cloud; no bars; no 24-cell)."""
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
            or (inject_unlock_on_day is not None and day == inject_unlock_on_day)
        )
        if keep:
            brain = build_brain_tick(
                rec["equity"], peak_equity=rec["peak_equity"], profile=feed.profile
            ).to_dict()
            if inject_unlock_on_day is not None and day == inject_unlock_on_day:
                brain["ENABLE"] = True
                brain["AllowSend"] = True
                brain["exec"] = {
                    **dict(brain.get("exec") or {}),
                    "allow_send": True,
                    "order_send": True,
                    "dry_run": False,
                }
            latched = apply_b5_latch(brain)
            assert latched.tick is not None
            samples.append(
                {
                    "paper_day": day,
                    "equity": rec["equity"],
                    "ENABLE": latched.tick["ENABLE"],
                    "AllowSend": latched.tick["AllowSend"],
                    "order_send": latched.tick["exec"]["order_send"],
                    "dry_run": latched.tick["exec"]["dry_run"],
                    "unlock_attempt_rejected": latched.unlock_attempt_rejected,
                    "rejected_fields": latched.rejected_fields,
                    "live_trading_opened": latched.live_trading_opened,
                }
            )
        if day >= feed.cfg.max_days:
            break
    return {
        "n_samples": len(samples),
        "samples": samples,
        "all_enable_false": all(s["ENABLE"] is False for s in samples),
        "all_allow_send_false": all(s["AllowSend"] is False for s in samples),
        "all_order_send_false": all(s["order_send"] is False for s in samples),
        "all_dry_run": all(s["dry_run"] is True for s in samples),
        "all_no_live": all(s["live_trading_opened"] is False for s in samples),
        "claimable_pct_day": CLAIMABLE_PCT_DAY,
    }


def build_b5_enable_latch_pack() -> Dict[str, Any]:
    path = run_b5_on_paper_feed(max_days=42, sample_every=21)
    unlock_path = run_b5_on_paper_feed(
        max_days=21, sample_every=21, inject_unlock_on_day=0
    )
    tick = build_brain_tick(1000.0).to_dict()
    on = apply_b5_latch(tick)
    dirty = build_brain_tick(1000.0).to_dict()
    dirty["ENABLE"] = True
    dirty["AllowSend"] = True
    dirty["exec"] = {"dry_run": False, "allow_send": True, "order_send": True}
    forced = apply_b5_latch(dirty)
    assert forced.tick is not None
    return {
        "kind": "braintick_b5_enable_latch_pack",
        "status": "BRAINTICK_B5_ENABLE_LATCH_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "fake_24_cell": False,
        "connect_real_account": False,
        "gate_relaxed": False,
        "success_claim": False,
        "expectation_not_guarantee": True,
        "live_trading_opened": False,
        "claimable_ptisrc_pct_day": CLAIMABLE_PCT_DAY,
        "product_w33_daily": W33_SEALED_DAILY_RATE,
        "oneshot": on.to_dict(),
        "unlock_inject_forced_false": {
            "rejected": forced.unlock_attempt_rejected,
            "rejected_fields": forced.rejected_fields,
            "ENABLE": forced.tick["ENABLE"],
            "AllowSend": forced.tick["AllowSend"],
            "order_send": forced.tick["exec"]["order_send"],
            "dry_run": forced.tick["exec"]["dry_run"],
        },
        "paper_path": {
            "n_samples": path["n_samples"],
            "head": path["samples"][:1],
            "tail": path["samples"][-1:],
            "all_enable_false": path["all_enable_false"],
            "all_allow_send_false": path["all_allow_send_false"],
            "all_order_send_false": path["all_order_send_false"],
            "all_dry_run": path["all_dry_run"],
            "all_no_live": path["all_no_live"],
        },
        "paper_unlock_inject": {
            "n_samples": unlock_path["n_samples"],
            "all_enable_false": unlock_path["all_enable_false"],
            "any_rejected": any(
                s["unlock_attempt_rejected"] for s in unlock_path["samples"]
            ),
        },
        "mqh_b5_path": MQH_B5_PATH,
        "skeleton": {
            "B1": "PaperEquityFeed",
            "B2": "MQH mirror",
            "B3": "PTISRC gate ≈0.2782%/day",
            "B4": "orthogonal hooks (no day-rate)",
            "B5": "ENABLE latch",
            "status": "BRAINTICK_B1B5_SKELETON_COMPLETE",
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "order_send": False,
            "no_fake_24_cell": True,
            "parent_signoff_not_auto_open": True,
        },
        "docs": [
            "docs/braintick-b5-enable-latch-2026-12-11.md",
            "docs/braintick-b4-orthogonal-hooks-2026-12-11.md",
            "docs/braintick-b3-ptisrc-gate-2026-12-11.md",
            "docs/braintick-b1b5-dryrun-wire-2026-12-11.md",
        ],
    }


def assert_b5_enable_latch_contract() -> None:
    try:
        B5LatchConfig(enable=True)
        raise RuntimeError("must refuse enable")
    except ValueError:
        pass
    try:
        refuse_enable_request(allow_send=True)
        raise RuntimeError("must refuse allow_send")
    except ValueError:
        pass
    tick = build_brain_tick(1000.0).to_dict()
    r = apply_b5_latch(tick)
    assert r.tick is not None
    if r.tick["ENABLE"] or r.tick["AllowSend"] or r.tick["exec"]["order_send"]:
        raise RuntimeError("latch failed")
    if not r.tick["exec"]["dry_run"]:
        raise RuntimeError("dry_run must stay true")
    dirty = build_brain_tick(1000.0).to_dict()
    dirty["ENABLE"] = True
    dirty["AllowSend"] = True
    dirty["exec"] = {"dry_run": False, "allow_send": True, "order_send": True}
    forced = apply_b5_latch(dirty)
    assert forced.tick is not None
    if not forced.unlock_attempt_rejected:
        raise RuntimeError("must reject unlock")
    if forced.tick["ENABLE"] or forced.tick["AllowSend"]:
        raise RuntimeError("forced open leaked")
    if forced.tick["exec"]["order_send"] or not forced.tick["exec"]["dry_run"]:
        raise RuntimeError("order path leaked")
    # parent_signed still refuses live open
    signed = apply_b5_latch(tick, B5LatchConfig(parent_signed=True))
    if signed.live_trading_opened or signed.tick["ENABLE"]:  # type: ignore[index]
        raise RuntimeError("parent_signed must not auto-open")
    pack = build_b5_enable_latch_pack()
    if pack["status"] != "BRAINTICK_B5_ENABLE_LATCH_COMPLETE":
        raise RuntimeError("pack")
    if pack["skeleton"]["status"] != "BRAINTICK_B1B5_SKELETON_COMPLETE":
        raise RuntimeError("skeleton")
    if not pack["paper_path"]["all_enable_false"]:
        raise RuntimeError("paper enable")
    if not pack["paper_unlock_inject"]["any_rejected"]:
        raise RuntimeError("unlock inject")


__all__ = [
    "B5LatchConfig",
    "B5LatchResult",
    "LATCH_REASON",
    "apply_b5_latch",
    "assert_b5_enable_latch_contract",
    "build_b5_enable_latch_pack",
    "detect_unlock_attempt",
    "refuse_enable_request",
    "run_b5_on_paper_feed",
]
