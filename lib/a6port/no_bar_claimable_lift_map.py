"""No-bar claimable day-rate lift map — first principles (AC-446).

Question: without local sealed Exness M5 100k + wave runtime, is there ANY
honest path left to lift claimable %/day above PTISRC ≈0.2782%/day?

Answer sealed here: ZERO cloud-executable honest lift paths.

Does NOT invent L5 ops shells. Does NOT fake 24-cell screens.
Does NOT reopen PAUSE families. Does NOT treat leverage/scale as day-rate.
ENABLE=false. success_claim*=false.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Tuple

from a6port.brain_upgrade_headroom import OPEN_EDGE_QUEUES
from a6port.equity_gap_accounting import (
    PTISRC_CLAIMABLE_DAILY_RATE,
    TARGET_DAILY_100X_PUBLISHED,
)

ROOT = Path(__file__).resolve().parents[2]
CLAIMABLE = float(PTISRC_CLAIMABLE_DAILY_RATE)
TARGET = float(TARGET_DAILY_100X_PUBLISHED)
GAP_X = TARGET / CLAIMABLE if CLAIMABLE else float("inf")

# Classifications for remaining candidates that might touch claimable %/day.
CLASS_NEEDS_LOCAL_BARS = "needs_local_bars"
CLASS_NEEDS_OTHER_DATA = "needs_other_data"
CLASS_HUB_ONLY_0X = "hub_only_0x"
CLASS_PAUSE_FORBIDDEN = "PAUSE_forbidden"
CLASS_ISOMORPHIC_SKIP = "isomorphic_SKIP"

SEALED_BAR_FILES = (
    "EURUSD_M5_6c37ad6319af.npz",
    "GBPUSD_M5_60a1e904aba4.npz",
    "XAUUSD_M5_d9213a8896ae.npz",
    "XAGUSD_M5_ca2670432792.npz",
)

SEALED_BAR_SHAS = {
    "EURUSD_M5_6c37ad6319af.npz": (
        "d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12"
    ),
    "GBPUSD_M5_60a1e904aba4.npz": (
        "331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a"
    ),
    "XAUUSD_M5_d9213a8896ae.npz": (
        "81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea"
    ),
    "XAGUSD_M5_ca2670432792.npz": (
        "6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27"
    ),
}

WAVE_PROBE_MODULES = (
    "mt5_bars_v1",
    "cost_screen_v1",
    "_wave23_bootstrap",
    "wave23_er_push_v1",
    "wave33_is_stable_v1",
)


def _edge_queue_candidates() -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for q in OPEN_EDGE_QUEUES:
        code = q["code"]
        lift = "unknown_until_screen"
        if code == "HHSO":
            lift = "second_order_cost_only_no_mint_0p61"
        out.append(
            {
                "id": code,
                "family": q["family"],
                "class": CLASS_NEEDS_LOCAL_BARS,
                "can_change_claimable_pct_day": True if code != "HHSO" else "second_order_only",
                "cloud_executable_now": False,
                "status": "BLOCKED_SELF_HOSTED",
                "data_needed": "sealed Exness M5 100k npz (4 symbols) + wave LOAD_ORDER (.py/.pyc)",
                "note": q.get("note") or "NOT_ISOMORPHIC; true 24-cell needs local bars",
                "claimable_lift_if_cloud_only": "0× (unavailable)",
            }
        )
    # PXC: dual-feature after CTC; still needs bars via CTCRC first.
    out.append(
        {
            "id": "PXC",
            "family": "feature-interaction-ptis-x-ctc-htf",
            "class": CLASS_NEEDS_LOCAL_BARS,
            "can_change_claimable_pct_day": True,
            "cloud_executable_now": False,
            "status": "FROZEN_AWAIT_CTCRC",
            "data_needed": "CTCRC true screen first (itself needs sealed bars) then dual-feature 24-cell",
            "note": "≠ sum PTISRC+CTCRC day-rates; hard frozen until CTC screen_ran",
            "claimable_lift_if_cloud_only": "0× (unavailable)",
        }
    )
    return out


def _hub_only_0x_candidates() -> List[Dict[str, Any]]:
    """Ops / weight / scale shells — physically cannot mint claimable %/day."""
    rows = [
        ("ERS", "equity-risk-scale", "risk$×scale; scale≠%/day"),
        ("SURV", "pass-below-sleeve-reweight-survivability-htf", "weights/recovery; 0× mint"),
        ("OSSO", "orthogonal-sleeve-stack-optimizer-htf", "sleeve weights/corr gate; 0× mint"),
        ("DPS", "drawdown-path-survivability-htf", "path DD diagnostics; 0× mint"),
        ("EHL", "edge-half-life-monitor-htf", "decay diagnostics; no day-rate mint"),
        ("PRBA", "portfolio-risk-budget-allocator-htf", "risk budget; 0× mint"),
        ("EDSG", "edge-decay-staleness-gate-htf", "actionable gate; 0× mint"),
        ("ECWA", "execution-cost-wall-adaptive-htf", "cost adaptive; ≠ entry reopen"),
        ("CEBT", "cockroach-equity-band-transition-s0-s1-htf", "band transition dry-run"),
        ("SORS", "session-order-risk-sequencer-htf", "session sequencer ops"),
        ("KSLD", "kill-switch-ladder-dryrun-htf", "ops halt intents"),
        ("PSIA", "paper-soak-integrity-auditor-htf", "soak integrity → freeze suggest"),
        ("MSER", "multi-source-equity-reconcile-freeze-htf", "reconcile → RISK_FREEZE"),
        ("VSHC", "vps-self-heal-restart-contract-htf", "restart contract; uptime only"),
        ("CMHG", "capacity-margin-headroom-gate-htf", "margin capacity gate; 0× mint"),
        ("HUB_OPS", "brain hub_ops shells (DD/session/heartbeat/sync)", "orchestration; 0× mint"),
    ]
    out: List[Dict[str, Any]] = []
    for code, family, note in rows:
        out.append(
            {
                "id": code,
                "family": family,
                "class": CLASS_HUB_ONLY_0X,
                "can_change_claimable_pct_day": False,
                "cloud_executable_now": "scaffold_or_smoke_only",
                "status": "HUB_ONLY_0X_DAY_RATE",
                "data_needed": "n/a for claimable %/day (ops/weights/risk$)",
                "note": note,
                "claimable_lift_if_cloud_only": "0×",
            }
        )
    return out


def _needs_other_data_non_lift() -> List[Dict[str, Any]]:
    """Need non-bar feeds for live function; still 0× on claimable %/day."""
    rows = [
        (
            "LocalAccountEquityFeed",
            "local MT5 AccountInfo equity feed",
            "needs_local_terminal",
            "equity feed ≠ microstruct σ; 0× claimable lift",
        ),
        (
            "CEBT_LIVE",
            "cockroach S0↔S1 live account band",
            "needs_real_account",
            "band transition; 0× claimable lift",
        ),
        (
            "VSHC_LIVE",
            "VPS self-heal live fault injection",
            "needs_vps",
            "uptime; 0× claimable lift",
        ),
        (
            "CMHG_LIVE",
            "capacity-margin live free-margin",
            "needs_broker_margin_feed",
            "freeze/throttle; 0× claimable lift",
        ),
        (
            "MSER_LIVE",
            "multi-source equity reconcile live",
            "needs_multi_source_feeds",
            "RISK_FREEZE path; 0× claimable lift",
        ),
    ]
    out: List[Dict[str, Any]] = []
    for code, family, data, note in rows:
        out.append(
            {
                "id": code,
                "family": family,
                "class": CLASS_NEEDS_OTHER_DATA,
                "can_change_claimable_pct_day": False,
                "cloud_executable_now": False,
                "status": "NEEDS_OTHER_DATA_NO_DAY_RATE_MINT",
                "data_needed": data,
                "note": note,
                "claimable_lift_if_cloud_only": "0×",
            }
        )
    return out


def _pause_forbidden_sample() -> List[Dict[str, Any]]:
    """Representative PAUSE families — full list in preferences; do not reopen."""
    families = [
        "EDGE_LIFT_PAUSE",
        "THICK_EDGE_CALENDAR_PAUSE",
        "SESSION_RANGE_PAUSE",
        "BAR_PATTERN_PAUSE",
        "MEANREV_STAT_PAUSE",
        "OPENING_GAP_PAUSE",
        "MP_DAYTYPE_PAUSE",
        "BAR_OHLC_GEOM_PAUSE",
        "CROSS_RESIDUAL_ISO_PAUSE",
        "HIGHER_MOMENT_JUMP_PAUSE",
        "IMPACT_SHARE_GEOM_PAUSE",
        "PERM_TEMP_IMPACT_SHARE_RETURN_CROSSCORR_LATTICE_PAUSE",
        "SPREAD_RETURN_CROSSCORR_PAUSE",
        "VOLUME_SIGN_RETURN_CROSSCORR_PAUSE",
        "GARMAN_KLASS_RETURN_CROSSCORR_LATTICE_PAUSE",
        "YANG_ZHANG_RETURN_CROSSCORR_LATTICE_PAUSE",
        "ROGERS_SATCHELL_RETURN_CROSSCORR_LATTICE_PAUSE",
        "MEILIJSON_RETURN_CROSSCORR_LATTICE_PAUSE",
    ]
    return [
        {
            "id": name,
            "family": name,
            "class": CLASS_PAUSE_FORBIDDEN,
            "can_change_claimable_pct_day": False,
            "cloud_executable_now": False,
            "status": "PAUSE_DO_NOT_REOPEN",
            "data_needed": "n/a",
            "note": "Already exhausted / sealed pause; reopen forbidden",
            "claimable_lift_if_cloud_only": "0× (forbidden)",
        }
        for name in families
    ]


def _isomorphic_skip() -> List[Dict[str, Any]]:
    rows = [
        ("HLRC", "hl-range-return-crosscorr-htf", "≅ QRSRC"),
        ("HLARC", "hl-range-abs-return-crosscorr-htf", "≅ QRSARC"),
        ("LHLRC", "log-hl-range-return-crosscorr-htf", "≅ Parkinson≅ABD≅QRSRC"),
        ("LHLARC", "log-hl-range-abs-return-crosscorr-htf", "≅ PARKARC≅ABDARC≅QRSARC"),
        ("GKHLRC", "garman-klass-oc-free-hl-only-return-crosscorr-htf", "≅ Parkinson≅QRSRC"),
        ("GKHARC", "garman-klass-oc-free-hl-only-abs-return-crosscorr-htf", "≅ PARKARC≅QRSARC"),
        ("PTIS_LAG1_R", "ptis-lag1-signed-return-crosscorr-rename", "≅ PTISRC"),
        ("PTIS_LAG1_AR", "ptis-lag1-abs-return-crosscorr-rename", "≅ PTISARC"),
        ("OSSO_SOFT", "osso-soft-throttle-rename-htf", "≅ OSSO"),
        ("MSCT", "multi-sleeve-correlation-throttle-htf", "≅ OSSO"),
        ("ERS_SCALE_DR", "ers-day-rate-scaled-budget-htf", "≅ fake leverage; scale≠day-rate"),
        ("HUB_GAP_DR", "hub-headroom-gap-as-day-rate-htf", "≅ fake leverage; gap_x≠day-rate"),
        ("HCW_REOPEN", "hcw-entry-cost-wall-reopen-htf", "≅ HCW entry; forbidden reopen"),
        ("SESS_REOPEN", "session-range-entry-reopen-htf", "≅ SESSION_RANGE_PAUSE"),
        ("HB_RENAME", "self-heal-heartbeat-rename-htf", "≅ hub heartbeat rename"),
    ]
    return [
        {
            "id": code,
            "family": family,
            "class": CLASS_ISOMORPHIC_SKIP,
            "can_change_claimable_pct_day": False,
            "cloud_executable_now": False,
            "status": "FAMILY_SKIPPED_ISOMORPHIC",
            "data_needed": "n/a",
            "note": note,
            "claimable_lift_if_cloud_only": "0× (SKIP; not a new screen)",
        }
        for code, family, note in rows
    ]


def probe_cloud_sealed_availability(root: Path | None = None) -> Dict[str, Any]:
    """Prove sealed bars + wave runtime unavailable in this environment."""
    base = root or ROOT
    bars_dir = base / "research" / "evidence" / "wave32_nonoil_2026_12_09" / "bars"
    bar_rows = []
    bars_present = 0
    for name, want in SEALED_BAR_SHAS.items():
        path = bars_dir / name
        present = path.is_file()
        if present:
            bars_present += 1
        bar_rows.append(
            {
                "file": name,
                "present": present,
                "want_sha256": want,
                "got_sha256": None,  # never hash-substitute; missing ⇒ null
            }
        )

    wave_ok = 0
    missing_wave: List[str] = []
    for mod in WAVE_PROBE_MODULES:
        try:
            __import__(f"a6research.{mod}")
            wave_ok += 1
        except Exception:
            missing_wave.append(mod)

    return {
        "bars_dir": str(bars_dir),
        "bars_dir_exists": bars_dir.is_dir(),
        "bars_present": bars_present,
        "bars_total": len(SEALED_BAR_SHAS),
        "bars": bar_rows,
        "wave_probe_ok": wave_ok,
        "wave_probe_total": len(WAVE_PROBE_MODULES),
        "missing_wave_probe": missing_wave,
        "ready_for_ctcrc_local": bars_present == len(SEALED_BAR_SHAS) and not missing_wave,
        "public_csv_dukascopy_substitution_allowed": False,
        "fake_24_cell_allowed": False,
    }


def inventory_candidates() -> List[Dict[str, Any]]:
    return (
        _edge_queue_candidates()
        + _hub_only_0x_candidates()
        + _needs_other_data_non_lift()
        + _pause_forbidden_sample()
        + _isomorphic_skip()
    )


def classify_counts(cands: List[Dict[str, Any]]) -> Dict[str, int]:
    counts = {
        CLASS_NEEDS_LOCAL_BARS: 0,
        CLASS_NEEDS_OTHER_DATA: 0,
        CLASS_HUB_ONLY_0X: 0,
        CLASS_PAUSE_FORBIDDEN: 0,
        CLASS_ISOMORPHIC_SKIP: 0,
    }
    for c in cands:
        counts[c["class"]] = counts.get(c["class"], 0) + 1
    return counts


def cloud_executable_claimable_lift_paths(cands: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Honest paths that (a) can change claimable %/day and (b) run now in cloud."""
    out = []
    for c in cands:
        if not c.get("can_change_claimable_pct_day"):
            continue
        if c.get("can_change_claimable_pct_day") == "second_order_only":
            continue
        if c.get("cloud_executable_now") is True:
            out.append(c)
    return out


def physical_reasons_zero() -> List[str]:
    return [
        "可宣稱日率＝密封 OOS 微結構邊（硬閘下），唔係風險預算／權重／uptime 代數。",
        "Hub／L2–L4b 運維殼（ERS／SURV／OSSO／VSHC／CMHG 等）只改 risk$／袖權／凍結／復機 → 物理上 0× 抬 %/日。",
        "所有仍可能動針嘅非同構邊族（CTCRC…MLPTIS／PXC）要密封 Exness M5 OHLC＋wave 先計 σ、先真屏 24 格。",
        "本雲端環境密封 npz＝0／4；wave 探測模組缺失；唔准用公開 CSV／Dukascopy 頂替。",
        "PAUSE 族禁重開；同構表親 SKIP；槓桿／scale／gap_x 扮日率＝SKIP。",
        "因此：無 bar 下誠實雲端可執行抬邊路徑數＝0。",
    ]


def build_no_bar_claimable_lift_map(
    root: Path | None = None,
) -> Dict[str, Any]:
    cands = inventory_candidates()
    avail = probe_cloud_sealed_availability(root)
    lift_now = cloud_executable_claimable_lift_paths(cands)
    counts = classify_counts(cands)
    zero = len(lift_now) == 0
    return {
        "kind": "no_bar_claimable_lift_map",
        "status": "NO_BAR_CLAIMABLE_LIFT_MAP_SEALED_ZERO",
        "tracker": "AC-446",
        "parent": "AC-131",
        "prior": "AC-445 / PR#364",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "success_claim": False,
        "success_claim_capital_scale": False,
        "success_claim_3y_100x": False,
        "day_rate_minted": False,
        "l5_ops_shell_invented": False,
        "claimable_holds_ptisrc": round(CLAIMABLE, 6),
        "claimable_pct_day": round(CLAIMABLE * 100, 4),
        "target_0p61": TARGET,
        "gap_x": round(GAP_X, 4),
        "verdict": "ZERO",
        "verdict_zh": "無——冇密封 bar／wave 下，誠實抬可宣稱日率路徑＝0",
        "cloud_executable_claimable_lift_path_count": len(lift_now),
        "cloud_executable_claimable_lift_paths": lift_now,
        "classification_counts": counts,
        "candidates": cands,
        "cloud_availability": avail,
        "physical_reasons_zh": physical_reasons_zero(),
        "only_honest_unblock": [
            "agent worker start（本機 self-hosted）",
            "密封 Exness M5 100k npz sha 核對＋wave LOAD_ORDER",
            "scripts/local_return_ctcrc_queue.ps1 → CTCRC 真 24 格起隊列",
        ],
        "do_not": [
            "invent L5 ops shells as day-rate lift",
            "fake 24-cell screens",
            "reopen PAUSE families",
            "use leverage/scale/gap_x as day-rate",
            "substitute Dukascopy/public CSV for sealed Exness",
            "sum W33 + PTISRC",
        ],
        "ptisrc_sleeve_data_contract": {
            "feature": "perm-temp-impact-share (PTIS) × signed return crosscorr",
            "symbols": ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"],
            "bars": "sealed Exness M5 100k npz",
            "runtime": "wave LOAD_ORDER + cost_screen + is_stable",
            "cost": "lib/a6cost/exness_cost_params_v1.json ×1.5",
            "oil_mass": 0,
            "claimable_oos_day_rate": CLAIMABLE,
            "status": "PASS_BELOW_0P61 (lattice paused; hold claimable)",
        },
    }


def assert_no_bar_claimable_lift_contract(pack: Dict[str, Any] | None = None) -> None:
    p = pack or build_no_bar_claimable_lift_map()
    assert p["ENABLE"] is False
    assert p["AllowSend"] is False
    assert p["fake_24_cell"] is False
    assert p["gate_relaxed"] is False
    assert p["success_claim"] is False
    assert p["success_claim_3y_100x"] is False
    assert p["l5_ops_shell_invented"] is False
    assert p["verdict"] == "ZERO"
    assert p["cloud_executable_claimable_lift_path_count"] == 0
    assert p["cloud_availability"]["bars_present"] == 0
    assert p["cloud_availability"]["ready_for_ctcrc_local"] is False
    assert p["cloud_availability"]["public_csv_dukascopy_substitution_allowed"] is False
    # Any candidate that can change claimable must not be cloud-executable now.
    for c in p["candidates"]:
        if c.get("can_change_claimable_pct_day") is True:
            assert c.get("cloud_executable_now") is False
            assert c["class"] == CLASS_NEEDS_LOCAL_BARS


def summarize_for_cli(pack: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "status": pack["status"],
        "verdict": pack["verdict"],
        "verdict_zh": pack["verdict_zh"],
        "cloud_executable_claimable_lift_path_count": pack[
            "cloud_executable_claimable_lift_path_count"
        ],
        "claimable_pct_day": pack["claimable_pct_day"],
        "gap_x": pack["gap_x"],
        "bars_present": pack["cloud_availability"]["bars_present"],
        "wave_probe_ok": pack["cloud_availability"]["wave_probe_ok"],
        "ENABLE": pack["ENABLE"],
        "success_claim": pack["success_claim"],
    }


__all__ = [
    "CLAIMABLE",
    "TARGET",
    "GAP_X",
    "assert_no_bar_claimable_lift_contract",
    "build_no_bar_claimable_lift_map",
    "cloud_executable_claimable_lift_paths",
    "inventory_candidates",
    "probe_cloud_sealed_availability",
    "summarize_for_cli",
]
