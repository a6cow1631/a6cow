"""MER sealed-trades replay bound to BrainTick (accuracy-first).

Walks committed PTISRC trade JSON (no bars), emits a DecisionRecord per day,
binds each decision hash to that day's sealed R, and stamps BrainTick with the
MER overlay. Product W33 / claimable PTISRC day-rates stay untouched.

ENABLE=false. No fake leverage. Diagnostic path rate ≠ claimable mint.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.braintick_b4_orthogonal_hooks import (
    SurvivabilityProfile,
    assert_no_day_rate_mutation,
    mdd_from_equity,
    survivability_scale,
)
from a6port.braintick_b5_enable_latch import apply_b5_latch
from a6port.braintick_paper_loop import enrich_tick_dual_kpi
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
    W33_SEALED_DAILY_RATE,
)
from a6port.market_edge_regulator import (
    MerPolicy,
    MerSignals,
    assert_mer_redlines,
    regulate,
    replay_decision_record,
    recompute_decision_id,
)
from a6port.mer_sealed_contrast_v1 import (
    CLAIMABLE,
    ContrastConfig,
    evaluate_policy,
    load_claimable_sleeve_dailies,
    run_arm,
    _regime_for_index,
    _session_for_index,
    _signals_for_regime,
)
from a6port.survivability_trades_replay import default_ptisrc_trades_paths
from a6port.trading_brain import build_brain_tick

FAMILY = "market-edge-regulator-sealed-trades-replay-htf"
CODE = "MERSTR"
TARGET = TARGET_DAILY_100X
LOCKED_POLICY_ID = "mer_cal_min0.55_rec0.4_fl0.55"
# Sealed MER v2 contrast (2026-12-12) — replay must not drift these.
SEALED_V2_EQUITY_RATIO = 1.164466
SEALED_V2_DELTA_MAX_MDD = -0.13683
SEALED_V2_FALSE_SHRINK = 0.054054
SEALED_V2_FALSE_WIDEN = 0.0
# v2 published decision_ids_head hashed absolute trade paths, so they are
# machine-local. Replay locks OPTIMIZE metrics; decision_id uses repo-relative
# sleeve source so the same sealed trades hash the same on any checkout.


def locked_mer_policy() -> MerPolicy:
    return MerPolicy(
        policy_id=LOCKED_POLICY_ID,
        min_budget_mult=0.55,
        recover_step=0.4,
        hl_suppress_score_floor=0.55,
        hl_suppress_days=42.0,
        hl_warn_days=21.0,
    )


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_hash(payload: Dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def verify_sealed_trade_files(repo_root: Path) -> List[Dict[str, Any]]:
    """Fail closed unless committed PTISRC trade JSON matches its sha256 sidecar."""
    paths = default_ptisrc_trades_paths(repo_root)
    if len(paths) < 2:
        raise FileNotFoundError("sealed PTISRC trade JSON missing (need Fade+Both)")
    rows: List[Dict[str, Any]] = []
    for path in paths:
        sidecar = Path(str(path) + ".sha256")
        if not sidecar.is_file():
            raise FileNotFoundError(f"missing sha256 sidecar: {sidecar}")
        expected = sidecar.read_text(encoding="utf-8").strip().split()[0]
        actual = _sha256_bytes(path.read_bytes())
        if actual != expected:
            raise AssertionError(f"sealed trade hash mismatch: {path.name}")
        rows.append(
            {
                "path": str(path.relative_to(repo_root)),
                "sha256": actual,
                "bytes": path.stat().st_size,
            }
        )
    return rows


def bind_replay_id(
    *,
    day: str,
    decision_id: str,
    trade_sha256s: Sequence[str],
    sleeve_r: Dict[str, float],
    applied_r: float,
    edge_budget_mult: float,
    fair_weights: Dict[str, float],
) -> str:
    """Hash that ties a MER decision to that day's sealed trade R."""
    return _canonical_hash(
        {
            "day": day,
            "decision_id": decision_id,
            "trade_sha256s": list(trade_sha256s),
            "sleeve_r": {k: round(float(v), 10) for k, v in sorted(sleeve_r.items())},
            "applied_r": round(float(applied_r), 10),
            "edge_budget_mult": round(float(edge_budget_mult), 10),
            "fair_weights": {
                k: round(float(v), 10) for k, v in sorted(fair_weights.items())
            },
        }
    )


def attach_mer_replay_to_brain_tick(
    tick_dict: Dict[str, Any],
    *,
    decision_id: str,
    replay_id: str,
    day: str,
    edge_budget_mult: float,
    weights: Dict[str, float],
    switches: Dict[str, bool],
    applied_r: float,
) -> Dict[str, Any]:
    """Stamp BrainTick with MER replay evidence. Never rewrite sealed day-rates."""
    if float(edge_budget_mult) > 1.0 + 1e-12:
        raise AssertionError("MER BrainTick overlay budget mult must stay ≤1.0")
    out = deepcopy(tick_dict)
    kpi_before = dict(out.get("kpi") or {})
    out = enrich_tick_dual_kpi(
        out,
        float(out.get("equity") or 0.0),
        seed_path=str(kpi_before.get("seed_path") or "w33_10k"),
        compound_track="w33",
    )
    kpi = dict(out.get("kpi") or {})
    # Overlay is annotation only — product / claimable needles stay put.
    kpi["mer_decision_id"] = decision_id
    kpi["mer_replay_id"] = replay_id
    kpi["mer_edge_budget_mult"] = round(float(edge_budget_mult), 6)
    kpi["mer_day_rate_touched"] = False
    kpi["claimable_upgraded"] = False
    kpi["day_rate_minted"] = False
    out["kpi"] = kpi
    out["mer"] = {
        "day": day,
        "decision_id": decision_id,
        "replay_id": replay_id,
        "edge_budget_mult": round(float(edge_budget_mult), 6),
        "weights": {k: round(float(v), 6) for k, v in weights.items()},
        "switches": dict(switches),
        "applied_r_diagnostic": round(float(applied_r), 6),
        "claimable_holds_ptisrc": CLAIMABLE,
        "claimable_upgraded": False,
        "day_rate_minted": False,
        "fake_leverage": False,
        "ENABLE": False,
        "AllowSend": False,
    }
    latched = apply_b5_latch(out)
    tick = latched.tick
    kpi_after = dict(tick.get("kpi") or {})
    assert_no_day_rate_mutation(kpi_before, kpi_after)
    sealed = float(kpi_after.get("sealed_daily_rate") or 0.0)
    product = float(kpi_after.get("product_sealed_daily_rate") or sealed)
    if abs(sealed - W33_SEALED_DAILY_RATE) > 1e-12:
        raise AssertionError("MER overlay mutated product W33 sealed rate")
    if abs(product - W33_SEALED_DAILY_RATE) > 1e-12:
        raise AssertionError("MER overlay mutated product_sealed_daily_rate")
    claimable = float(kpi_after.get("claimable_ptisrc_daily_rate") or CLAIMABLE)
    if abs(claimable - PTISRC_CLAIMABLE_DAILY_RATE) > 1e-15:
        raise AssertionError("MER overlay mutated claimable PTISRC needle")
    if tick.get("ENABLE") or tick.get("AllowSend"):
        raise AssertionError("BrainTick ENABLE/AllowSend must stay false")
    exec_block = tick.get("exec") or {}
    if exec_block.get("order_send") or exec_block.get("allow_send"):
        raise AssertionError("BrainTick must not OrderSend")
    return tick


def _fair_portfolio_r(
    raw_parts: Dict[str, float],
    weights: Dict[str, float],
    switches: Dict[str, bool],
) -> Tuple[float, Dict[str, float]]:
    on_sids = [sid for sid in raw_parts.keys() if switches.get(sid, True)]
    w_on = {sid: float(weights.get(sid, 0.0)) for sid in on_sids}
    w_sum = sum(w_on.values())
    if not on_sids or w_sum <= 1e-18:
        return 0.0, {sid: 0.0 for sid in raw_parts}
    fair = {sid: (w_on[sid] / w_sum) for sid in on_sids}
    port_r = sum(float(raw_parts[sid]) * fair[sid] for sid in on_sids)
    return port_r, fair


@dataclass(frozen=True)
class ReplayConfig:
    contrast: ContrastConfig = ContrastConfig()
    enable: bool = False
    allow_send: bool = False

    def __post_init__(self) -> None:
        if self.enable or self.allow_send:
            raise ValueError("MER sealed replay refuses enable/allow_send")


def walk_sealed_mer_replay(
    repo_root: Path,
    *,
    policy: Optional[MerPolicy] = None,
    cfg: Optional[ReplayConfig] = None,
) -> Dict[str, Any]:
    """Day-walk sealed trades → DecisionRecord + replay bind + BrainTick overlay."""
    cfg = cfg or ReplayConfig()
    policy = policy or locked_mer_policy()
    trade_files = verify_sealed_trade_files(repo_root)
    trade_sha256s = [row["sha256"] for row in trade_files]
    book, sleeve_days, days = load_claimable_sleeve_dailies(repo_root)
    if len(days) < 30:
        raise RuntimeError(f"too few sealed trade days: {len(days)}")

    contrast_cfg = cfg.contrast
    equity = float(contrast_cfg.seed_equity)
    peak = equity
    mult = 1.0
    surv_prof = SurvivabilityProfile()
    recent_window: List[float] = []
    ledger: List[Dict[str, Any]] = []
    n = len(days)

    for i, day in enumerate(days):
        regime = _regime_for_index(i, n, contrast_cfg)
        session = _session_for_index(i)
        raw_parts: Dict[str, float] = {}
        for sid, dmap in sleeve_days.items():
            raw_parts[sid] = float(dmap.get(day, 0.0))
        if regime == "STALE_SHRINK":
            adj: Dict[str, float] = {}
            for k, v in raw_parts.items():
                if v >= 0:
                    adj[k] = v * float(contrast_cfg.stale_edge_fade)
                else:
                    adj[k] = v * float(contrast_cfg.stale_loss_amplify)
            raw_parts = adj
        raw_sum = sum(raw_parts.values())
        recent_window.append(raw_sum)
        if len(recent_window) > 8:
            recent_window = recent_window[-8:]
        recent_r = sum(recent_window) / max(len(recent_window), 1)

        mdd = mdd_from_equity(equity, peak)
        surv_scale, surv_event, _block = survivability_scale(mdd, surv_prof)
        sig = _signals_for_regime(regime, recent_r, session)
        if surv_event == "SURV_HARD_STOP":
            sig = MerSignals(
                half_life_days=sig.half_life_days,
                edsg_action=sig.edsg_action,
                surv_event="SURV_HARD_STOP",
                surv_scale=0.0,
                edge_proxy_recent=sig.edge_proxy_recent,
                session=session,
                regime_hint=regime,
            )
        elif surv_event == "SURV_SCALE_DOWN":
            sig = MerSignals(
                half_life_days=sig.half_life_days,
                edsg_action=sig.edsg_action,
                surv_event="SURV_SCALE_DOWN",
                surv_scale=min(sig.surv_scale, surv_scale),
                edge_proxy_recent=sig.edge_proxy_recent,
                session=session,
                regime_hint=regime,
            )
        step = regulate(book, sig, prior_mult=mult, policy=policy, step_index=i)
        assert_mer_redlines(step)
        decision = step["decision"]
        decision_id = str(step["decision_id"])
        if recompute_decision_id(decision) != decision_id:
            raise AssertionError("DecisionRecord hash mismatch on emit")
        mult = float(step["edge_budget_mult"])
        weights = dict(step["weights"] or {})
        switches = {s["sleeve_id"]: bool(s["on"]) for s in step["switches"]}
        port_r, fair = _fair_portfolio_r(raw_parts, weights, switches)
        applied = port_r * mult
        if surv_event == "SURV_HARD_STOP":
            applied = 0.0
        # Bind from the same rounded ledger fields independent replay will hash.
        sleeve_r_pub = {k: round(float(v), 10) for k, v in raw_parts.items()}
        fair_pub = {k: round(float(v), 10) for k, v in fair.items()}
        applied_pub = round(float(applied), 6)
        mult_pub = round(float(mult), 6)
        replay_id = bind_replay_id(
            day=day,
            decision_id=decision_id,
            trade_sha256s=trade_sha256s,
            sleeve_r=sleeve_r_pub,
            applied_r=applied_pub,
            edge_budget_mult=mult_pub,
            fair_weights=fair_pub,
        )
        equity = max(1e-9, equity * (1.0 + contrast_cfg.risk_frac * applied))
        peak = max(peak, equity)
        tick = build_brain_tick(equity, peak_equity=peak).to_dict()
        tick = attach_mer_replay_to_brain_tick(
            tick,
            decision_id=decision_id,
            replay_id=replay_id,
            day=day,
            edge_budget_mult=mult,
            weights=weights,
            switches=switches,
            applied_r=applied,
        )
        ledger.append(
            {
                "step_index": i,
                "day": day,
                "regime": regime,
                "session": session,
                "raw_r": round(raw_sum, 6),
                "sleeve_r": sleeve_r_pub,
                "applied_r": applied_pub,
                "equity": round(equity, 4),
                "peak": round(peak, 4),
                "mdd": round(mdd_from_equity(equity, peak), 6),
                "edge_budget_mult": mult_pub,
                "surv_event": surv_event,
                "weights": {k: round(float(v), 6) for k, v in weights.items()},
                "fair_weights": fair_pub,
                "switches": switches,
                "decision_id": decision_id,
                "replay_id": replay_id,
                "decision": decision,
                "brain_tick_mer": tick.get("mer"),
                "brain_sealed_daily_rate": (tick.get("kpi") or {}).get(
                    "sealed_daily_rate"
                ),
                "brain_claimable_ptisrc": (tick.get("kpi") or {}).get(
                    "claimable_ptisrc_daily_rate"
                ),
                "ENABLE": False,
                "AllowSend": False,
            }
        )

    return {
        "book": book,
        "days": days,
        "trade_files": trade_files,
        "policy": policy,
        "ledger": ledger,
        "final_equity": round(equity, 4),
        "max_mdd": round(max(float(r["mdd"]) for r in ledger), 6) if ledger else 0.0,
        "n_days": len(ledger),
        "decision_ids": [r["decision_id"] for r in ledger],
        "replay_ids": [r["replay_id"] for r in ledger],
    }


def independent_replay_ledger(
    walk: Dict[str, Any],
    *,
    policy: Optional[MerPolicy] = None,
) -> Dict[str, Any]:
    """Re-hash stored records and re-run regulate(); require identical ids."""
    policy = policy or walk["policy"]
    trade_sha256s = [row["sha256"] for row in walk["trade_files"]]
    mismatches: List[str] = []
    replayed_ids: List[str] = []
    for row in walk["ledger"]:
        decision = row["decision"]
        stored = str(row["decision_id"])
        if recompute_decision_id(decision) != stored:
            mismatches.append(f"hash:{row['day']}")
            continue
        step = replay_decision_record(decision, policy=policy)
        if step["decision_id"] != stored:
            mismatches.append(f"rerun:{row['day']}")
            continue
        fair = {k: float(v) for k, v in (row.get("fair_weights") or {}).items()}
        rebound = bind_replay_id(
            day=str(row["day"]),
            decision_id=stored,
            trade_sha256s=trade_sha256s,
            sleeve_r={k: float(v) for k, v in row["sleeve_r"].items()},
            applied_r=float(row["applied_r"]),
            edge_budget_mult=float(row["edge_budget_mult"]),
            fair_weights=fair,
        )
        if rebound != row["replay_id"]:
            mismatches.append(f"bind:{row['day']}")
            continue
        replayed_ids.append(stored)
    ok = not mismatches and len(replayed_ids) == len(walk["ledger"])
    return {
        "ok": ok,
        "n_replayed": len(replayed_ids),
        "n_ledger": len(walk["ledger"]),
        "mismatches": mismatches,
        "decision_ids_head": replayed_ids[:8],
    }


def assert_tamper_detected(walk: Dict[str, Any]) -> None:
    """A one-field DecisionRecord edit must break the hash."""
    row = walk["ledger"][0]
    tampered = json.loads(json.dumps(row["decision"]))
    tampered["outputs"]["edge_budget_mult"] = float(
        tampered["outputs"]["edge_budget_mult"]
    ) * 0.5
    if recompute_decision_id(tampered) == row["decision_id"]:
        raise AssertionError("tampered DecisionRecord hash must change")
    bind_tampered = bind_replay_id(
        day=str(row["day"]),
        decision_id=str(row["decision_id"]),
        trade_sha256s=[r["sha256"] for r in walk["trade_files"]],
        sleeve_r={k: float(v) + 0.01 for k, v in row["sleeve_r"].items()},
        applied_r=float(row["applied_r"]),
        edge_budget_mult=float(row["edge_budget_mult"]),
        fair_weights={k: float(v) for k, v in row["fair_weights"].items()},
    )
    if bind_tampered == row["replay_id"]:
        raise AssertionError("tampered sealed R must change replay_id")


def _close(a: float, b: float, tol: float = 1e-6) -> bool:
    return abs(float(a) - float(b)) <= tol


def build_mer_sealed_trades_replay_pack(
    repo_root: Optional[Path] = None,
    *,
    policy: Optional[MerPolicy] = None,
    cfg: Optional[ReplayConfig] = None,
) -> Dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[2]
    policy = policy or locked_mer_policy()
    cfg = cfg or ReplayConfig()
    walk = walk_sealed_mer_replay(root, policy=policy, cfg=cfg)
    replay = independent_replay_ledger(walk, policy=policy)
    if not replay["ok"]:
        raise AssertionError(f"independent replay failed: {replay['mismatches'][:8]}")
    assert_tamper_detected(walk)

    book, sleeve_days, days = load_claimable_sleeve_dailies(root)
    ref = run_arm(
        mer_on=True,
        book=book,
        sleeve_days=sleeve_days,
        days=days,
        cfg=cfg.contrast,
        policy=policy,
    )
    if ref["decision_ids_head"] != walk["decision_ids"][:8]:
        raise AssertionError("replay decision_ids drifted from sealed contrast arm")
    if not _close(ref["final_equity"], walk["final_equity"], 1e-3):
        raise AssertionError("replay equity drifted from sealed contrast arm")
    if not _close(ref["max_mdd"], walk["max_mdd"], 1e-5):
        raise AssertionError("replay max MDD drifted from sealed contrast arm")

    ev = evaluate_policy(
        book=book,
        sleeve_days=sleeve_days,
        days=days,
        cfg=cfg.contrast,
        policy=policy,
    )
    verd = ev["verdict"]
    contrast_unchanged = (
        verd["label"] == "OPTIMIZE_EDGE"
        and _close(verd["equity_ratio"], SEALED_V2_EQUITY_RATIO, 5e-6)
        and _close(verd["delta_max_mdd"], SEALED_V2_DELTA_MAX_MDD, 5e-6)
        and _close(verd["false_shrink_rate"], SEALED_V2_FALSE_SHRINK, 5e-6)
        and _close(verd["false_widen_rate"], SEALED_V2_FALSE_WIDEN, 5e-6)
        and list(ev["on"]["decision_ids_head"]) == list(walk["decision_ids"][:8])
    )
    if not contrast_unchanged:
        raise AssertionError(
            "OPTIMIZE/PRESERVE contrast drifted from sealed MER v2 evidence: "
            f"{verd}"
        )

    ledger_pub = []
    for row in walk["ledger"]:
        ledger_pub.append({k: v for k, v in row.items() if k != "decision"})
    pack = {
        "kind": "mer_sealed_trades_replay",
        "family": FAMILY,
        "code": CODE,
        "status": "MERSTR_REPLAY_PASS",
        "pass": True,
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": False,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "fake_leverage": False,
        "bars_required": False,
        "blocked_self_hosted_bars": True,
        "policy_id": policy.policy_id,
        "policy": asdict(policy),
        "trade_files": walk["trade_files"],
        "n_days": walk["n_days"],
        "n_decisions": len(walk["decision_ids"]),
        "n_replay_ids": len(walk["replay_ids"]),
        "decision_ids_head": walk["decision_ids"][:8],
        "replay_ids_head": walk["replay_ids"][:8],
        "independent_replay": replay,
        "final_equity": walk["final_equity"],
        "max_mdd": walk["max_mdd"],
        "contrast": {
            "label": verd["label"],
            "optimize": verd["optimize"],
            "preserve": verd["preserve"],
            "equity_ratio": verd["equity_ratio"],
            "delta_max_mdd": verd["delta_max_mdd"],
            "false_shrink_rate": verd["false_shrink_rate"],
            "false_widen_rate": verd["false_widen_rate"],
            "unchanged_vs_mer_v2": True,
        },
        "brain_tick": {
            "wired": True,
            "product_sealed_daily_rate": W33_SEALED_DAILY_RATE,
            "claimable_ptisrc_daily_rate": CLAIMABLE,
            "day_rate_touched": False,
            "sample_head": walk["ledger"][0]["brain_tick_mer"],
            "sample_tail": walk["ledger"][-1]["brain_tick_mer"],
        },
        "ledger_head": ledger_pub[:3],
        "ledger_tail": ledger_pub[-3:],
        "note": (
            "MER decisions replayed against sealed PTISRC trades; each step bound "
            "by decision_id + replay_id; BrainTick overlay does not mint day-rate. "
            "OPTIMIZE_EDGE contrast unchanged vs MER v2. Claimable holds ≈0.2782%/day."
        ),
    }
    assert_mer_redlines(pack)
    if pack["claimable_upgraded"] or pack["lift"]:
        raise AssertionError("replay must not lift claimable")
    return pack
