"""EquityRiskScale — risk_fraction × equity × scale (NOT broker leverage).

Mirrors ea/portfolio_skeleton/Include/A6PortSkel/Risk/EquityRiskScale.mqh.

Tracks:
  - PROD: MDD hard 8%, degrade from 6% (production gate; ENABLE stays false)
  - RESEARCH_40: MDD hard 40%, degrade from 30% (research / paper sim only)

Red lines: ENABLE=false, AllowSend=false. Expectation ≠ guarantee.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Dict, Optional


class RiskScaleEvent(str, Enum):
    NONE = "RISK_SCALE_NONE"
    UP = "RISK_SCALE_UP"
    DOWN = "RISK_SCALE_DOWN"
    FREEZE = "RISK_SCALE_FREEZE"
    HARD_STOP = "RISK_SCALE_HARD_STOP"


@dataclass(frozen=True)
class RiskScaleProfile:
    name: str
    mdd_hard: float
    mdd_degrade_start: float
    base_risk: float = 0.01
    min_scale: float = 0.50
    max_scale: float = 3.00
    seed_equity: float = 10_000.0
    step_pct: float = 0.25
    delta: float = 0.25
    enable: bool = False
    allow_send: bool = False
    note: str = ""


PROD_PROFILE = RiskScaleProfile(
    name="prod_mdd8",
    mdd_hard=0.08,
    mdd_degrade_start=0.06,
    note="Production Portfolio MDD 8% binding; never ENABLE from this module.",
)

RESEARCH_40_PROFILE = RiskScaleProfile(
    name="research_mdd40",
    mdd_hard=0.40,
    mdd_degrade_start=0.30,  # same 75% ratio as 6/8
    note="RESEARCH_ONLY explosive track; does NOT rewrite production 8% EVENTS.",
)


@dataclass
class RiskScaleSnapshot:
    equity: float
    peak_equity: float
    seed_equity: float
    mdd_pct: float
    base_risk: float
    scale_factor: float
    target_scale: float
    effective_risk: float
    risk_budget_money: float
    min_scale: float
    max_scale: float
    freeze: bool
    hard_stop: bool
    block_new_entries: bool
    event: RiskScaleEvent
    detail: str
    profile: str
    model: str = "risk_fraction_x_equity_NOT_broker_leverage"
    ENABLE: bool = False
    AllowSend: bool = False

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["event"] = self.event.value
        return d


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else hi if v > hi else v


class EquityRiskScale:
    """Stateful scale engine matching CA6EquityRiskScale Evaluate() semantics."""

    def __init__(self, profile: RiskScaleProfile = PROD_PROFILE) -> None:
        if profile.enable or profile.allow_send:
            raise ValueError("EquityRiskScale refuses enable/allow_send=true")
        if profile.mdd_hard <= 0 or profile.mdd_degrade_start < 0:
            raise ValueError("invalid MDD knobs")
        if profile.mdd_degrade_start > profile.mdd_hard:
            raise ValueError("mdd_degrade_start must be ≤ mdd_hard")
        self.profile = profile
        self._seed = float(profile.seed_equity)
        self._scale = 1.0
        self._growth_target = 1.0
        self._last_emitted_scale = 1.0
        self._last_event = RiskScaleEvent.NONE
        self._freeze = False
        self._hard_latched = False
        self._last_detail = "init"
        self._up_n = 0
        self._down_n = 0
        self._freeze_n = 0
        self._hard_n = 0
        self.reset(profile.seed_equity)

    def reset(self, seed_equity: Optional[float] = None) -> None:
        p = self.profile
        if seed_equity is not None and seed_equity > 0:
            self._seed = float(seed_equity)
        self._scale = _clamp(1.0, p.min_scale, p.max_scale)
        self._growth_target = self._scale
        self._last_emitted_scale = self._scale
        self._freeze = False
        self._hard_latched = False
        self._last_event = RiskScaleEvent.NONE
        self._last_detail = "reset"
        self._up_n = self._down_n = self._freeze_n = self._hard_n = 0

    def equity_target_scale(self, equity: float) -> float:
        p = self.profile
        if self._seed <= 0 or equity <= 0 or p.step_pct <= 0:
            return 1.0
        growth = max(0.0, equity / self._seed - 1.0)
        steps = int(growth / p.step_pct + 1.0e-12)
        target = 1.0 + steps * p.delta
        return _clamp(target, p.min_scale, p.max_scale)

    def mdd_overlay_scale(self, target: float, mdd_pct: float) -> float:
        p = self.profile
        if mdd_pct >= p.mdd_hard:
            return p.min_scale
        if mdd_pct < p.mdd_degrade_start:
            return target
        span = p.mdd_hard - p.mdd_degrade_start
        if span <= 0.0:
            return p.min_scale
        t = _clamp((mdd_pct - p.mdd_degrade_start) / span, 0.0, 1.0)
        return target + (p.min_scale - target) * t

    def evaluate(
        self,
        equity: float,
        peak_equity: float,
        mdd_pct: Optional[float] = None,
        drift_alert: bool = False,
    ) -> RiskScaleSnapshot:
        p = self.profile
        if mdd_pct is None:
            if peak_equity <= 0:
                mdd_pct = 0.0
            else:
                mdd_pct = max(0.0, (peak_equity - equity) / peak_equity)
        mdd_pct = max(0.0, float(mdd_pct))

        raw_growth = self.equity_target_scale(equity)
        froze_growth = False

        # Drift freezes equity-growth target only; MDD degrade + hard still apply.
        if drift_alert and not self._hard_latched and mdd_pct < p.mdd_hard:
            if abs(raw_growth - self._growth_target) > 1.0e-12:
                froze_growth = True
            self._freeze = True
        else:
            self._freeze = False
            self._growth_target = raw_growth

        target = self._growth_target
        desired = _clamp(
            self.mdd_overlay_scale(target, mdd_pct), p.min_scale, p.max_scale
        )

        event = RiskScaleEvent.NONE
        detail = "HOLD"
        hard_stop = False
        block_new = False

        if self._hard_latched or mdd_pct >= p.mdd_hard:
            self._hard_latched = True
            desired = p.min_scale
            hard_stop = True
            block_new = True
            event = RiskScaleEvent.HARD_STOP
            detail = f"HARD_STOP_MDD_{int(round(p.mdd_hard * 100))}PCT_SCALE_FLOOR"
        elif froze_growth:
            event = RiskScaleEvent.FREEZE
            detail = "FREEZE_DRIFT_ALERT"
        elif desired > self._scale + 1.0e-12:
            event = RiskScaleEvent.UP
            detail = "SCALE_UP_EQUITY_GROWTH"
        elif desired < self._scale - 1.0e-12:
            event = RiskScaleEvent.DOWN
            detail = (
                "SCALE_DOWN_MDD_DEGRADE"
                if mdd_pct >= p.mdd_degrade_start
                else "SCALE_DOWN"
            )
        else:
            if mdd_pct >= p.mdd_degrade_start:
                detail = "HOLD_MDD_DEGRADE_BAND"
            elif self._freeze:
                detail = "HOLD_FROZEN"
            else:
                detail = "HOLD"

        prev_event = self._last_event
        self._scale = desired
        # Skeleton never ENABLE: always block new entries while ENABLE=false.
        if not p.enable:
            block_new = True

        snap = RiskScaleSnapshot(
            equity=float(equity),
            peak_equity=float(peak_equity),
            seed_equity=self._seed,
            mdd_pct=mdd_pct,
            base_risk=p.base_risk,
            scale_factor=self._scale,
            target_scale=target,
            effective_risk=p.base_risk * self._scale,
            risk_budget_money=p.base_risk * self._scale * float(equity),
            min_scale=p.min_scale,
            max_scale=p.max_scale,
            freeze=self._freeze,
            hard_stop=hard_stop,
            block_new_entries=block_new,
            event=event,
            detail=detail,
            profile=p.name,
            ENABLE=False,
            AllowSend=False,
        )

        will_emit = (event != RiskScaleEvent.NONE and event != prev_event) or (
            abs(snap.scale_factor - self._last_emitted_scale) > 1.0e-9
        )
        if will_emit:
            if event == RiskScaleEvent.UP:
                self._up_n += 1
            elif event == RiskScaleEvent.DOWN:
                self._down_n += 1
            elif event == RiskScaleEvent.FREEZE:
                self._freeze_n += 1
            elif event == RiskScaleEvent.HARD_STOP:
                self._hard_n += 1
            self._last_emitted_scale = snap.scale_factor
            self._last_event = event

        self._last_detail = detail
        return snap

    @property
    def scale(self) -> float:
        return self._scale

    @property
    def effective_risk(self) -> float:
        return self.profile.base_risk * self._scale

    @property
    def hard_latched(self) -> bool:
        return self._hard_latched

    def counts(self) -> Dict[str, int]:
        return {
            "up": self._up_n,
            "down": self._down_n,
            "freeze": self._freeze_n,
            "hard": self._hard_n,
        }
