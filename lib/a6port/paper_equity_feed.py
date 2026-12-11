"""B1 PaperEquityFeed — cloud-runnable paper equity cycle.

Compounds at claimable PTISRC ≈0.2782%/day by default; ERS scales risk_budget only
(does NOT inflate day-rate). Feeds BrainTick DryRun wire each day.

No real account. ENABLE=false. No fake thick-edge 24-cell.
Expectation ≠ guarantee.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from a6port.cockroach_1k_symmetric_scale import (
    CLAIMABLE_PTISRC,
    SEED_1K,
    research_1k_profile,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
    W33_SEED,
    absolute_daily_profit,
)
from a6port.equity_risk_scale import (
    PROD_PROFILE,
    EquityRiskScale,
    RiskScaleProfile,
)
from a6port.trading_brain import classify_stage


@dataclass
class PaperEquitySnapshot:
    """One-shot equity/peak snapshot (B1 bind without cycling)."""

    equity: float
    peak_equity: float

    def snapshot(self) -> Dict[str, float]:
        return {
            "equity": float(self.equity),
            "peak_equity": float(self.peak_equity),
        }


@dataclass
class PaperEquityFeedConfig:
    seed_usd: float = SEED_1K
    # Default: claimable PTISRC ≈0.2782%/day (research needle). Product W33 optional.
    daily_rate: float = PTISRC_CLAIMABLE_DAILY_RATE
    max_days: int = 252
    sample_every: int = 21
    inject_mdd40_at_day: Optional[int] = None
    use_cockroach_ers: bool = True  # RESEARCH_40 + seed=$1k when seed is $1k
    enable: bool = False
    allow_send: bool = False
    connect_real_account: bool = False  # hard refuse if true


class PaperEquityFeed:
    """Stateful B1 paper equity feed — step/day cycle for BrainTick DryRun.

    equity_{t+1} = equity_t * (1 + daily_rate)
    peak = max(peak, equity)
    ERS.evaluate each day → risk_budget$ only (≠ day-rate lift)
    """

    def __init__(self, cfg: Optional[PaperEquityFeedConfig] = None) -> None:
        self.cfg = cfg or PaperEquityFeedConfig()
        if self.cfg.enable or self.cfg.allow_send:
            raise ValueError("PaperEquityFeed refuses enable/allow_send=true")
        if self.cfg.connect_real_account:
            raise ValueError("PaperEquityFeed refuses real account connect")
        if self.cfg.daily_rate <= -1.0 or self.cfg.daily_rate > 0.05:
            raise ValueError("daily_rate out of paper band")
        if self.cfg.seed_usd <= 0:
            raise ValueError("seed_usd must be positive")

        if self.cfg.use_cockroach_ers and abs(self.cfg.seed_usd - SEED_1K) < 1e-9:
            profile = research_1k_profile()
        elif abs(self.cfg.seed_usd - W33_SEED) < 1e-9:
            profile = PROD_PROFILE
        else:
            # Custom seed: RESEARCH_40 knobs with that seed
            base = research_1k_profile() if self.cfg.use_cockroach_ers else PROD_PROFILE
            profile = RiskScaleProfile(
                name=f"{base.name}_seed_{int(self.cfg.seed_usd)}",
                mdd_hard=base.mdd_hard,
                mdd_degrade_start=base.mdd_degrade_start,
                base_risk=base.base_risk,
                min_scale=base.min_scale,
                max_scale=base.max_scale,
                seed_equity=float(self.cfg.seed_usd),
                step_pct=base.step_pct,
                delta=base.delta,
                enable=False,
                allow_send=False,
                note="paper equity feed; ENABLE=false",
            )

        self.profile = profile
        self.engine = EquityRiskScale(profile)
        self.day = 0
        self.equity = float(self.cfg.seed_usd)
        self.peak_equity = float(self.cfg.seed_usd)
        self.daily_rate = float(self.cfg.daily_rate)
        self._hard_latched_day: Optional[int] = None
        self._history: List[Dict[str, Any]] = []

    def snapshot(self) -> Dict[str, float]:
        return {
            "equity": float(self.equity),
            "peak_equity": float(self.peak_equity),
        }

    def _maybe_inject_mdd40(self) -> None:
        inj = self.cfg.inject_mdd40_at_day
        if inj is not None and self.day == inj:
            # Force MDD strictly ≥ 40% (avoid float edge at exactly 0.40).
            self.equity = self.peak_equity * 0.599

    def evaluate_ers(self) -> Dict[str, Any]:
        snap = self.engine.evaluate(
            equity=self.equity, peak_equity=self.peak_equity, mdd_pct=None
        )
        if snap.hard_stop and self._hard_latched_day is None:
            self._hard_latched_day = self.day
        return snap.to_dict()

    def step(self) -> Dict[str, Any]:
        """Advance one paper trading day. Returns day record (pre-wire)."""
        if self.cfg.enable or self.cfg.allow_send:
            raise ValueError("ENABLE/AllowSend must stay false")
        self._maybe_inject_mdd40()
        ers = self.evaluate_ers()
        stage = classify_stage(self.equity)
        rec = {
            "paper_day": self.day,
            "equity": round(self.equity, 6),
            "peak_equity": round(self.peak_equity, 6),
            "daily_rate": self.daily_rate,
            "daily_rate_pct": round(self.daily_rate * 100.0, 4),
            "ptisrc_expected_daily_pnl": round(
                absolute_daily_profit(self.equity, PTISRC_CLAIMABLE_DAILY_RATE), 4
            ),
            "w33_expected_daily_pnl": round(
                absolute_daily_profit(self.equity, W33_SEALED_DAILY_RATE), 4
            ),
            "stage_id": stage.stage_id,
            "ers_scale": ers["scale_factor"],
            "ers_event": ers["event"],
            "ers_risk_budget_money": ers["risk_budget_money"],
            "hard_stop": ers["hard_stop"],
            "ENABLE": False,
            "AllowSend": False,
            "connect_real_account": False,
            "fake_24_cell": False,
            "day_rate_inflated_by_ers": False,
        }
        self._history.append(rec)
        # Compound after recording today's mark
        if self.day < self.cfg.max_days:
            self.equity = self.equity * (1.0 + self.daily_rate)
            self.peak_equity = max(self.peak_equity, self.equity)
            self.day += 1
        return rec

    def run_cycle(
        self,
        *,
        wire_each_day: bool = True,
        wire_cfg: Any = None,
    ) -> Dict[str, Any]:
        """Run max_days paper cycle; optionally B1–B5 DryRun wire each sample day."""
        # Lazy import to avoid cycle at module load
        from a6port.braintick_dryrun_wire import DryRunWireConfig, run_dryrun_wire

        samples: List[Dict[str, Any]] = []
        wire_samples: List[Dict[str, Any]] = []
        stage_hits: Dict[str, int] = {}
        last_stage = ""

        # day 0 through max_days inclusive marks
        for _ in range(self.cfg.max_days + 1):
            rec = self.step()
            stage = rec["stage_id"]
            stage_change = stage != last_stage
            if stage_change:
                stage_hits[stage] = rec["paper_day"]
                last_stage = stage
            keep = (
                rec["paper_day"] == 0
                or rec["paper_day"] == self.cfg.max_days
                or stage_change
                or (
                    self.cfg.sample_every > 0
                    and rec["paper_day"] % self.cfg.sample_every == 0
                )
                or rec["paper_day"] == self.cfg.inject_mdd40_at_day
                or (
                    self._hard_latched_day is not None
                    and rec["paper_day"] == self._hard_latched_day
                )
            )
            if keep:
                samples.append(rec)
                if wire_each_day:
                    snap_feed = PaperEquitySnapshot(
                        equity=rec["equity"], peak_equity=rec["peak_equity"]
                    )
                    wcfg = wire_cfg or DryRunWireConfig(
                        profile=self.profile,
                        ptisrc_still_claimable=True,
                    )
                    wired = run_dryrun_wire(snap_feed, wcfg)
                    if wired.ENABLE or wired.AllowSend or wired.order_send:
                        raise RuntimeError("wire ENABLE leak")
                    wire_samples.append(
                        {
                            "paper_day": rec["paper_day"],
                            "status": wired.status,
                            "stage_id": wired.tick["stage_id"],
                            "serving": wired.tick["serving"],
                            "ENABLE": False,
                            "B1_feed_type": wired.steps["B1"]["feed_type"],
                            "B5_ok": wired.steps["B5"]["ok"],
                            "kpi_ptisrc_pnl": wired.tick.get("kpi", {}).get(
                                "claimable_ptisrc_expected_daily_pnl"
                            ),
                            "kpi_w33_pnl": wired.tick.get("kpi", {}).get(
                                "expected_daily_pnl"
                            ),
                        }
                    )
            if rec["paper_day"] >= self.cfg.max_days:
                break

        final = samples[-1]
        return {
            "kind": "paper_equity_feed_b1_cycle",
            "status": "PAPER_EQUITY_FEED_B1_CYCLE_OK",
            "ENABLE": False,
            "AllowSend": False,
            "connect_real_account": False,
            "fake_24_cell": False,
            "fake_leverage_used": False,
            "gate_relaxed": False,
            "success_claim": False,
            "expectation_not_guarantee": True,
            "seed_usd": self.cfg.seed_usd,
            "daily_rate": self.daily_rate,
            "daily_rate_pct": round(self.daily_rate * 100.0, 4),
            "aligned_claimable_ptisrc": CLAIMABLE_PTISRC,
            "ers_profile": self.profile.name,
            "ers_note": "scale changes risk_budget$ only; sealed/compound day-rate unchanged",
            "stage_first_hit_day": stage_hits,
            "hard_latched_day": self._hard_latched_day,
            "n_days": self.cfg.max_days,
            "n_samples": len(samples),
            "n_wire_samples": len(wire_samples),
            "final": final,
            "samples": samples,
            "wire_samples": wire_samples,
            "brain_tick_aligned": True,
            "no_real_account": True,
        }


def build_paper_equity_feed_pack() -> Dict[str, Any]:
    """Cloud pack: $1k@0.2782% year + MDD40 stress + $10k W33 control."""
    # Primary: $1k × PTISRC 0.2782% × 252d with B1 wire samples
    primary = PaperEquityFeed(
        PaperEquityFeedConfig(
            seed_usd=SEED_1K,
            daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            max_days=252,
            sample_every=42,
            use_cockroach_ers=True,
        )
    ).run_cycle(wire_each_day=True)

    stress = PaperEquityFeed(
        PaperEquityFeedConfig(
            seed_usd=SEED_1K,
            daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
            max_days=40,
            sample_every=10,
            inject_mdd40_at_day=15,
            use_cockroach_ers=True,
        )
    ).run_cycle(wire_each_day=True)

    # Control: product W33 at $10k (not claimable rate) — dual-track honesty
    control = PaperEquityFeed(
        PaperEquityFeedConfig(
            seed_usd=W33_SEED,
            daily_rate=W33_SEALED_DAILY_RATE,
            max_days=63,
            sample_every=63,
            use_cockroach_ers=False,
        )
    ).run_cycle(wire_each_day=True)

    def _light(p: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": p["status"],
            "seed_usd": p["seed_usd"],
            "daily_rate_pct": p["daily_rate_pct"],
            "ers_profile": p["ers_profile"],
            "stage_first_hit_day": p["stage_first_hit_day"],
            "hard_latched_day": p["hard_latched_day"],
            "final": p["final"],
            "n_samples": p["n_samples"],
            "n_wire_samples": p["n_wire_samples"],
            "wire_head": (p["wire_samples"][:1] or [None])[0],
            "wire_tail": (p["wire_samples"][-1:] or [None])[0],
            "ENABLE": False,
        }

    return {
        "kind": "paper_equity_feed_b1_pack",
        "status": "PAPER_EQUITY_FEED_B1_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "connect_real_account": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "fake_leverage_used": False,
        "success_claim": False,
        "expectation_not_guarantee": True,
        "claimable_ptisrc_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4),
        "product_w33_pct_day": round(W33_SEALED_DAILY_RATE * 100.0, 4),
        "paths": {
            "b1_1k_ptisrc_252d": _light(primary),
            "b1_1k_mdd40_stress": _light(stress),
            "b1_10k_w33_control": _light(control),
        },
        "red_lines": {
            "no_real_account": True,
            "ENABLE": False,
            "ers_does_not_inflate_day_rate": True,
            "no_fake_24_cell": True,
        },
        "docs": [
            "docs/paper-equity-feed-b1-2026-12-11.md",
            "docs/braintick-b1b5-dryrun-wire-2026-12-11.md",
            "docs/braintick-paper-loop-contract-2026-12-11.md",
        ],
    }


def assert_paper_equity_feed_contract() -> None:
    # Refuse real account
    try:
        PaperEquityFeed(PaperEquityFeedConfig(connect_real_account=True))
        raise RuntimeError("must refuse real account")
    except ValueError:
        pass
    try:
        PaperEquityFeed(PaperEquityFeedConfig(enable=True))
        raise RuntimeError("must refuse enable")
    except ValueError:
        pass

    pack = build_paper_equity_feed_pack()
    if pack["status"] != "PAPER_EQUITY_FEED_B1_COMPLETE":
        raise RuntimeError("status")
    if pack["ENABLE"] or pack["connect_real_account"] or pack["fake_24_cell"]:
        raise RuntimeError("red line")
    primary = pack["paths"]["b1_1k_ptisrc_252d"]
    if abs(primary["daily_rate_pct"] - 0.2782) > 0.0002:
        raise RuntimeError(f"rate not ~0.2782: {primary['daily_rate_pct']}")
    # $1k * (1.002782)^252 ≈ 2.01k
    fin = primary["final"]["equity"]
    if not (1800.0 < fin < 2300.0):
        raise RuntimeError(f"1k@0.2782% 252d equity unexpected: {fin}")
    if primary["wire_tail"] is None or primary["wire_tail"]["ENABLE"] is not False:
        raise RuntimeError("wire ENABLE")
    stress = pack["paths"]["b1_1k_mdd40_stress"]
    if stress["hard_latched_day"] is None:
        raise RuntimeError("MDD40 must latch")


__all__ = [
    "PaperEquityFeed",
    "PaperEquityFeedConfig",
    "PaperEquitySnapshot",
    "assert_paper_equity_feed_contract",
    "build_paper_equity_feed_pack",
]
