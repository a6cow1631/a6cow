"""B2 MQH BrainTick mirror — Python twin of TradingBrainTick.mqh.

Cloud-runnable: bind PaperEquityFeed → emit MQH-compatible JSON lines.
ENABLE=false. Never OrderSend. No fake thick-edge 24-cell.
Parity with ea/.../TradingBrainTick.mqh constants / formulas.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    W33_SEALED_DAILY_RATE,
)
from a6port.paper_equity_feed import (
    PaperEquityFeed,
    PaperEquityFeedConfig,
    PaperEquitySnapshot,
)
from a6port.trading_brain import (
    S3_LARGE_BAND_FLOOR,
    S4_STABLE_500_EQUITY,
    S5_STABLE_1000_EQUITY,
    classify_stage,
    sentence1_progress,
    sentence2_ready,
    serving_mode,
)

# --- MQH Types.mqh / TradingBrainTick.mqh locked constants ---
A6_BRAIN_S3_LARGE_BAND_FLOOR = 350_000.0
A6_BRAIN_S4_STABLE_500_EQUITY = 591_017.0
A6_BRAIN_S5_STABLE_1000_EQUITY = 1_182_033.0
A6_BRAIN_W33_SEED = 10_000.0
A6_BRAIN_W33_SEALED_DAILY_RATE = 0.000846
A6_BRAIN_VERSION = "v1.1_sentence_progress_2026_12_10"

MQH_TICK_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/TradingBrainTick.mqh"
)
MQH_WIRE_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickDryRunWire.mqh"
)
MQH_B2_PATH = (
    "ea/portfolio_skeleton/Include/A6PortSkel/Brain/BrainTickB2MqhMirror.mqh"
)

REPO_ROOT = Path(__file__).resolve().parents[2]


def mqh_classify_stage_id(equity: float) -> str:
    """Mirror A6BrainClassifyStageId."""
    if equity + 1.0e-9 >= A6_BRAIN_S5_STABLE_1000_EQUITY:
        return "S5"
    if equity + 1.0e-9 >= A6_BRAIN_S4_STABLE_500_EQUITY:
        return "S4"
    if equity + 1.0e-9 >= A6_BRAIN_S3_LARGE_BAND_FLOOR:
        return "S3"
    if equity + 1.0e-9 >= 100_000.0:
        return "S2"
    if equity + 1.0e-9 >= 50_000.0:
        return "S1"
    return "S0"


def mqh_serving_mode(stage_id: str, hard_stop: bool) -> str:
    """Mirror A6BrainServingMode."""
    if hard_stop:
        return "neither"
    if stage_id in ("S4", "S5"):
        return "stable_output"
    return "compounding"


def mqh_sentence1_progress(equity: float) -> float:
    """Mirror A6BrainSentence1Progress (NormalizeDouble 6)."""
    span = A6_BRAIN_S3_LARGE_BAND_FLOOR - A6_BRAIN_W33_SEED
    if span <= 0.0:
        return 0.0
    raw = (equity - A6_BRAIN_W33_SEED) / span
    if raw < 0.0:
        return 0.0
    if raw > 1.0:
        return 1.0
    return round(raw, 6)


def mqh_sentence2_ready(
    equity: float, expected_daily: float, core_ok: bool, hard_stop: bool
) -> bool:
    return (
        core_ok
        and not hard_stop
        and equity + 1.0e-9 >= A6_BRAIN_S4_STABLE_500_EQUITY
        and expected_daily + 1.0e-9 >= 500.0
    )


@dataclass
class MqhBrainTick:
    stage_id: str
    serving: str
    equity: float
    expected_daily_pnl: float
    sentence1_progress: float
    sentence2_ready: bool
    core_ok: bool
    hard_stop: bool
    dry_run: bool = True
    allow_send: bool = False
    ENABLE: bool = False
    success_claim_capital_scale: bool = False
    capability_claim_100x_3y: bool = False
    detail: str = ""
    brain_version: str = A6_BRAIN_VERSION
    sealed_daily_rate: float = A6_BRAIN_W33_SEALED_DAILY_RATE
    fake_leverage_used: bool = False
    expectation_not_guarantee: bool = True
    b2_source: str = "mqh_mirror_py"
    paper_day: Optional[int] = None

    def to_mqh_json(self) -> str:
        """Match A6BrainTickToJson field set (compact EVENTS line)."""
        # detail may contain quotes — strip for safe mirror log
        detail = self.detail.replace('"', "'")
        return (
            f'{{"brain_version":"{self.brain_version}","stage_id":"{self.stage_id}",'
            f'"serving":"{self.serving}","equity":{self.equity:.4f},'
            f'"expected_daily_pnl":{self.expected_daily_pnl:.4f},'
            f'"sentence1_progress":{self.sentence1_progress:.6f},'
            f'"sentence2_ready":{str(self.sentence2_ready).lower()},'
            f'"core_ok":{str(self.core_ok).lower()},'
            f'"hard_stop":{str(self.hard_stop).lower()},'
            f'"dry_run":true,"allow_send":false,"ENABLE":false,'
            f'"success_claim_capital_scale":false,'
            f'"capability_claim_100x_3y":false,'
            f'"sealed_daily_rate":{self.sealed_daily_rate:.6f},'
            f'"fake_leverage_used":false,'
            f'"expectation_not_guarantee":true,"detail":"{detail}"}}'
        )

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def mqh_build_tick(
    equity: float,
    *,
    hard_stop: bool = False,
    core_ok: bool = True,
    paper_day: Optional[int] = None,
) -> MqhBrainTick:
    """Mirror A6BrainBuildTick — product W33 sealed pnl only."""
    if equity <= 0:
        raise ValueError("equity must be positive")
    stage_id = mqh_classify_stage_id(equity)
    serving = mqh_serving_mode(stage_id, hard_stop)
    expected = round(equity * A6_BRAIN_W33_SEALED_DAILY_RATE, 4)
    s1 = mqh_sentence1_progress(equity)
    s2 = mqh_sentence2_ready(equity, expected, core_ok, hard_stop)
    detail = (
        f"{stage_id}/{serving}; s1={s1:.3f}; "
        f"s2_ready={'true' if s2 else 'false'}; "
        f"core_ok={'true' if core_ok else 'false'}; DryRun"
    )
    return MqhBrainTick(
        stage_id=stage_id,
        serving=serving,
        equity=round(equity, 4),
        expected_daily_pnl=expected,
        sentence1_progress=s1,
        sentence2_ready=s2,
        core_ok=core_ok,
        hard_stop=hard_stop,
        detail=detail,
        paper_day=paper_day,
    )


def assert_mqh_constants_aligned() -> None:
    """Python trading_brain needles must match MQH #defines."""
    if abs(S3_LARGE_BAND_FLOOR - A6_BRAIN_S3_LARGE_BAND_FLOOR) > 1e-6:
        raise RuntimeError("S3 mismatch")
    if abs(S4_STABLE_500_EQUITY - A6_BRAIN_S4_STABLE_500_EQUITY) > 1.0:
        raise RuntimeError("S4 mismatch")
    if abs(S5_STABLE_1000_EQUITY - A6_BRAIN_S5_STABLE_1000_EQUITY) > 1.0:
        raise RuntimeError("S5 mismatch")
    if abs(W33_SEALED_DAILY_RATE - A6_BRAIN_W33_SEALED_DAILY_RATE) > 1e-9:
        raise RuntimeError("W33 rate mismatch")


def assert_mqh_files_present() -> Dict[str, bool]:
    found = {
        "TradingBrainTick.mqh": (REPO_ROOT / MQH_TICK_PATH).is_file(),
        "BrainTickDryRunWire.mqh": (REPO_ROOT / MQH_WIRE_PATH).is_file(),
        "BrainTickB2MqhMirror.mqh": (REPO_ROOT / MQH_B2_PATH).is_file(),
    }
    if not found["TradingBrainTick.mqh"] or not found["BrainTickDryRunWire.mqh"]:
        raise RuntimeError(f"MQH mirror files missing: {found}")
    return found


def assert_mqh_source_red_lines() -> None:
    """Scan MQH sources for OrderSend / ENABLE=true leaks."""
    for rel in (MQH_TICK_PATH, MQH_WIRE_PATH, MQH_B2_PATH):
        path = REPO_ROOT / rel
        if not path.is_file():
            if rel == MQH_B2_PATH:
                continue
            raise RuntimeError(f"missing {rel}")
        text = path.read_text(encoding="utf-8", errors="replace")
        if re.search(r"\bOrderSend\s*\(", text):
            raise RuntimeError(f"{rel} must not call OrderSend")
        if re.search(r"ENABLE\s*=\s*true", text, re.I):
            raise RuntimeError(f"{rel} must not set ENABLE=true")


def parity_vs_python_brain(equity: float, hard_stop: bool = False) -> Dict[str, Any]:
    """Compare MQH-mirror formulas to trading_brain helpers."""
    mqh = mqh_build_tick(equity, hard_stop=hard_stop, core_ok=True)
    st = classify_stage(equity)
    py_serving = serving_mode(st, hard_stop)
    py_s1 = sentence1_progress(equity)
    py_expected = round(equity * W33_SEALED_DAILY_RATE, 4)
    py_s2 = sentence2_ready(equity, py_expected, True, hard_stop)
    ok = (
        mqh.stage_id == st.stage_id
        and mqh.serving == py_serving
        and abs(mqh.sentence1_progress - py_s1) < 1e-9
        and mqh.sentence2_ready == py_s2
        and abs(mqh.expected_daily_pnl - py_expected) < 1e-9
    )
    return {
        "equity": equity,
        "ok": ok,
        "mqh_stage": mqh.stage_id,
        "py_stage": st.stage_id,
        "mqh_serving": mqh.serving,
        "py_serving": py_serving,
        "mqh_s1": mqh.sentence1_progress,
        "py_s1": py_s1,
        "mqh_s2": mqh.sentence2_ready,
        "py_s2": py_s2,
    }


def bind_paper_equity_feed_to_mqh_mirror(
    feed: Optional[PaperEquityFeed] = None,
    *,
    max_days: int = 63,
    sample_every: int = 21,
) -> Dict[str, Any]:
    """B2: run PaperEquityFeed; emit MQH JSON lines for sample days."""
    assert_mqh_constants_aligned()
    files = assert_mqh_files_present()
    assert_mqh_source_red_lines()

    if feed is None:
        feed = PaperEquityFeed(
            PaperEquityFeedConfig(
                seed_usd=1000.0,
                daily_rate=PTISRC_CLAIMABLE_DAILY_RATE,
                max_days=max_days,
                sample_every=sample_every,
                use_cockroach_ers=True,
            )
        )

    events: List[Dict[str, Any]] = []
    parity_rows: List[Dict[str, Any]] = []
    # Drive feed without nested wire; we emit MQH mirror ourselves
    # Reset-style: use feed's step loop manually for control
    while True:
        rec = feed.step()
        day = rec["paper_day"]
        keep = (
            day == 0
            or day == feed.cfg.max_days
            or (sample_every > 0 and day % sample_every == 0)
            or rec["hard_stop"]
        )
        if keep:
            tick = mqh_build_tick(
                rec["equity"],
                hard_stop=bool(rec["hard_stop"]),
                core_ok=True,
                paper_day=day,
            )
            if tick.ENABLE or tick.allow_send:
                raise RuntimeError("MQH mirror ENABLE leak")
            line = tick.to_mqh_json()
            # Must parse as JSON
            parsed = json.loads(line)
            if parsed.get("ENABLE") is not False:
                raise RuntimeError("JSON ENABLE")
            if parsed.get("allow_send") is not False:
                raise RuntimeError("JSON allow_send")
            events.append(
                {
                    "paper_day": day,
                    "mqh_json": line,
                    "tick": tick.to_dict(),
                    "feed_equity": rec["equity"],
                    "feed_daily_rate_pct": rec["daily_rate_pct"],
                    "ers_scale": rec["ers_scale"],
                }
            )
            parity_rows.append(
                parity_vs_python_brain(rec["equity"], hard_stop=bool(rec["hard_stop"]))
            )
        if day >= feed.cfg.max_days:
            break

    if not all(r["ok"] for r in parity_rows):
        bad = [r for r in parity_rows if not r["ok"]]
        raise RuntimeError(f"parity failed: {bad[:3]}")

    return {
        "kind": "braintick_b2_mqh_mirror",
        "status": "BRAINTICK_B2_MQH_MIRROR_OK",
        "ENABLE": False,
        "AllowSend": False,
        "order_send": False,
        "fake_24_cell": False,
        "connect_real_account": False,
        "mqh_files": files,
        "mqh_paths": {
            "tick": MQH_TICK_PATH,
            "wire": MQH_WIRE_PATH,
            "b2": MQH_B2_PATH,
        },
        "feed": {
            "seed_usd": feed.cfg.seed_usd,
            "daily_rate_pct": round(feed.daily_rate * 100.0, 4),
            "ers_profile": feed.profile.name,
            "max_days": feed.cfg.max_days,
        },
        "n_events": len(events),
        "events_head": events[:2],
        "events_tail": events[-2:],
        "parity_ok": True,
        "parity_n": len(parity_rows),
        "claimable_ptisrc_pct_day": round(PTISRC_CLAIMABLE_DAILY_RATE * 100.0, 4),
        "product_w33_sealed": A6_BRAIN_W33_SEALED_DAILY_RATE,
        "note": "Python MQH twin emits EVENTS lines; EA includes BrainTickB2MqhMirror.mqh",
    }


def build_b2_mqh_mirror_pack() -> Dict[str, Any]:
    primary = bind_paper_equity_feed_to_mqh_mirror(max_days=63, sample_every=21)
    # Static snapshot smoke at S0 / S4 boundary
    static_ticks = [
        mqh_build_tick(1_000.0).to_dict(),
        mqh_build_tick(10_000.0).to_dict(),
        mqh_build_tick(S4_STABLE_500_EQUITY).to_dict(),
    ]
    return {
        "kind": "braintick_b2_mqh_mirror_pack",
        "status": "BRAINTICK_B2_MQH_MIRROR_COMPLETE",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "connect_real_account": False,
        "gate_relaxed": False,
        "success_claim": False,
        "expectation_not_guarantee": True,
        "paper_feed_bind": primary,
        "static_ticks": static_ticks,
        "docs": [
            "docs/braintick-b2-mqh-mirror-2026-12-11.md",
            "docs/paper-equity-feed-b1-2026-12-11.md",
            "docs/braintick-b1b5-dryrun-wire-2026-12-11.md",
        ],
    }


def assert_b2_mqh_mirror_contract() -> None:
    assert_mqh_constants_aligned()
    assert_mqh_files_present()
    assert_mqh_source_red_lines()
    for eq in (1_000.0, 10_000.0, 50_000.0, 350_000.0, 591_017.0):
        row = parity_vs_python_brain(eq)
        if not row["ok"]:
            raise RuntimeError(f"parity {eq}: {row}")
    # hard stop → neither
    t = mqh_build_tick(591_017.0, hard_stop=True)
    if t.serving != "neither" or t.sentence2_ready:
        raise RuntimeError("hard_stop serving")
    pack = build_b2_mqh_mirror_pack()
    if pack["status"] != "BRAINTICK_B2_MQH_MIRROR_COMPLETE":
        raise RuntimeError("pack status")
    if pack["ENABLE"] or pack["fake_24_cell"]:
        raise RuntimeError("red line")
    if not pack["paper_feed_bind"]["parity_ok"]:
        raise RuntimeError("feed parity")


__all__ = [
    "A6_BRAIN_VERSION",
    "MqhBrainTick",
    "assert_b2_mqh_mirror_contract",
    "bind_paper_equity_feed_to_mqh_mirror",
    "build_b2_mqh_mirror_pack",
    "mqh_build_tick",
    "parity_vs_python_brain",
]
