"""
RESEARCH_ONLY — 40% MDD explosive main-track calibration (AC-115).

Reuses locked-proxy Monte Carlo cells from
`research/evidence/relaxed_mdd_100k_theory_2026_12_09/` (AC-113) and
wave22 8% ceiling index (AC-112) as the production-contrast baseline.

Additionally re-runs a focused Monte Carlo pack (8% vs 40%) with a
moment-matched daily-R proxy when the sealed locked ledger is not in
this sparse checkout — confirmation only; primary numbers come from the
sha-pinned AC-113 grid that used the real locked formal equity→R.

Does NOT change production Portfolio MDD 8% / LOCKFILE / EVENTS.
ENABLE=false. AllowSend=false. Expectation ≠ guarantee.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import numpy as np

from a6research.relaxed_mdd_100k_theory_v1 import (  # type: ignore
    SCENARIOS,
    SEED_EQ,
    TARGET,
    TRADING_DAYS,
    first_principles,
    simulate_batch,
)

HK = ZoneInfo("Asia/Hong_Kong")
N_PATHS_CONFIRM = 8000
RNG_SEED = 20261209_40

REPO_ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
OUT_DIR = EVIDENCE_ROOT / "explosive_40pct_maintrack_2026_12_09"
UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
UPSTREAM_SUMMARY = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_summary.json"
)
WAVE22_INDEX = EVIDENCE_ROOT / "wave22" / "wave22_index.json"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, payload: Dict[str, Any]) -> str:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    digest = sha256_bytes(text.encode("utf-8"))
    path.with_suffix(path.suffix + ".sha256").write_text(digest + "\n", encoding="utf-8")
    return digest


def pick_cell(
    grid: List[Dict[str, Any]],
    *,
    scenario: str,
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
) -> Optional[Dict[str, Any]]:
    hits = [
        r
        for r in grid
        if r["scenario"] == scenario
        and abs(r["mdd_hard"] - mdd_hard) < 1e-12
        and abs(r["base_risk"] - base_risk) < 1e-12
        and abs(r["max_scale"] - max_scale) < 1e-12
        and abs(r["er_mult"] - er_mult) < 1e-9
    ]
    if not hits:
        return None
    # Prefer the last written (primary grid over compact duplicates)
    return hits[-1]


def slim_summary(cell: Dict[str, Any]) -> Dict[str, Any]:
    s = cell["summary"]
    return {
        "scenario": cell["scenario"],
        "mdd_hard": cell["mdd_hard"],
        "base_risk": cell["base_risk"],
        "max_scale": cell["max_scale"],
        "er_mult": cell["er_mult"],
        "n_paths": int(s["n_paths"]),
        "p_hit_100k": s["p_hit_100k"],
        "final_p10": s["final_p10"],
        "final_p50": s["final_p50"],
        "final_p90": s["final_p90"],
        "final_p95": s.get("final_p95"),
        "p_hard_stop": s["p_hard_stop"],
        "mdd_p50": s.get("mdd_p50"),
        "mdd_p90": s.get("mdd_p90"),
        "mdd_p95": s.get("mdd_p95"),
    }


def moment_matched_daily_r(proxy: Dict[str, Any], seed: int = RNG_SEED) -> np.ndarray:
    """Build a bootstrap pool matching locked proxy moments (n/mean/std).

    Not a substitute for sealed equity→R; used only when ledger absent,
    for confirmation re-runs. Upstream AC-113 grid remains primary.
    """
    n = int(proxy["proxy_daily_r_n"])
    mu = float(proxy["proxy_daily_r_mean"])
    sd = float(proxy["proxy_daily_r_std"])
    rng = np.random.default_rng(seed)
    # Slight negative skew via mixture to avoid pure-Gaussian optimism
    main = rng.normal(mu, sd, size=int(n * 0.92))
    left = rng.normal(mu - 1.1 * sd, sd * 0.85, size=n - len(main))
    raw = np.concatenate([main, left])
    # Exact moment match
    raw = raw - raw.mean()
    raw = raw * (sd / max(1e-12, raw.std(ddof=0))) + mu
    oos = float(proxy["e_r_combo_daily_oos"])
    blended = np.concatenate([raw, np.full(max(1, n // 10), oos)])
    return blended.astype(np.float64)


def run_confirm(
    daily_r: np.ndarray,
    *,
    mdd_hard: float,
    base_risk: float,
    max_scale: float,
    er_mult: float,
    seed: int,
) -> Dict[str, Any]:
    sc = SCENARIOS[1]  # baseline
    summary = simulate_batch(
        daily_r,
        scenario=sc,
        mdd_hard=mdd_hard,
        base_risk=base_risk,
        max_scale=max_scale,
        er_mult=er_mult,
        n_paths=N_PATHS_CONFIRM,
        seed=seed,
    )
    return {
        "scenario": "baseline",
        "mdd_hard": mdd_hard,
        "base_risk": base_risk,
        "max_scale": max_scale,
        "er_mult": er_mult,
        "summary": summary,
        "n_paths": N_PATHS_CONFIRM,
        "proxy_kind": "moment_matched_confirmation",
    }


def build_condition_pack() -> Dict[str, Any]:
    return {
        "track": "EXPLOSIVE_40PCT_MAINTRACK",
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "ENABLE": False,
        "AllowSend": False,
        "EA_LOCKFILE_EVENTS_untouched": True,
        "demo_two_week_continues": True,
        "risk_arbitration": {
            "control_line": {
                "label": "8pct_control",
                "mdd_hard": 0.08,
                "base_risk": 0.01,
                "max_scale": 3.0,
                "role": "production contrast only; do not rewrite LOCKFILE/EVENTS",
            },
            "explosive_line": {
                "label": "40pct_explosive",
                "mdd_hard": 0.40,
                "base_risk": 0.05,
                "max_scale": 3.0,
                "mdd_degrade_band": "0.30 → 0.40 linear to min_scale",
                "role": "RESEARCH main track; not live until evidence gates + user ENABLE",
            },
            "position_model": "risk_fraction × equity × EquityRiskScale (NOT blind broker leverage)",
            "mdd_arbiter": (
                "Hard stop freezes compounding at mdd_hard; degrade band shrinks scale "
                "before hard stop. Explosive track uses mdd_hard=0.40; control stays 0.08."
            ),
        },
        "minimum_evidence_gates": [
            {
                "id": "E1_proxy_pin",
                "need": "Locked five-line formal ledger／combo sha pinned; daily R reproducible",
            },
            {
                "id": "E2_mc_contrast",
                "need": "Side-by-side MC: 8% control vs 40% explosive with P(3y≥100k), p10, p50",
            },
            {
                "id": "E3_edge_durability",
                "need": "If relying on er_mult>1: sealed／G-PORT proof of durable E_R lift (not hypothetical)",
            },
            {
                "id": "E4_cost_slip",
                "need": "Demo slip／commission med+p90 still inside stress envelope used by formal net",
            },
            {
                "id": "E5_no_prod_write",
                "need": "ENABLE=false; AllowSend=false; LOCKFILE/EVENTS 8% untouched",
            },
        ],
        "failure_stops": [
            {
                "id": "F1_p10_collapse",
                "trigger": "Explosive pack confirm p10 < 0.7× seed (path ruin risk) AND P(≥100k)<5%",
                "action": "Freeze explosive risk raises; return to edge R&D under control line",
            },
            {
                "id": "F2_hard_stop_saturation",
                "trigger": "p_hard_stop ≥ 0.95 at chosen knobs with P(≥100k)<10%",
                "action": "Knobs invalid — cut base_risk or demand higher durable E_R before retry",
            },
            {
                "id": "F3_edge_decay",
                "trigger": "OOS／Demo rolling E_R < 0.5× locked OOS for ≥20 trading days",
                "action": "Halt explosive research sizing; re-gate lines",
            },
            {
                "id": "F4_corr_break",
                "trigger": "OOS max|ρ| > 0.45 for >10 trading days",
                "action": "Suspend equal-weight assumption; re-size／drop a line",
            },
            {
                "id": "F5_prod_bleed",
                "trigger": "Any attempt to write 40% into production LOCKFILE/EVENTS without gate pass",
                "action": "Hard refuse — research track only",
            },
        ],
        "verifiable_paths": [
            {
                "id": "P_A_current_edge_risk",
                "from": "locked five lines @ current E_R",
                "lever": "raise research MDD to ≈40% + base_risk≈5% / scale≤3",
                "gate": "E1+E2+E5; P(≥100k)≥10% on sha-pinned MC",
                "status_note": "Primary path for explosive track with current edge",
            },
            {
                "id": "P_B_edge_lift",
                "from": "locked five lines + new／stronger edge",
                "lever": "durable daily E_R ×≈3 (≈0.12) can lower MDD need toward ~20%",
                "gate": "E3 sealed proof before claiming path",
                "status_note": "Not yet evidenced; hypothetical lever only",
            },
            {
                "id": "P_C_new_lowcorr_line",
                "from": "new market line with positive OOS E_R and |ρ|≪0.30",
                "lever": "lift portfolio E_R without proportional MDD blow-up",
                "gate": "G-IS／G-OOS／G-PORT style seals; prior GBP/JPY sixth-line FAIL",
                "status_note": "Open research; no sixth line yet",
            },
        ],
    }


def main() -> Path:
    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    summary = (
        json.loads(UPSTREAM_SUMMARY.read_text(encoding="utf-8"))
        if UPSTREAM_SUMMARY.is_file()
        else {}
    )
    wave22 = (
        json.loads(WAVE22_INDEX.read_text(encoding="utf-8")) if WAVE22_INDEX.is_file() else {}
    )

    proxy = scan["proxy"]
    grid = scan["grid"]
    fp = scan.get("first_principles") or first_principles(proxy)

    # --- Primary packs from sha-pinned AC-113 grid ---
    control = pick_cell(
        grid, scenario="baseline", mdd_hard=0.08, base_risk=0.01, max_scale=3.0, er_mult=1.0
    )
    explosive = pick_cell(
        grid, scenario="baseline", mdd_hard=0.40, base_risk=0.05, max_scale=3.0, er_mult=1.0
    )
    explosive_risk1 = pick_cell(
        grid, scenario="baseline", mdd_hard=0.40, base_risk=0.01, max_scale=3.0, er_mult=1.0
    )
    if control is None or explosive is None:
        raise SystemExit("required control/explosive cells missing from upstream grid")

    # Aggressive best @40% already in scan; keep er-lift illustrations
    er_lifts = []
    for er in (1.0, 1.5, 2.0, 3.0, 5.0):
        cell = pick_cell(
            grid,
            scenario="baseline",
            mdd_hard=0.40,
            base_risk=0.01,
            max_scale=3.0,
            er_mult=er,
        )
        if cell:
            er_lifts.append(slim_summary(cell))

    # Risk sweep at MDD=40%, er=1
    risk_sweep_40 = []
    for risk in (0.01, 0.015, 0.02, 0.03, 0.05):
        for mx in (3.0, 5.0, 8.0):
            cell = pick_cell(
                grid,
                scenario="baseline",
                mdd_hard=0.40,
                base_risk=risk,
                max_scale=mx,
                er_mult=1.0,
            )
            if cell:
                risk_sweep_40.append(slim_summary(cell))

    # Best P@40% among er=1
    best_40 = max(risk_sweep_40, key=lambda r: r["p_hit_100k"]) if risk_sweep_40 else slim_summary(explosive)

    # --- Confirmation MC (moment-matched) ---
    daily_r = moment_matched_daily_r(proxy)
    confirm_rows = []
    packs = [
        ("control_8pct", 0.08, 0.01, 3.0, 1.0),
        ("explosive_40pct_primary", 0.40, 0.05, 3.0, 1.0),
        ("explosive_40pct_risk1", 0.40, 0.01, 3.0, 1.0),
        ("explosive_40pct_er3_risk1", 0.40, 0.01, 3.0, 3.0),
    ]
    seed = RNG_SEED
    for name, mdd, risk, mx, er in packs:
        seed += 17
        row = run_confirm(daily_r, mdd_hard=mdd, base_risk=risk, max_scale=mx, er_mult=er, seed=seed)
        row["pack_id"] = name
        confirm_rows.append(row)

    def confirm_by_id(pack_id: str) -> Dict[str, Any]:
        for r in confirm_rows:
            if r["pack_id"] == pack_id:
                return slim_summary(r)
        raise KeyError(pack_id)

    side_by_side = {
        "definition": {
            "horizon_trading_days": TRADING_DAYS,
            "seed_equity": SEED_EQ,
            "target_equity": TARGET,
            "metric": "P(final≥100k), final_p10, final_p50; RESEARCH_ONLY",
        },
        "upstream_ac113_locked_bootstrap": {
            "control_8pct_risk1_scale3_er1": slim_summary(control),
            "explosive_40pct_risk5_scale3_er1": slim_summary(explosive),
            "explosive_40pct_risk1_scale3_er1": slim_summary(explosive_risk1)
            if explosive_risk1
            else None,
            "best_40pct_er1_from_risk_sweep": best_40,
        },
        "confirmation_moment_matched": {
            "control_8pct": confirm_by_id("control_8pct"),
            "explosive_40pct_primary": confirm_by_id("explosive_40pct_primary"),
            "explosive_40pct_risk1": confirm_by_id("explosive_40pct_risk1"),
            "explosive_40pct_er3_risk1": confirm_by_id("explosive_40pct_er3_risk1"),
            "note": (
                "Confirmation uses moment-matched daily R (mean/std/n from locked proxy). "
                "Primary claim numbers = upstream AC-113 locked-bootstrap grid."
            ),
        },
        "wave22_8pct_ceiling_headline": wave22.get("headline"),
    }

    # Headline verdict from PRIMARY (upstream) numbers
    c = slim_summary(control)
    e = slim_summary(explosive)
    headline = {
        "control_8pct": {
            "p_hit_100k": c["p_hit_100k"],
            "final_p10": c["final_p10"],
            "final_p50": c["final_p50"],
            "knobs": "mdd=8% risk=1% scale≤3 er×1",
        },
        "explosive_40pct": {
            "p_hit_100k": e["p_hit_100k"],
            "final_p10": e["final_p10"],
            "final_p50": e["final_p50"],
            "knobs": "mdd=40% risk=5% scale≤3 er×1",
        },
        "delta_p_hit_100k": e["p_hit_100k"] - c["p_hit_100k"],
        "opportunity_bar": {
            "definition": "P(≥100k)≥10% on primary MC =『有機會』；≠中位達標／保證",
            "met_on_explosive_primary": bool(e["p_hit_100k"] >= 0.10),
            "median_hit_100k": bool(e["final_p50"] >= TARGET),
        },
        "one_liner_zh": (
            f"對照 8%：P(≥100k)={c['p_hit_100k']:.3f}、p50≈{c['final_p50']:.0f}、p10≈{c['final_p10']:.0f}；"
            f"爆發 40%＋risk5%：P≈{e['p_hit_100k']:.3f}、p50≈{e['final_p50']:.0f}、p10≈{e['final_p10']:.0f}。"
            f"{'達「有機會」門檻（P≥10%）；中位仍未到 100k。' if e['p_hit_100k'] >= 0.10 else '未達 P≥10%。'}"
            "期望≠保證。唔改生產閘。"
        ),
    }

    gaps = [
        "Sealed locked ledger／equity curve 未入本稀疏倉；本輪確認跑用 moment-matched 代理，主數字仍鎖 AC-113 sha。",
        "未建模成本漂移、跳空、強平、行為干預、流動性枯竭。",
        "er_mult>1 路徑（E_R×3／×5）仍屬假想——未有新密封 E_R 證據。",
        "p50≪100k（現 edge＋40%）：尾部先掂；中位達標未成立。",
        "生產 LOCKFILE／EVENTS／ENABLE 未改——本檔唔當實盤規則。",
    ]

    condition_pack = build_condition_pack()
    ts = datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")

    payload: Dict[str, Any] = {
        "tag": "EXPLOSIVE_40PCT_MAINTRACK_CALIBRATION",
        "claim_id": "AC115-EXPLOSIVE-40PCT-MAINTRACK-V1",
        "ts_hk": ts,
        "tz": "Asia/Hong_Kong",
        "kind": "RESEARCH_ONLY_CALIBRATION_SIDE_BY_SIDE",
        "RESEARCH_ONLY": True,
        "production_mdd_gate_unchanged": 0.08,
        "expectation_not_guarantee": True,
        "ENABLE": False,
        "AllowSend": False,
        "EA_LOCKFILE_EVENTS_untouched": True,
        "demo_two_week_continues": True,
        "model": "risk_fraction_x_equity_NOT_broker_leverage",
        "seed_equity": SEED_EQ,
        "target_equity": TARGET,
        "trading_days": TRADING_DAYS,
        "upstream": {
            "ac113_scan": str(UPSTREAM_SCAN),
            "ac113_scan_sha256": sha256_file(UPSTREAM_SCAN),
            "ac113_summary_sha256": sha256_file(UPSTREAM_SUMMARY)
            if UPSTREAM_SUMMARY.is_file()
            else None,
            "wave22_index": str(WAVE22_INDEX) if WAVE22_INDEX.is_file() else None,
            "wave22_index_sha256": sha256_file(WAVE22_INDEX) if WAVE22_INDEX.is_file() else None,
            "locked_proxy_source": proxy.get("source"),
            "locked_ledger_sha256": proxy.get("ledger_sha256"),
            "locked_combo_sha256": proxy.get("combo_sha256"),
            "knobs_generation": proxy.get("knobs_generation"),
        },
        "proxy": {
            "e_r_combo_daily_is": proxy.get("e_r_combo_daily_is"),
            "e_r_combo_daily_oos": proxy.get("e_r_combo_daily_oos"),
            "e_r_combo_daily_full": proxy.get("e_r_combo_daily_full"),
            "mdd_pct_formal_full": proxy.get("mdd_pct_formal_full"),
            "mdd_pct_formal_oos": proxy.get("mdd_pct_formal_oos"),
            "corr_max_abs_oos": proxy.get("corr_max_abs_oos"),
            "proxy_daily_r_n": proxy.get("proxy_daily_r_n"),
            "proxy_daily_r_mean": proxy.get("proxy_daily_r_mean"),
            "proxy_daily_r_std": proxy.get("proxy_daily_r_std"),
            "portfolio_trades_per_day_oos": proxy.get("portfolio_trades_per_day_oos"),
            "scheme": proxy.get("scheme"),
            "lines": proxy.get("lines"),
        },
        "first_principles": fp,
        "condition_pack": condition_pack,
        "headline": headline,
        "side_by_side": side_by_side,
        "risk_sweep_mdd40_er1": risk_sweep_40,
        "er_lift_at_mdd40_risk1_scale3": er_lifts,
        "confirmation_raw": [
            {
                **{k: r[k] for k in ("pack_id", "proxy_kind", "n_paths")},
                **slim_summary(r),
            }
            for r in confirm_rows
        ],
        "gaps_remaining": gaps,
        "honesty": [
            "RESEARCH_ONLY — 唔改生產 Portfolio MDD 8% 硬閘／LOCKFILE／EVENTS",
            "主數字來自 AC-113 locked-bootstrap 格點（sha 針）；確認跑＝moment-matched",
            "P(≥100k)≥10%＝『有機會』定義；≠保證、≠p50 達標",
            "ENABLE=false；AllowSend=false；Demo 兩週繼續",
            "expectation ≠ guarantee",
        ],
    }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    full_path = OUT_DIR / "explosive_40pct_maintrack_calibration.json"
    full_sha = write_json(full_path, payload)

    slim = {
        k: payload[k]
        for k in (
            "tag",
            "claim_id",
            "ts_hk",
            "RESEARCH_ONLY",
            "production_mdd_gate_unchanged",
            "ENABLE",
            "AllowSend",
            "demo_two_week_continues",
            "upstream",
            "proxy",
            "first_principles",
            "headline",
            "side_by_side",
            "condition_pack",
            "gaps_remaining",
            "honesty",
        )
    }
    slim["calibration_full_sha256"] = full_sha
    slim_path = OUT_DIR / "explosive_40pct_maintrack_summary.json"
    slim_sha = write_json(slim_path, slim)

    index = {
        "tag": "EXPLOSIVE_40PCT_MAINTRACK_INDEX",
        "ts_hk": ts,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "production_mdd_gate_unchanged": 0.08,
        "headline_one_liner_zh": headline["one_liner_zh"],
        "opportunity_met": headline["opportunity_bar"]["met_on_explosive_primary"],
        "median_hit_100k": headline["opportunity_bar"]["median_hit_100k"],
        "files": {
            "calibration": str(full_path),
            "calibration_sha256": full_sha,
            "summary": str(slim_path),
            "summary_sha256": slim_sha,
        },
        "contrast": {
            "control_p_hit_100k": c["p_hit_100k"],
            "control_p10": c["final_p10"],
            "control_p50": c["final_p50"],
            "explosive_p_hit_100k": e["p_hit_100k"],
            "explosive_p10": e["final_p10"],
            "explosive_p50": e["final_p50"],
        },
    }
    index_path = OUT_DIR / "explosive_40pct_maintrack_index.json"
    index_sha = write_json(index_path, index)

    print("RESEARCH_ONLY explosive 40% calibration done")
    print(headline["one_liner_zh"])
    print("wrote", full_path, full_sha)
    print("wrote", slim_path, slim_sha)
    print("wrote", index_path, index_sha)
    return full_path


if __name__ == "__main__":
    main()
