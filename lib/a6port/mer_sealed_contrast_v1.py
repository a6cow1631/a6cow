"""MER sealed A/B contrast + calibration (accuracy-first).

Arms: no-MER vs MER on sealed PTISRC claimable trades under exogenous
fresh→aging→stale→recovery schedule.

Measures:
  - diagnostic path day-rate / max MDD / final equity / alive
  - false_shrink_rate: MER cut participation on FRESH days with positive R
  - false_widen_rate: MER stayed wide on STALE days with negative R

Calibration: grid MerPolicy knobs; pick max score under redlines.
ENABLE=false; no fake leverage; diagnostic path rate ≠ claimable.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from a6port.braintick_b4_orthogonal_hooks import (
    SurvivabilityProfile,
    mdd_from_equity,
    survivability_scale,
)
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X,
)
from a6port.market_edge_regulator import (
    MerPolicy,
    MerSignals,
    SealedSleeve,
    assert_mer_redlines,
    regulate,
)
from a6port.survivability_trades_replay import (
    daily_net_r,
    default_ptisrc_trades_paths,
    load_trades_json,
)

CLAIMABLE = PTISRC_CLAIMABLE_DAILY_RATE
TARGET = TARGET_DAILY_100X
FAMILY = "market-edge-regulator-sealed-contrast-htf"
CODE = "MERABX"
SEED = 10_000.0
RISK_FRAC = 0.01

# Pass bar (accuracy-first)
MAX_FALSE_SHRINK = 0.25
MAX_FALSE_WIDEN = 0.15
MIN_EQUITY_RATIO = 0.90  # MER final / no-MER final
REQUIRE_MDD_STRICT = True


@dataclass(frozen=True)
class ContrastConfig:
    seed_equity: float = SEED
    risk_frac: float = RISK_FRAC
    frac_fresh: float = 0.35
    frac_aging: float = 0.20
    frac_stale: float = 0.30
    frac_recovery: float = 0.15
    stale_edge_fade: float = 0.55  # shrink positive R in stale (≤1)
    stale_loss_amplify: float = 1.75  # amplify negative R in stale (stress)
    wide_mult_threshold: float = 0.85
    shrink_mult_threshold: float = 0.85
    enable: bool = False
    allow_send: bool = False

    def __post_init__(self) -> None:
        if self.enable or self.allow_send:
            raise ValueError("MER contrast refuses enable/allow_send")
        if self.stale_edge_fade > 1.0 + 1e-12:
            raise ValueError("stale_edge_fade must be ≤1")
        if self.stale_loss_amplify < 1.0 - 1e-12:
            raise ValueError("stale_loss_amplify must be ≥1")


def _regime_for_index(i: int, n: int, cfg: ContrastConfig) -> str:
    if n <= 0:
        return "NEUTRAL_HOLD"
    x = i / max(n, 1)
    a = cfg.frac_fresh
    b = a + cfg.frac_aging
    c = b + cfg.frac_stale
    if x < a:
        return "FRESH_ALLOW"
    if x < b:
        return "AGING_CAUTION"
    if x < c:
        return "STALE_SHRINK"
    return "FRESH_ALLOW"


def _signals_for_regime(regime: str, recent_r: float, session: str) -> MerSignals:
    if regime == "STALE_SHRINK":
        return MerSignals(
            half_life_days=50.0,
            edsg_action="SUPPRESS_EMIT",
            surv_event="SURV_SCALE_DOWN",
            surv_scale=0.60,
            edge_proxy_recent=min(0.0, recent_r),
            session=session,
            regime_hint=regime,
        )
    if regime == "AGING_CAUTION":
        return MerSignals(
            half_life_days=25.0,
            edsg_action="WARN",
            surv_event="SURV_NOMINAL",
            surv_scale=1.0,
            edge_proxy_recent=recent_r,
            session=session,
            regime_hint=regime,
        )
    return MerSignals(
        half_life_days=8.0,
        edsg_action="PASS_THROUGH",
        surv_event="SURV_RECOVERY" if recent_r > 0 else "SURV_NOMINAL",
        surv_scale=0.95 if recent_r > 0 else 1.0,
        edge_proxy_recent=max(0.0, recent_r),
        session=session,
        regime_hint=regime,
    )


def _session_for_index(i: int) -> str:
    return ("asia", "london", "ny")[i % 3]


def load_claimable_sleeve_dailies(
    repo_root: Path,
) -> Tuple[List[SealedSleeve], Dict[str, Dict[str, float]], List[str]]:
    paths = default_ptisrc_trades_paths(repo_root)
    if not paths:
        raise FileNotFoundError("no sealed PTISRC trades JSON found")
    book: List[SealedSleeve] = []
    sleeve_days: Dict[str, Dict[str, float]] = {}
    all_days: set = set()
    n = len(paths)
    share = CLAIMABLE / max(n, 1)
    for p in paths:
        trades = load_trades_json(p)
        daily = dict(daily_net_r(trades))
        if "PtisrcBoth" in p.name:
            sid = "ptisrc_both"
        elif "PtisrcFade" in p.name:
            sid = "ptisrc_fade"
        else:
            sid = p.stem.replace("cand_", "")[:40]
        book.append(
            SealedSleeve(
                sleeve_id=sid,
                kind="claimable",
                sealed_day_rate=share,
                gated=True,
                nominal_weight=1.0 / n,
                source=str(p.relative_to(repo_root).as_posix()),
                sessions=("asia", "london", "ny"),
            )
        )
        sleeve_days[sid] = daily
        all_days.update(daily.keys())
    return book, sleeve_days, sorted(all_days)


def _path_day_rate(seed: float, final: float, n_days: int) -> Optional[float]:
    if n_days <= 0 or seed <= 0 or final <= 0:
        return None
    return float(final / seed) ** (1.0 / n_days) - 1.0


def _max_mdd(path: Sequence[Dict[str, Any]]) -> float:
    if not path:
        return 0.0
    return max(float(r.get("mdd") or 0.0) for r in path)


def run_arm(
    *,
    mer_on: bool,
    book: Sequence[SealedSleeve],
    sleeve_days: Dict[str, Dict[str, float]],
    days: Sequence[str],
    cfg: ContrastConfig,
    policy: MerPolicy,
) -> Dict[str, Any]:
    equity = float(cfg.seed_equity)
    peak = equity
    path: List[Dict[str, Any]] = []
    mult = 1.0
    surv_prof = SurvivabilityProfile()
    recent_window: List[float] = []
    hard_blocks = 0
    false_shrink_n = 0
    false_widen_n = 0
    fresh_pos_n = 0
    stale_neg_n = 0
    decision_ids: List[str] = []
    n = len(days)

    for i, day in enumerate(days):
        regime = _regime_for_index(i, n, cfg)
        session = _session_for_index(i)
        raw_parts: Dict[str, float] = {}
        raw_sum = 0.0
        for sid, dmap in sleeve_days.items():
            r = float(dmap.get(day, 0.0))
            raw_parts[sid] = r
            raw_sum += r
        if regime == "STALE_SHRINK":
            # Exogenous stale stress on BOTH arms: fade wins, amplify losses.
            adj_parts: Dict[str, float] = {}
            for k, v in raw_parts.items():
                if v >= 0:
                    adj_parts[k] = v * float(cfg.stale_edge_fade)
                else:
                    adj_parts[k] = v * float(cfg.stale_loss_amplify)
            raw_parts = adj_parts
            raw_sum = sum(raw_parts.values())

        recent_window.append(raw_sum)
        if len(recent_window) > 8:
            recent_window = recent_window[-8:]
        recent_r = sum(recent_window) / max(len(recent_window), 1)

        mdd = mdd_from_equity(equity, peak)
        surv_scale, surv_event, block = survivability_scale(mdd, surv_prof)

        decision_id = None
        features = None
        formula_terms = None
        if mer_on:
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
            step = regulate(
                book, sig, prior_mult=mult, policy=policy, step_index=i
            )
            mult = float(step["edge_budget_mult"])
            weights = dict(step["weights"] or {})
            switches = {s["sleeve_id"]: bool(s["on"]) for s in step["switches"]}
            decision_id = step["decision_id"]
            decision_ids.append(decision_id)
            features = step["features"]
            formula_terms = step["formula_terms"]
            # Portfolio PnL: sum(w_i * r_i) * mult with renorm over ON sleeves.
            # Same construction as no-MER (equal w) — never sum raw sleeve R
            # as if each sleeve ran at full size (that would fake leverage).
            on_sids = [
                sid for sid in raw_parts.keys() if switches.get(sid, True)
            ]
            w_on = {sid: float(weights.get(sid, 0.0)) for sid in on_sids}
            w_sum = sum(w_on.values())
            if not on_sids or w_sum <= 1e-18:
                port_r = 0.0
            else:
                port_r = sum(
                    float(raw_parts[sid]) * (w_on[sid] / w_sum) for sid in on_sids
                )
            applied = port_r * mult
            if surv_event == "SURV_HARD_STOP":
                applied = 0.0
                hard_blocks += 1
        else:
            mult = 1.0
            weights = {s.sleeve_id: 1.0 / max(len(book), 1) for s in book}
            switches = {s.sleeve_id: True for s in book}
            if block or surv_event == "SURV_HARD_STOP":
                applied = 0.0
                hard_blocks += 1
            else:
                # Equal-weight portfolio of sealed sleeves (≠ sum-of-full-sleeves).
                port_r = sum(
                    float(raw_parts[sid]) * float(weights[sid]) for sid in raw_parts
                )
                applied = port_r * float(surv_scale)

        # Error accounting (MER arm only; still record denominators both arms)
        if regime == "FRESH_ALLOW" and raw_sum > 0:
            fresh_pos_n += 1
            if mer_on and mult < cfg.shrink_mult_threshold:
                false_shrink_n += 1
        if regime == "STALE_SHRINK" and raw_sum < 0:
            stale_neg_n += 1
            if mer_on and mult > cfg.wide_mult_threshold:
                false_widen_n += 1

        equity = max(1e-9, equity * (1.0 + cfg.risk_frac * applied))
        peak = max(peak, equity)
        path.append(
            {
                "day": day,
                "regime": regime,
                "session": session,
                "raw_r": round(raw_sum, 6),
                "applied_r": round(applied, 6),
                "equity": round(equity, 4),
                "peak": round(peak, 4),
                "mdd": round(mdd_from_equity(equity, peak), 6),
                "edge_budget_mult": round(mult, 6),
                "surv_event": surv_event,
                "surv_scale": round(float(surv_scale), 6),
                "weights": {k: round(float(v), 6) for k, v in weights.items()},
                "switches": switches,
                "decision_id": decision_id,
                "features": features,
                "formula_terms": formula_terms,
            }
        )

    final_mdd = mdd_from_equity(equity, peak)
    n_days = len(path)
    pdr = _path_day_rate(cfg.seed_equity, equity, n_days)
    fs_rate = (false_shrink_n / fresh_pos_n) if fresh_pos_n else 0.0
    fw_rate = (false_widen_n / stale_neg_n) if stale_neg_n else 0.0
    return {
        "mer_on": mer_on,
        "policy_id": policy.policy_id,
        "n_days": n_days,
        "final_equity": round(equity, 4),
        "peak_equity": round(peak, 4),
        "final_mdd": round(final_mdd, 6),
        "max_mdd": round(_max_mdd(path), 6),
        "alive": equity > cfg.seed_equity * 0.01,
        "hard_block_days": hard_blocks,
        "diagnostic_path_day_rate": None if pdr is None else round(pdr, 10),
        "edge_budget_mult_final": round(mult, 6),
        "false_shrink_n": false_shrink_n,
        "false_shrink_denom_fresh_pos": fresh_pos_n,
        "false_shrink_rate": round(fs_rate, 6),
        "false_widen_n": false_widen_n,
        "false_widen_denom_stale_neg": stale_neg_n,
        "false_widen_rate": round(fw_rate, 6),
        "decision_ids_head": decision_ids[:8],
        "n_decisions": len(decision_ids),
        "path_tail": path[-5:],
        "path_full": path,
        "day_rate_minted": False,
        "fake_leverage": False,
        "claimable_upgraded": False,
        "ENABLE": False,
        "AllowSend": False,
    }


def _score(off: Dict[str, Any], on: Dict[str, Any]) -> float:
    """Higher better. Penalize false shrink/widen and equity shortfall."""
    d_mdd = float(off["max_mdd"]) - float(on["max_mdd"])  # positive = MER better
    eq_ratio = float(on["final_equity"]) / max(float(off["final_equity"]), 1e-9)
    fs = float(on["false_shrink_rate"])
    fw = float(on["false_widen_rate"])
    return 3.0 * d_mdd + 1.5 * (eq_ratio - 1.0) - 2.0 * fs - 2.5 * fw


def _verdict(off: Dict[str, Any], on: Dict[str, Any]) -> Dict[str, Any]:
    mdd_strict = float(on["max_mdd"]) < float(off["max_mdd"]) - 1e-9
    mdd_better = float(on["max_mdd"]) <= float(off["max_mdd"]) + 1e-12
    eq_on = float(on["final_equity"])
    eq_off = float(off["final_equity"])
    eq_ratio = eq_on / max(eq_off, 1e-9)
    equity_ok = eq_ratio + 1e-12 >= MIN_EQUITY_RATIO
    equity_better = eq_on > eq_off + 1e-6
    fs = float(on["false_shrink_rate"])
    fw = float(on["false_widen_rate"])
    fs_ok = fs <= MAX_FALSE_SHRINK + 1e-12
    fw_ok = fw <= MAX_FALSE_WIDEN + 1e-12
    alive = bool(on["alive"])

    optimize = (
        alive
        and mdd_better
        and equity_better
        and fs_ok
        and fw_ok
    )
    preserve = (
        alive
        and (mdd_strict if REQUIRE_MDD_STRICT else mdd_better)
        and equity_ok
        and fs_ok
        and fw_ok
    )
    if optimize:
        label = "OPTIMIZE_EDGE"
    elif preserve:
        label = "PRESERVE_EDGE"
    else:
        label = "NO_PRESERVE"

    return {
        "label": label,
        "preserve": preserve,
        "optimize": optimize,
        "mdd_strict": mdd_strict,
        "mdd_better": mdd_better,
        "equity_ratio": round(eq_ratio, 6),
        "equity_ok": equity_ok,
        "equity_better": equity_better,
        "false_shrink_rate": fs,
        "false_widen_rate": fw,
        "false_shrink_ok": fs_ok,
        "false_widen_ok": fw_ok,
        "delta_max_mdd": round(float(on["max_mdd"]) - float(off["max_mdd"]), 8),
        "delta_final_equity": round(eq_on - eq_off, 4),
        "delta_path_day_rate": (
            None
            if on["diagnostic_path_day_rate"] is None
            or off["diagnostic_path_day_rate"] is None
            else round(
                float(on["diagnostic_path_day_rate"])
                - float(off["diagnostic_path_day_rate"]),
                10,
            )
        ),
        "score": round(_score(off, on), 6),
        "thresholds": {
            "min_equity_ratio": MIN_EQUITY_RATIO,
            "max_false_shrink": MAX_FALSE_SHRINK,
            "max_false_widen": MAX_FALSE_WIDEN,
            "require_mdd_strict": REQUIRE_MDD_STRICT,
        },
        "claimable_upgraded": False,
        "note": (
            "PRESERVE/OPTIMIZE gated on MDD + equity ratio + false_shrink/widen. "
            "≠ claimable day-rate upgrade."
        ),
    }


def evaluate_policy(
    *,
    book: Sequence[SealedSleeve],
    sleeve_days: Dict[str, Dict[str, float]],
    days: Sequence[str],
    cfg: ContrastConfig,
    policy: MerPolicy,
) -> Dict[str, Any]:
    off = run_arm(
        mer_on=False,
        book=book,
        sleeve_days=sleeve_days,
        days=days,
        cfg=cfg,
        policy=policy,
    )
    on = run_arm(
        mer_on=True,
        book=book,
        sleeve_days=sleeve_days,
        days=days,
        cfg=cfg,
        policy=policy,
    )
    verd = _verdict(off, on)
    return {"off": off, "on": on, "verdict": verd, "policy": asdict(policy)}


def calibrate_mer_policy(
    repo_root: Optional[Path] = None,
    cfg: Optional[ContrastConfig] = None,
) -> Dict[str, Any]:
    """Grid-calibrate MerPolicy on sealed contrast; return best under redlines."""
    root = repo_root or Path(__file__).resolve().parents[2]
    cfg = cfg or ContrastConfig()
    book, sleeve_days, days = load_claimable_sleeve_dailies(root)
    if len(days) < 30:
        raise RuntimeError(f"too few sealed trade days: {len(days)}")

    grid: List[MerPolicy] = []
    for min_m in (0.55, 0.70, 0.85):
        for recover in (0.25, 0.40):
            for floor in (0.55, 0.70, 0.85):
                for surv_blend in (True,):  # placeholder slot kept for schema stability
                    _ = surv_blend
                    grid.append(
                        MerPolicy(
                            policy_id=(
                                f"mer_cal_min{min_m}_rec{recover}_fl{floor}"
                            ),
                            min_budget_mult=min_m,
                            recover_step=recover,
                            hl_suppress_score_floor=floor,
                            hl_suppress_days=42.0,
                            hl_warn_days=21.0,
                        )
                    )

    trials = []
    best = None
    for pol in grid:
        ev = evaluate_policy(
            book=book, sleeve_days=sleeve_days, days=days, cfg=cfg, policy=pol
        )
        row = {
            "policy_id": pol.policy_id,
            "min_budget_mult": pol.min_budget_mult,
            "recover_step": pol.recover_step,
            "hl_suppress_days": pol.hl_suppress_days,
            "label": ev["verdict"]["label"],
            "preserve": ev["verdict"]["preserve"],
            "optimize": ev["verdict"]["optimize"],
            "score": ev["verdict"]["score"],
            "equity_ratio": ev["verdict"]["equity_ratio"],
            "delta_max_mdd": ev["verdict"]["delta_max_mdd"],
            "false_shrink_rate": ev["verdict"]["false_shrink_rate"],
            "false_widen_rate": ev["verdict"]["false_widen_rate"],
        }
        trials.append(row)
        if best is None or row["score"] > best["verdict"]["score"]:
            best = ev

    assert best is not None
    # Prefer best that preserves/optimizes if any
    passing = [t for t in trials if t["preserve"] or t["optimize"]]
    if passing:
        top = max(passing, key=lambda t: t["score"])
        for pol in grid:
            if pol.policy_id == top["policy_id"]:
                best = evaluate_policy(
                    book=book,
                    sleeve_days=sleeve_days,
                    days=days,
                    cfg=cfg,
                    policy=pol,
                )
                break

    return {
        "n_trials": len(trials),
        "trials": sorted(trials, key=lambda t: -t["score"]),
        "best": best,
        "n_days": len(days),
        "book": [asdict(s) for s in book],
        "cfg": asdict(cfg),
    }


def build_mer_sealed_contrast_pack(
    repo_root: Optional[Path] = None,
    cfg: Optional[ContrastConfig] = None,
    policy: Optional[MerPolicy] = None,
    calibrate: bool = True,
) -> Dict[str, Any]:
    root = repo_root or Path(__file__).resolve().parents[2]
    cfg = cfg or ContrastConfig()
    cal = None
    if policy is None and calibrate:
        cal = calibrate_mer_policy(root, cfg)
        policy = MerPolicy(**{
            k: cal["best"]["policy"][k]
            for k in MerPolicy.__dataclass_fields__
        })
        # Ensure policy_id from calibration
        policy = replace(policy, policy_id=cal["best"]["policy"]["policy_id"])
    elif policy is None:
        policy = MerPolicy(policy_id="mer_policy_v2_default")

    book, sleeve_days, days = load_claimable_sleeve_dailies(root)
    ev = evaluate_policy(
        book=book, sleeve_days=sleeve_days, days=days, cfg=cfg, policy=policy
    )
    off, on, verd = ev["off"], ev["on"], ev["verdict"]
    off_pub = {k: v for k, v in off.items() if k != "path_full"}
    on_pub = {k: v for k, v in on.items() if k != "path_full"}

    pack = {
        "kind": "market_edge_regulator_sealed_contrast",
        "family": FAMILY,
        "code": CODE,
        "status": f"MERABX_{verd['label']}",
        "pass": bool(verd["preserve"] or verd["optimize"]),
        "rate": None,
        "lift": False,
        "claimable_upgraded": False,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "preserve_edge": verd["preserve"],
        "optimize_edge": verd["optimize"],
        "verdict": verd,
        "policy": asdict(policy),
        "calibration": (
            {
                "n_trials": cal["n_trials"],
                "best_policy_id": cal["best"]["policy"]["policy_id"],
                "top_trials": cal["trials"][:8],
            }
            if cal
            else None
        ),
        "config": asdict(cfg),
        "book": [asdict(s) for s in book],
        "n_days": len(days),
        "arm_no_mer": off_pub,
        "arm_mer": on_pub,
        "ENABLE": False,
        "AllowSend": False,
        "screen_ran": True,
        "fake_24_cell": False,
        "day_rate_minted": False,
        "day_rates_summed": False,
        "fake_leverage": False,
        "accuracy": {
            "replayable_decisions": on["n_decisions"] == on["n_days"],
            "false_shrink_rate": on["false_shrink_rate"],
            "false_widen_rate": on["false_widen_rate"],
            "decision_ids_head": on["decision_ids_head"],
        },
        "note": (
            "Accuracy-first MERABX: calibrated MerPolicy; DecisionRecord path; "
            f"false_shrink={on['false_shrink_rate']}, false_widen={on['false_widen_rate']}; "
            f"verdict={verd['label']}."
        ),
    }
    assert_mer_redlines(pack)
    if float(on.get("edge_budget_mult_final") or 0) > 1.0 + 1e-9:
        raise AssertionError("contrast violated leverage redline")
    return pack
