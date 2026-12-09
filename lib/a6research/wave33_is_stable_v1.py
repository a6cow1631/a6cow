"""
RESEARCH_ONLY — Wave33 IS-stable / OOS-no-decay first-principles screen (AC-128).

Upstream Wave32:
  NONOIL_FOLD_FAIL_GATES
  - US500 MEANREV coarse passer IS≈0.0085 (knife) / OOS≈0.078
  - Fold joint stress=0; seal core=0; best ×1.5≈86.7k (worse than W31≈92k)

Wave33 angle (first principles):
  1) Screen: IS stable AND OOS not decaying — reject IS≪OOS luck AND knife IS.
  2) Portfolio: avoid oil OOS-premium tilt dominance (IS-cap / drop unstable oil).
  3) Retest joint anti-stress (×1.5 p50, hard-stop) + calendar seal.
  4) success_claim only if stress AND seal both clearly improve or pass.

Red lines:
  ENABLE=false; AllowSend=false; prod Portfolio MDD 8% untouched.
  Expectation ≠ guarantee. Coarse WF ≠ sealed. No fabricated bars.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import traceback
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from _wave23_bootstrap import bootstrap  # noqa: E402
from a6research.wave25_family_strats_v1 import register_wave25_runners  # noqa: E402

from a6research.explosive_40pct_maintrack_calibrate_v1 import (  # type: ignore
    moment_matched_daily_r,
)
from a6research.wave23_er_push_v1 import (  # type: ignore
    EXPLOSIVE,
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave26_compound_v1 import (  # type: ignore
    extract_measured_edges,
)
from a6research.wave27_ceiling_v1 import (  # type: ignore
    weighted_combo,
)
from a6research.wave28_robust_v1 import (  # type: ignore
    COST_PRIMARY,
    haircut_combo,
    scheme_combo,
    tilt_weights,
)
from a6research.wave29_stress_100k_v1 import (  # type: ignore
    SIX_DIGIT,
)
from a6research.wave30_gap_close_v1 import (  # type: ignore
    run_pack,
)
from a6research.wave30_sealed_v1 import (  # type: ignore
    SEAL_THIRD_FRAC_MIN,
    gport_spirit_locked5,
    moment_pool,
    segment_joint,
)

HK_NOTE = "Asia/Hong_Kong"
N_PATHS_NOTE = "run_mc_cell uses wave25 N_PATHS=6000"
RNG_SEED = 20261209_3333

OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave33_is_stable_2026_12_09"
BARS_DIR = OUT_DIR / "bars"
LINES_DIR = OUT_DIR / "lines"
COST_PROBE_PATH = OUT_DIR / "wave33_cost_overlay.json"

EVIDENCE_ROOT = REPO_ROOT / "research" / "evidence"
UPSTREAM_SCAN = (
    EVIDENCE_ROOT
    / "relaxed_mdd_100k_theory_2026_12_09"
    / "relaxed_mdd_100k_theory_scan.json"
)
W31_HANDOFF = EVIDENCE_ROOT / "wave31_oil_seal_2026_12_09" / "wave31_oil_seal_handoff.json"
W32_WF = EVIDENCE_ROOT / "wave32_nonoil_2026_12_09" / "wave32_nonoil_handoff.json"
W32_SECOND = (
    EVIDENCE_ROOT / "wave32_nonoil_2026_12_09" / "wave32_second_pass_near_miss.json"
)
W32_COST = EVIDENCE_ROOT / "wave32_nonoil_2026_12_09" / "wave32_live_cost_probe.json"

W19_BARS = EVIDENCE_ROOT / "wave19" / "bars"
W20_BARS = EVIDENCE_ROOT / "wave20" / "bars"
W23_BARS = EVIDENCE_ROOT / "wave23_er_push_2026_12_09" / "bars"
W24_BARS = EVIDENCE_ROOT / "wave24_er_push_2026_12_09" / "bars"
W25_BARS = EVIDENCE_ROOT / "wave25_alpha_2026_12_09" / "bars"
W32_BARS = EVIDENCE_ROOT / "wave32_nonoil_2026_12_09" / "bars"

ARCHIVED_COST = Path(
    r"C:\Users\USER\a6cow_ft_pull_20261114\config\exness_cost_params_v1.json"
)

BAR_COUNT = 100_000
HARD_N_IS = 100
# First-principles IS-stable gate (rejects W32 US500 knife IS≈0.0085)
E_IS_FLOOR = 0.03
IS_RATIO_MIN = 0.60  # e_is / e_oos — reject IS≪OOS luck
OOS_KEEP_MIN = 0.50  # e_oos / e_is — reject severe OOS decay

# Frozen W30 process layer (VS=1)
PACK_DEG, PACK_TAP, PACK_FLOOR = 0.33, 0.30, 0.28
PACK_RISK, PACK_SCALE, PACK_VS = 0.05, 0.87, 1.0

W31_NEAREST_C15 = 91960.60066732686
W31_NEAREST_GAP = 8039.399332673143
W32_BEST_C15 = 86683.59902124069
W31_CALENDAR_CORE = False
W32_CALENDAR_CORE = False

BROKER_EXT = {
    "EURUSD": "EURUSDm",
    "GBPUSD": "GBPUSDm",
    "USDJPY": "USDJPYm",
    "XAUUSD": "XAUUSDm",
    "XAGUSD": "XAGUSDm",
    "US30": "US30m",
    "USTEC": "USTECm",
    "AUDUSD": "AUDUSDm",
    "NZDUSD": "NZDUSDm",
    "USDCAD": "USDCADm",
    "BTCUSD": "BTCUSDm",
    "HK50": "HK50m",
    "JP225": "JP225m",
    "UK100": "UK100m",
    "US500": "US500m",
    "XCUUSD": "XCUUSDm",
    "UKOIL": "UKOILm",
    "XNGUSD": "XNGUSDm",
    "EURJPY": "EURJPYm",
    "AUDJPY": "AUDJPYm",
    "AUS200": "AUS200m",
    "EURGBP": "EURGBPm",
    "USDCHF": "USDCHFm",
    "ETHUSD": "ETHUSDm",
}


def load_json(path: Path) -> Dict[str, Any]:
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def install_a6cost() -> Dict[str, Any]:
    """Load a6cost from pyc + archived 7-symbol params; overlay W32 live rows."""
    pyc = LIB_ROOT / "a6cost" / "__pycache__" / "__init__.cpython-314.pyc"
    if not pyc.is_file():
        matches = list((LIB_ROOT / "a6cost" / "__pycache__").glob("__init__.cpython-*.pyc"))
        if not matches:
            raise SystemExit("missing a6cost __init__ pyc")
        pyc = matches[0]
    dest = pyc.parent / "exness_cost_params_v1.json"
    if ARCHIVED_COST.is_file():
        raw = ARCHIVED_COST.read_bytes()
        dest.write_bytes(raw)
        (pyc.parent / "exness_cost_params_v1.json.sha256").write_text(
            hashlib.sha256(raw).hexdigest() + "\n", encoding="utf-8"
        )
    spec = importlib.util.spec_from_file_location("a6cost", pyc)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["a6cost"] = mod
    spec.loader.exec_module(mod)
    base = deepcopy(mod.load_live_params())
    by = {s["key"]: s for s in base.get("symbols") or []}
    # Fix None point on US30/USTEC from archive
    w32 = load_json(W32_COST)
    for k, row in (w32.get("cost_rows") or {}).items():
        if not row.get("ok"):
            continue
        patch = {
            "key": k,
            "broker_symbol": row["broker_symbol"],
            "spread_med_overall": float(row["spread_med_overall"]),
            "spread_p90_overall": float(row["spread_p90_overall"]),
            "slippage_floor_per_side": float(row["slippage_floor_per_side"]),
            "commission_standard": float(row.get("commission_standard") or 0.0),
            "point": float(row["point"]),
            "contract_size": float(row["contract_size"]),
            "digits": int(row["digits"]),
            "slippage_measured": row.get("slippage_measured")
            or {"adverse_price_med": float(row["slippage_floor_per_side"])},
            "swap_history": row.get("swap_history")
            or [{"long_points": None, "short_points": None}],
        }
        if k in by:
            # overwrite None / missing numeric fields
            for fld in (
                "point",
                "spread_med_overall",
                "spread_p90_overall",
                "slippage_floor_per_side",
                "contract_size",
                "digits",
                "broker_symbol",
            ):
                if by[k].get(fld) is None:
                    by[k][fld] = patch[fld]
            if by[k].get("slippage_measured") is None:
                by[k]["slippage_measured"] = patch["slippage_measured"]
        else:
            by[k] = patch
    for k, s in list(by.items()):
        if s.get("point") is None:
            # last-resort discrete defaults for locked indices
            s["point"] = 0.01 if k in ("US30", "USTEC", "US500") else 1e-5
        if s.get("slippage_floor_per_side") is None:
            s["slippage_floor_per_side"] = 0.0
    base["symbols"] = list(by.values())
    base["wave33_cost_note"] = (
        "archived7_sha84905 overlay + wave32 live rows; pin 72ec1d04 ABSENT_ON_DISK"
    )
    mod.load_live_params = lambda: base  # type: ignore
    return {
        "n_symbols": len(base["symbols"]),
        "archived_sha256": hashlib.sha256(ARCHIVED_COST.read_bytes()).hexdigest()
        if ARCHIVED_COST.is_file()
        else None,
        "pinned_72ec1d04_present": False,
        "note": base["wave33_cost_note"],
    }


def is_stable_gate(
    e_is: float,
    e_oos: float,
    n_is: int,
    *,
    e_is_floor: float = E_IS_FLOOR,
    is_ratio_min: float = IS_RATIO_MIN,
    oos_keep_min: float = OOS_KEEP_MIN,
    hard_n: int = HARD_N_IS,
) -> Dict[str, Any]:
    """IS stable ∧ OOS not decaying. Rejects IS≪OOS luck and knife IS."""
    e_is = float(e_is or 0.0)
    e_oos = float(e_oos or 0.0)
    n_is = int(n_is or 0)
    is_ratio = (e_is / e_oos) if e_oos > 1e-12 else None
    oos_keep = (e_oos / e_is) if e_is > 1e-12 else None
    reasons: List[str] = []
    if n_is < hard_n:
        reasons.append(f"n_is<{hard_n} ({n_is})")
    if e_is <= 0:
        reasons.append(f"e_is<=0 ({e_is:.4f})")
    elif e_is < e_is_floor:
        reasons.append(f"e_is_knife<{e_is_floor:g} ({e_is:.4f})")
    if e_oos <= 0:
        reasons.append(f"e_oos<=0 ({e_oos:.4f})")
    if is_ratio is not None and is_ratio < is_ratio_min:
        reasons.append(f"IS≪OOS is_ratio={is_ratio:.3f}<{is_ratio_min:g}")
    if oos_keep is not None and oos_keep < oos_keep_min:
        reasons.append(f"OOS_decay oos_keep={oos_keep:.3f}<{oos_keep_min:g}")
    ok = len(reasons) == 0
    return {
        "pass": ok,
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "n_is": n_is,
        "is_ratio": is_ratio,
        "oos_keep": oos_keep,
        "e_is_floor": e_is_floor,
        "is_ratio_min": is_ratio_min,
        "oos_keep_min": oos_keep_min,
        "fail_reasons": reasons,
        "gate": "IS_STABLE_AND_OOS_NO_DECAY",
    }


def screen_edge(row: Dict[str, Any], *, source: str) -> Dict[str, Any]:
    g = is_stable_gate(
        float(row.get("e_r_is") or 0.0),
        float(row.get("e_r_oos") or 0.0),
        int(row.get("n_is") or 0),
    )
    return {
        "symbol": row.get("symbol"),
        "cell_id": row.get("cell_id"),
        "family": row.get("family"),
        "source": source,
        "e_r_is": g["e_r_is"],
        "e_r_oos": g["e_r_oos"],
        "n_is": g["n_is"],
        "is_stable_pass": g["pass"],
        "is_ratio": g["is_ratio"],
        "oos_keep": g["oos_keep"],
        "fail_reasons": g["fail_reasons"],
        "evidence_sha256": row.get("evidence_sha256"),
        "oil": bool(str(row.get("symbol", "")).upper() == "USOIL")
        or "USOIL" in str(row.get("cell_id", "")).upper()
        or "oil" in str(row.get("family", "")).lower(),
    }


def _mr(
    symbol: str,
    cell: str,
    *,
    signal_hours: List[int],
    z_k: float = 1.5,
    mid_len: int = 48,
    ts: int = 48,
    rr: float = 2.0,
    side_mode: str = "both",
    cache: str = "auto",
    hyp: str = "",
) -> Dict[str, Any]:
    return {
        "symbol": symbol,
        "cell_id": cell,
        "family": "atr-band-meanrev",
        "role": "is_stable_recal",
        "runner": "atr_band_meanrev",
        "prefer_cache": cache,
        "params": {
            "atr_len": 14,
            "mid_len": int(mid_len),
            "z_k": float(z_k),
            "stop_atr_mult": 1.0,
            "side_mode": side_mode,
            "signal_hours": list(signal_hours),
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": int(ts),
            "rr_overlay": float(rr),
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": hyp or f"{symbol} meanrev IS-stable recal",
    }


def _orb(
    symbol: str,
    cell: str,
    *,
    orb_hours: List[int],
    entry_hours: List[int],
    side_mode: str = "both",
    orb_bars: int = 6,
    ts: int = 72,
    rr: float = 2.5,
    cache: str = "auto",
    hyp: str = "",
) -> Dict[str, Any]:
    return {
        "symbol": symbol,
        "cell_id": cell,
        "family": "session-orb-continuation",
        "role": "is_stable_recal",
        "runner": "session_orb_continuation",
        "prefer_cache": cache,
        "params": {
            "k_beyond_atr": 0.0,
            "atr_len": 14,
            "side_mode": side_mode,
            "orb_hours": list(orb_hours),
            "entry_hours": list(entry_hours),
            "orb_bars": int(orb_bars),
            "stop_distance_price": None,
            "take_distance_price": None,
            "time_stop_bars": int(ts),
            "rr_overlay": float(rr),
            "stop_rule": "ATR_MATCHED_EURUSD_WAVE10_THEN_RR_2p5",
        },
        "hypothesis": hyp or f"{symbol} ORB IS-stable recal",
    }


# Discrete true-bar books: locked5 recalibration + non-oil IS-stable hunters.
# Aim: lift OOS-decay locked lines and find non-oil edges that survive IS-stable gate.
BOOKS: List[Dict[str, Any]] = [
    # --- Locked5 OOS-decay repair (USTEC / US30 / XAG) ---
    _mr(
        "USTEC",
        "USTEC-MEANREV-NY-Z1p5-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18, 19],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave20",
        hyp="USTEC meanrev — repair OOS decay vs champion",
    ),
    _mr(
        "USTEC",
        "USTEC-MEANREV-NY-Z2-M96-TS96-RR2",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        mid_len=96,
        ts=96,
        rr=2.0,
        cache="wave20",
    ),
    _orb(
        "USTEC",
        "USTEC-ORB-NY-BOTH-N6-TS96-RR2p5",
        orb_hours=[14, 15],
        entry_hours=[15, 16, 17, 18],
        ts=96,
        cache="wave20",
    ),
    _mr(
        "US30",
        "US30-MEANREV-NY-Z1p5-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave20",
        hyp="US30 meanrev — repair OOS decay",
    ),
    _mr(
        "US30",
        "US30-MEANREV-NY-Z2-M96-TS96-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        mid_len=96,
        ts=96,
        rr=2.5,
        cache="wave20",
    ),
    _orb(
        "US30",
        "US30-ORB-NY-BOTH-N6-TS72-RR2p5",
        orb_hours=[14, 15],
        entry_hours=[15, 16, 17, 18],
        cache="wave20",
    ),
    _mr(
        "XAGUSD",
        "XAGUSD-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave20",
        hyp="XAG meanrev — repair OOS decay",
    ),
    _mr(
        "XAGUSD",
        "XAGUSD-MEANREV-LOND-Z2-M96-TS96-RR2",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=2.0,
        mid_len=96,
        ts=96,
        rr=2.0,
        cache="wave20",
    ),
    _orb(
        "XAGUSD",
        "XAGUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave20",
    ),
    # --- Locked5 already-stable: confirm + mild variants ---
    _mr(
        "EURUSD",
        "EURUSD-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _mr(
        "XAUUSD",
        "XAUUSD-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _orb(
        "XAUUSD",
        "XAUUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave25",
    ),
    # --- Non-oil hunters (reject W32 knife pattern via IS floor) ---
    _mr(
        "US500",
        "US500-MEANREV-NY-Z2-M48-TS96-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=96,
        rr=2.5,
        cache="wave32",
        hyp="W32 passer retest under IS-stable gate (expect knife reject)",
    ),
    _mr(
        "US500",
        "US500-MEANREV-NY-Z1p5-M96-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=1.5,
        mid_len=96,
        ts=72,
        rr=2.5,
        cache="wave32",
        hyp="US500 meanrev milder z — seek IS floor",
    ),
    _mr(
        "JP225",
        "JP225-MEANREV-ASIA-Z1p5-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5, 6],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave32",
    ),
    _mr(
        "UK100",
        "UK100-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "AUDUSD",
        "AUDUSD-MEANREV-ASIA-Z1p5-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave23",
    ),
    _mr(
        "GBPUSD",
        "GBPUSD-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave25",
    ),
    _orb(
        "GBPUSD",
        "GBPUSD-ORB-LOND-BOTH-N6-TS72-RR2p5",
        orb_hours=[7, 8],
        entry_hours=[8, 9, 10, 11],
        cache="wave25",
    ),
    _mr(
        "NZDUSD",
        "NZDUSD-MEANREV-ASIA-Z1p5-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave32",
    ),
    _mr(
        "BTCUSD",
        "BTCUSD-MEANREV-NY-Z2-M48-TS72-RR2p5",
        signal_hours=[14, 15, 16, 17, 18],
        z_k=2.0,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _orb(
        "AUS200",
        "AUS200-ORB-ASIA-BOTH-N6-TS72-RR2p5",
        orb_hours=[0, 1],
        entry_hours=[1, 2, 3, 4],
        cache="wave24",
    ),
    _mr(
        "AUS200",
        "AUS200-MEANREV-ASIA-Z1p5-M48-TS72-RR2p5",
        signal_hours=[0, 1, 2, 3, 4, 5],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave24",
    ),
    _mr(
        "XCUUSD",
        "XCUUSD-MEANREV-LOND-Z1p5-M48-TS72-RR2p5",
        signal_hours=[8, 9, 10, 11, 12],
        z_k=1.5,
        ts=72,
        rr=2.5,
        cache="wave23",
        hyp="Copper meanrev non-oil",
    ),
]


def cache_dirs() -> List[Path]:
    return [
        W32_BARS,
        W25_BARS,
        W24_BARS,
        W23_BARS,
        W20_BARS,
        W19_BARS,
        BARS_DIR,
    ]


def resolve_cache(symbol: str, prefer: str = "auto") -> Path:
    pref_map = {
        "wave32": W32_BARS,
        "wave25": W25_BARS,
        "wave24": W24_BARS,
        "wave23": W23_BARS,
        "wave20": W20_BARS,
        "wave19": W19_BARS,
    }
    if prefer in pref_map and pref_map[prefer].is_dir():
        d = pref_map[prefer]
        if any(p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in d.iterdir()):
            return d
    for d in cache_dirs():
        if not d.is_dir():
            continue
        if any(p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in d.iterdir()):
            return d
    return BARS_DIR


def eval_pack_pair(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_base: int,
) -> Dict[str, Any]:
    base = run_pack(
        daily_r,
        combo_e_r=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_base,
        deg=PACK_DEG,
        tap=PACK_TAP,
        floor=PACK_FLOOR,
        base_risk=PACK_RISK,
        max_scale=PACK_SCALE,
        vol_shrink=PACK_VS,
    )
    c15 = run_pack(
        daily_r,
        combo_e_r=haircut_combo(combo, COST_PRIMARY),
        e5=e5,
        mdd_hard=mdd_hard,
        seed=seed_base + 17,
        deg=PACK_DEG,
        tap=PACK_TAP,
        floor=PACK_FLOOR,
        base_risk=PACK_RISK,
        max_scale=PACK_SCALE,
        vol_shrink=PACK_VS,
    )
    joint = bool(
        base["hard_ok"]
        and base["beats_w27"]
        and base["p50_ge_100k"]
        and c15["hard_ok"]
        and c15["beats_w27"]
        and c15["p50_ge_100k"]
    )
    return {
        "combo_e_r": float(combo),
        "baseline": base,
        "cost_x1p5": c15,
        "joint_pass": joint,
        "gap_c15": float(SIX_DIGIT - c15["final_p50"]),
    }


def calendar_core(
    proxy: Dict[str, Any],
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed0: int,
) -> Dict[str, Any]:
    ctr = {"n": 0}

    def seed_fn() -> int:
        ctr["n"] += 1
        return int(seed0 + 1009 * ctr["n"])

    discovery = moment_matched_daily_r(proxy, seed=seed0)
    alt = moment_pool(proxy, seed=seed0 + 777)
    oos_mu = float(proxy.get("proxy_daily_r_mean_oos") or proxy["proxy_daily_r_mean"])
    oos_sd = float(proxy.get("proxy_daily_r_std_oos") or proxy["proxy_daily_r_std"])
    oos_n = max(80, int(proxy["proxy_daily_r_n"] * 0.35))
    oos_win = moment_pool(proxy, seed=seed0 + 888, n=oos_n, mu=oos_mu, sd=oos_sd)

    seg_alt = segment_joint(
        alt,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="alt_moment_seed",
        kind="sealed_alt_seed",
        sealed_flag=True,
    )
    seg_oos = segment_joint(
        oos_win,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="oos_window_moments",
        kind="sealed_oos_window",
        sealed_flag=True,
    )
    n = len(discovery)
    cuts = [0, n // 3, 2 * n // 3, n]
    thirds = []
    for i in range(3):
        chunk = discovery[cuts[i] : cuts[i + 1]]
        thirds.append(
            segment_joint(
                chunk,
                combo=combo,
                e5=e5,
                mdd_hard=mdd_hard,
                seed_fn=seed_fn,
                tag=f"calendar_third_{i}",
                kind="sealed_third",
                sealed_flag=True,
            )
        )
    third_pass_n = sum(1 for t in thirds if t.get("joint_pass"))
    thirds_ok = third_pass_n / 3.0 >= SEAL_THIRD_FRAC_MIN - 1e-12
    core_ok = bool(seg_alt.get("joint_pass") and seg_oos.get("joint_pass") and thirds_ok)
    disc = segment_joint(
        discovery,
        combo=combo,
        e5=e5,
        mdd_hard=mdd_hard,
        seed_fn=seed_fn,
        tag="discovery_fresh",
        kind="discovery_rerun",
        sealed_flag=False,
    )
    return {
        "calendar_core_ok": core_ok,
        "alt_seed_pass": bool(seg_alt.get("joint_pass")),
        "oos_window_pass": bool(seg_oos.get("joint_pass")),
        "thirds_pass_n": third_pass_n,
        "thirds_ok": thirds_ok,
        "discovery_joint": bool(disc.get("joint_pass")),
        "discovery_c15_p50": float(disc["cost_x1p5"]["final_p50"]),
        "discovery_gap": float(SIX_DIGIT - disc["cost_x1p5"]["final_p50"]),
    }


def line_daily_er(
    row: Dict[str, Any],
    proxy_lines: Dict[str, Dict[str, Any]],
    *,
    use_is_cap: bool = False,
) -> float:
    """Convert per-trade E_R → daily E_R via published trades_per_day (honest scale)."""
    sym = str(row.get("symbol") or "")
    pl = proxy_lines.get(sym) or {}
    tpd = float(pl.get("trades_per_day_oos") or pl.get("trades_per_day_is") or 0.4)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    e = min(e_is, e_oos) if use_is_cap else e_oos
    return float(e) * tpd


def build_portfolio_books(
    e5: float,
    edges: Dict[str, Any],
    locked_stable: List[Dict[str, Any]],
    new_stable: List[Dict[str, Any]],
    oil_stable: List[Dict[str, Any]],
    proxy_lines: Dict[str, Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Portfolio layer that refuses oil OOS-premium dominance (daily-scale combos)."""
    books: List[Dict[str, Any]] = []

    # Control: full oil OOS tilt (expect IS≪OOS / oil premium — honesty anchor)
    full_combo, full_meta = scheme_combo(e5, edges, oil_scale=1.0)
    books.append(
        {
            "id": "ctrl_full_oil_oos_tilt",
            "combo": float(full_combo),
            "meta": {**full_meta, "oil_mass": float(full_meta.get("oil_mass") or 0.0)},
            "note": "control: oil OOS tilt (W30 spirit) — expect premium dominance",
            "process_search": False,
        }
    )

    # locked5 only
    books.append(
        {
            "id": "locked5_only",
            "combo": float(e5),
            "meta": {"kind": "locked5_only", "oil_mass": 0.0, "weights": {"locked5": 5.0}},
            "note": "proxy locked5 OOS e5 — no oil",
            "process_search": True,
        }
    )

    # IS-stable locked lines equal on DAILY scale
    if locked_stable:
        dailies = [line_daily_er(r, proxy_lines) for r in locked_stable]
        combo = float(sum(dailies) / max(1, len(dailies)))
        books.append(
            {
                "id": f"locked_is_stable_daily_eq{len(locked_stable)}",
                "combo": combo,
                "meta": {
                    "kind": "locked_is_stable_daily_equal",
                    "oil_mass": 0.0,
                    "n_lines": len(locked_stable),
                    "cells": [r.get("cell_id") for r in locked_stable],
                    "symbols": [r.get("symbol") for r in locked_stable],
                    "daily_ers": dailies,
                    "scale": "per_trade_E_R_x_tpd_oos",
                },
                "note": "daily-eq among IS-stable locked lines (no oil OOS tilt)",
                "process_search": True,
            }
        )
        dailies_cap = [
            line_daily_er(r, proxy_lines, use_is_cap=True) for r in locked_stable
        ]
        books.append(
            {
                "id": f"locked_is_cap_daily_eq{len(locked_stable)}",
                "combo": float(sum(dailies_cap) / max(1, len(dailies_cap))),
                "meta": {
                    "kind": "locked_is_cap_daily_equal",
                    "oil_mass": 0.0,
                    "n_lines": len(locked_stable),
                    "cells": [r.get("cell_id") for r in locked_stable],
                    "daily_ers": dailies_cap,
                    "scale": "min(IS,OOS)_x_tpd",
                },
                "note": "IS-cap daily-eq — refuses OOS premium on stable locked",
                "process_search": True,
            }
        )
        # Diluted 5-slot: stable lines keep mass; unstable slots zero (honest incomplete book)
        all_syms = ["EURUSD", "USTEC", "XAUUSD", "US30", "XAGUSD"]
        stable_map = {r["symbol"]: r for r in locked_stable}
        slot_dailies = []
        for sym in all_syms:
            if sym in stable_map:
                slot_dailies.append(line_daily_er(stable_map[sym], proxy_lines))
            else:
                slot_dailies.append(0.0)
        books.append(
            {
                "id": "locked5_slots_stable_only_daily",
                "combo": float(sum(slot_dailies) / 5.0),
                "meta": {
                    "kind": "locked5_slots_zero_unstable",
                    "oil_mass": 0.0,
                    "slot_dailies": dict(zip(all_syms, slot_dailies)),
                    "n_active": len(locked_stable),
                },
                "note": "5-slot equal with unstable zeroed — no oil fill",
                "process_search": True,
            }
        )

    # Add IS-stable new non-oil edges stacked on locked5 (IS-cap mass; daily-ish via e5 denom)
    for edge in new_stable[:3]:
        no = float(edge["e_r_oos"])
        no_is = float(edge["e_r_is"])
        e_use = min(no_is, no)
        # Map non-oil trade E_R into daily via conservative tpd=0.35 disclose
        daily_no = e_use * 0.35
        w_no = max(0.5, daily_no / max(1e-12, e5))
        combo = weighted_combo([(e5, 5.0), (daily_no, w_no)])
        books.append(
            {
                "id": f"l5_plus_iscap_{str(edge['cell_id'])[:40]}",
                "combo": float(combo),
                "meta": {
                    "kind": "locked5_plus_iscap_nonoil_daily",
                    "oil_mass": 0.0,
                    "nonoil": edge["cell_id"],
                    "weights": {"locked5_total": 5.0, "nonoil_iscap": w_no},
                    "nonoil_daily": daily_no,
                    "tpd_assumed": 0.35,
                },
                "note": "locked5 + IS-capped non-oil daily (no oil slot)",
                "process_search": True,
            }
        )

    # Oil only if IS-stable (expected empty); IS-cap weight on daily proxy
    for oil in oil_stable[:2]:
        o_is = float(oil["e_r_is"])
        o_oos = float(oil["e_r_oos"])
        e_use = min(o_is, o_oos)
        daily_o = e_use * 0.35
        w = max(0.5, daily_o / max(1e-12, e5))
        combo = weighted_combo([(e5, 5.0), (daily_o, w)])
        books.append(
            {
                "id": f"l5_plus_isstable_oil_{str(oil['cell_id'])[:32]}",
                "combo": float(combo),
                "meta": {
                    "kind": "locked5_plus_isstable_oil_iscap",
                    "oil_mass": w,
                    "oil_cell": oil["cell_id"],
                    "weights": {"locked5_total": 5.0, "oil_iscap": w},
                },
                "note": "oil admitted only under IS-stable; mass from IS-cap daily",
                "process_search": True,
            }
        )

    # Half-tilt oil control (still OOS) for distance honesty
    half_combo, half_meta = scheme_combo(e5, edges, half_tilt=True)
    books.append(
        {
            "id": "ctrl_half_oil_oos_tilt",
            "combo": float(half_combo),
            "meta": {
                **half_meta,
                "oil_mass": float(half_meta.get("oil_mass") or 0.0),
            },
            "note": "half oil OOS tilt control",
            "process_search": False,
        }
    )
    return books


def process_micro_search(
    daily_r: np.ndarray,
    *,
    combo: float,
    e5: float,
    mdd_hard: float,
    seed_base: int,
    book_id: str,
) -> List[Dict[str, Any]]:
    """Small discrete process grid around frozen pack — hard-stop aware."""
    degs = [0.30, 0.33, 0.36]
    taps = [0.28, 0.30, 0.32]
    floors = [0.26, 0.28, 0.30]
    scales = [0.80, 0.87, 0.92]
    out: List[Dict[str, Any]] = []
    i = 0
    for deg in degs:
        for tap in taps:
            for floor in floors:
                for scale in scales:
                    i += 1
                    base = run_pack(
                        daily_r,
                        combo_e_r=combo,
                        e5=e5,
                        mdd_hard=mdd_hard,
                        seed=seed_base + i,
                        deg=deg,
                        tap=tap,
                        floor=floor,
                        base_risk=PACK_RISK,
                        max_scale=scale,
                        vol_shrink=PACK_VS,
                    )
                    c15 = run_pack(
                        daily_r,
                        combo_e_r=haircut_combo(combo, COST_PRIMARY),
                        e5=e5,
                        mdd_hard=mdd_hard,
                        seed=seed_base + 5000 + i,
                        deg=deg,
                        tap=tap,
                        floor=floor,
                        base_risk=PACK_RISK,
                        max_scale=scale,
                        vol_shrink=PACK_VS,
                    )
                    joint = bool(
                        base["hard_ok"]
                        and base["beats_w27"]
                        and base["p50_ge_100k"]
                        and c15["hard_ok"]
                        and c15["beats_w27"]
                        and c15["p50_ge_100k"]
                    )
                    out.append(
                        {
                            "id": f"{book_id}__DEG{deg:.2f}_TAP{tap:.2f}_FL{floor:.2f}_S{scale:.2f}".replace(
                                ".", "p"
                            ),
                            "parent_book": book_id,
                            "deg": deg,
                            "tap": tap,
                            "floor": floor,
                            "scale": scale,
                            "combo_e_r": float(combo),
                            "baseline": base,
                            "cost_x1p5": c15,
                            "joint_pass": joint,
                            "gap_c15": float(SIX_DIGIT - c15["final_p50"]),
                        }
                    )
    return out


# Locked-five ACTIVE_CANDIDATES ids (wave16 CHAMPION_LINES only covers EUR/USTEC/XAU).
LOCKED5_HIDS = {
    "EURUSD": None,  # prefer run_champion_line
    "USTEC": None,
    "XAUUSD": None,
    "US30": "H-IDX-US30-FAILFADE-FRANK-LONG-N12-N14-SHORT-K0-ATRSTOP-20261208-DRAFT",
    "XAGUSD": "H-MET-XAGUSD-FAILFADE-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5-20261209-DRAFT",
}


def run_champion_screen(w19, mb, eur_atr: float) -> List[Dict[str, Any]]:
    rows = []
    champ_syms = set()
    try:
        import a6research.wave16_champ_combo_v1 as w16

        champ_syms = {r["symbol_key"] for r in w16.CHAMPION_LINES}
    except Exception:
        champ_syms = {"EURUSD", "USTEC", "XAUUSD"}

    for sym in ["EURUSD", "USTEC", "XAUUSD", "US30", "XAGUSD"]:
        try:
            cache = resolve_cache(sym)
            bars, meta = mb.get_bars(
                sym,
                cache_dir=cache,
                prefer_cache=True,
                force_fetch=False,
                count=BAR_COUNT,
                timeframe="M5",
                chunked=True,
            )
            meta_sha = getattr(meta, "bars_sha256", None)
            cell = None
            method = "champion_line"
            if sym in champ_syms:
                lr = w19.run_champion_line(
                    bars, symbol_key=sym, eur_atr_med=eur_atr, cost_stress_mult=1.5
                )
                e_is = float(lr.e_r_is)
                e_oos = float(lr.e_r_oos)
                n_is = int(lr.n_is)
                n_oos = int(lr.n_oos)
                if isinstance(lr.verdict, dict):
                    cell = lr.verdict.get("wave15_cell_id")
            else:
                hid = LOCKED5_HIDS.get(sym)
                if not hid or hid not in w19.ACTIVE_CANDIDATES:
                    raise KeyError(f"no ACTIVE_CANDIDATES hid for {sym}")
                method = "active_candidate_simple_wf"
                res = w19.run_simple_wf(
                    bars,
                    hypothesis_id=hid,
                    eur_atr_med=eur_atr,
                    cost_stress_mult=1.5,
                )
                e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
                e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
                n_is = int(res.is_fold.n_trades)
                n_oos = int(res.oos_fold.n_trades)
                cell = (w19.ACTIVE_CANDIDATES.get(hid) or {}).get("cell_id") or hid
            gate = is_stable_gate(e_is, e_oos, n_is)
            ev = {
                "kind": "LOCKED5_TRUE_BAR_RETEST",
                "method": method,
                "symbol": sym,
                "cell_id": cell,
                "n_is": n_is,
                "n_oos": n_oos,
                "e_r_is": e_is,
                "e_r_oos": e_oos,
                "is_stable": gate,
                "bars_sha256": meta_sha,
                "cache_dir": str(cache),
                "ENABLE": False,
                "AllowSend": False,
                "wave": 33,
            }
            ev_path = LINES_DIR / f"champ_{sym}_evidence.json"
            ev_sha = write_json(ev_path, ev)
            rows.append(
                {
                    "symbol": sym,
                    "cell_id": cell,
                    "family": "locked5_champion",
                    "n_is": n_is,
                    "n_oos": n_oos,
                    "e_r_is": e_is,
                    "e_r_oos": e_oos,
                    "is_stable_pass": gate["pass"],
                    "is_ratio": gate["is_ratio"],
                    "oos_keep": gate["oos_keep"],
                    "fail_reasons": gate["fail_reasons"],
                    "evidence_path": str(ev_path),
                    "evidence_sha256": ev_sha,
                    "bars_sha256": meta_sha,
                    "source": "wave33_champion_true_bar",
                    "method": method,
                    "oil": False,
                }
            )
        except Exception as e:
            rows.append(
                {
                    "symbol": sym,
                    "cell_id": None,
                    "family": "locked5_champion",
                    "n_is": 0,
                    "n_oos": 0,
                    "e_r_is": 0.0,
                    "e_r_oos": 0.0,
                    "is_stable_pass": False,
                    "fail_reasons": [f"{type(e).__name__}: {e}"],
                    "source": "wave33_champion_true_bar",
                    "oil": False,
                    "traceback": traceback.format_exc()[-1200:],
                }
            )
    return rows


def run_book_wf(w19, mb, book: Dict[str, Any], hid: str, eur_atr: float) -> Dict[str, Any]:
    sym = book["symbol"]
    try:
        cache = resolve_cache(sym, book.get("prefer_cache") or "auto")
        try:
            bars, meta = mb.get_bars(
                sym,
                cache_dir=cache,
                prefer_cache=True,
                force_fetch=False,
                count=BAR_COUNT,
                timeframe="M5",
                chunked=True,
            )
        except Exception:
            bars, meta = mb.get_bars(
                sym,
                cache_dir=BARS_DIR,
                prefer_cache=False,
                force_fetch=True,
                count=BAR_COUNT,
                timeframe="M5",
                chunked=True,
            )
            cache = BARS_DIR
        meta_sha = getattr(meta, "bars_sha256", None)
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=1.5,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        coarse_old = bool(
            n_is >= HARD_N_IS
            and e_is > 0.0
            and e_oos > 0.0
            and ver.get("metric_pass_is100_both_pos")
        )
        evidence = {
            "hypothesis_id": hid,
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable": gate,
            "coarse_old_pass": coarse_old,
            "bars_n": int(len(bars)),
            "bars_sha256": meta_sha,
            "cache_dir": str(cache),
            "cost_stress_mult": 1.5,
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "kind": "COARSE_WF_IS_STABLE_GATE_NOT_SEALED",
            "wave": 33,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "is_stable_pass": gate["pass"],
            "coarse_old_pass": coarse_old,
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "bars_sha256": meta_sha,
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "hypothesis": book["hypothesis"],
            "oil": False,
            "source": "wave33_true_bar_wf",
        }
    except Exception as e:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "is_stable_pass": False,
            "coarse_old_pass": False,
            "fail_reasons": [f"{type(e).__name__}: {e}"],
            "hypothesis": book["hypothesis"],
            "oil": False,
            "source": "wave33_true_bar_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)
    BARS_DIR.mkdir(parents=True, exist_ok=True)

    if not UPSTREAM_SCAN.is_file():
        raise SystemExit(f"missing upstream scan: {UPSTREAM_SCAN}")

    cost_meta = install_a6cost()
    write_json(COST_PROBE_PATH, {"tag": "WAVE33_COST_OVERLAY", **cost_meta})

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_wave25_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_cache = resolve_cache("EURUSD", "wave19")
    ebars, _ = mb.get_bars(
        "EURUSD",
        cache_dir=eur_cache,
        prefer_cache=True,
        count=BAR_COUNT,
        timeframe="M5",
    )
    eur_atr = float(w19.atr_median(ebars))

    # --- A) Published edge screen (true-bar sourced evidence) ---
    scan = json.loads(UPSTREAM_SCAN.read_text(encoding="utf-8"))
    proxy = scan["proxy"]
    published_locked = []
    for line in proxy.get("lines") or []:
        published_locked.append(
            screen_edge(
                {
                    "symbol": line["symbol"],
                    "cell_id": line["cell_id"],
                    "family": "locked5_published",
                    "e_r_is": line.get("e_r_is"),
                    "e_r_oos": line.get("e_r_oos"),
                    "n_is": line.get("n_is"),
                },
                source="proxy_locked5_published",
            )
        )

    edges = extract_measured_edges()
    oil_published = []
    for key in ("usoil_failfade", "usoil_ts96", "best_meanrev"):
        ed = edges.get(key)
        if not ed:
            continue
        oil_published.append(
            screen_edge(
                {
                    "symbol": "USOIL",
                    "cell_id": ed.get("cell_id"),
                    "family": ed.get("family"),
                    "e_r_is": ed.get("e_r_is"),
                    "e_r_oos": ed.get("e_r_oos"),
                    "n_is": ed.get("n_is"),
                    "evidence_sha256": ed.get("evidence_sha256"),
                },
                source=f"measured_{key}",
            )
        )
    for p in edges.get("meanrev_passers") or []:
        if p.get("cell_id") == (edges.get("best_meanrev") or {}).get("cell_id"):
            continue
        oil_published.append(
            screen_edge(
                {
                    "symbol": "USOIL",
                    "cell_id": p.get("cell_id"),
                    "family": p.get("family"),
                    "e_r_is": p.get("e_r_is"),
                    "e_r_oos": p.get("e_r_oos"),
                    "n_is": p.get("n_is"),
                    "evidence_sha256": p.get("evidence_sha256"),
                },
                source="measured_meanrev_extra",
            )
        )

    w32_passers = []
    for blob in (load_json(W32_WF), load_json(W32_SECOND)):
        for p in (blob.get("passers") or []) + (blob.get("new_passers") or []):
            w32_passers.append(
                screen_edge(
                    {
                        "symbol": p.get("symbol"),
                        "cell_id": p.get("cell_id"),
                        "family": p.get("family"),
                        "e_r_is": p.get("e_r_is"),
                        "e_r_oos": p.get("e_r_oos"),
                        "n_is": p.get("n_is"),
                        "evidence_sha256": p.get("evidence_sha256"),
                    },
                    source="wave32_passer_rescreen",
                )
            )

    # --- B) True-bar locked5 champion retest ---
    print("WAVE33 champion retest…", flush=True)
    champ_rows = run_champion_screen(w19, mb, eur_atr)

    # --- C) True-bar discrete IS-stable WF books ---
    print(f"WAVE33 WF books n={len(BOOKS)}…", flush=True)
    hid_map = {}
    for book in BOOKS:
        hid = f"H-W33-{book['cell_id']}-20261209-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "WAVE33_IS_STABLE",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"wave33: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        hid_map[book["cell_id"]] = hid

    wf_rows: List[Dict[str, Any]] = []
    for i, book in enumerate(BOOKS):
        print(f"  [{i+1}/{len(BOOKS)}] {book['cell_id']}", flush=True)
        wf_rows.append(
            run_book_wf(w19, mb, book, hid_map[book["cell_id"]], eur_atr)
        )

    champ_stable = [r for r in champ_rows if r.get("is_stable_pass")]
    wf_stable = [r for r in wf_rows if r.get("is_stable_pass")]
    oil_stable = [r for r in oil_published if r.get("is_stable_pass")]
    published_stable = [r for r in published_locked if r.get("is_stable_pass")]
    w32_stable = [r for r in w32_passers if r.get("is_stable_pass")]

    # Prefer true-bar champion stable; fall back to published stable screen
    locked_stable = champ_stable if champ_stable else published_stable
    new_stable = [r for r in wf_stable if r["symbol"] not in ("USOIL",)]

    # --- D) Portfolio + joint stress + seal ---
    e5 = float(proxy["e_r_combo_daily_oos"])
    e5_is = float(proxy.get("e_r_combo_daily_is") or e5)
    mdd_hard = float(EXPLOSIVE["mdd_hard"])
    daily_r = moment_matched_daily_r(proxy, seed=RNG_SEED)
    gport = gport_spirit_locked5(proxy)

    proxy_lines = {str(L["symbol"]): L for L in (proxy.get("lines") or [])}
    books = build_portfolio_books(
        e5, edges, locked_stable, new_stable, oil_stable, proxy_lines
    )
    fold_rows: List[Dict[str, Any]] = []
    best_row: Optional[Dict[str, Any]] = None
    micro_best: Optional[Dict[str, Any]] = None
    micro_rows_all: List[Dict[str, Any]] = []

    def _rank_key(r: Dict[str, Any]) -> Tuple:
        return (
            1 if r.get("both_gates_pass") else 0,
            1 if r.get("both_clear_improve_or_pass") else 0,
            1 if r.get("stress_joint_pass") else 0,
            1 if r.get("seal_core_pass") else 0,
            1 if r.get("stress", {}).get("baseline", {}).get("hard_ok") else 0,
            1 if r.get("stress", {}).get("cost_x1p5", {}).get("hard_ok") else 0,
            -float(r.get("oil_mass") or 0.0),
            float(r.get("stress", {}).get("cost_x1p5", {}).get("final_p50") or 0.0),
        )

    print(f"WAVE33 portfolio books n={len(books)}…", flush=True)
    for bi, b in enumerate(books):
        stress = eval_pack_pair(
            daily_r,
            combo=float(b["combo"]),
            e5=e5,
            mdd_hard=mdd_hard,
            seed_base=RNG_SEED + 50 + 13 * bi,
        )
        seal = calendar_core(
            proxy,
            combo=float(b["combo"]),
            e5=e5,
            mdd_hard=mdd_hard,
            seed0=RNG_SEED + 700 + 29 * bi,
        )
        oil_mass = float((b.get("meta") or {}).get("oil_mass") or 0.0)
        c15 = float(stress["cost_x1p5"]["final_p50"])
        dual_hard = bool(
            stress["baseline"]["hard_ok"] and stress["cost_x1p5"]["hard_ok"]
        )
        stress_improved = bool(
            stress["joint_pass"]
            or (dual_hard and c15 > max(W31_NEAREST_C15, W32_BEST_C15) + 500)
        )
        seal_improved = bool(
            seal["calendar_core_ok"]
            or (
                (seal["alt_seed_pass"] or seal["oos_window_pass"])
                and not W31_CALENDAR_CORE
                and not W32_CALENDAR_CORE
                and seal["discovery_c15_p50"] > W31_NEAREST_C15
            )
        )
        both_pass = bool(stress["joint_pass"] and seal["calendar_core_ok"])
        both_clear = bool(both_pass or (stress_improved and seal_improved and dual_hard))
        row = {
            "id": b["id"],
            "note": b.get("note"),
            "combo_e_r": float(b["combo"]),
            "combo_meta": b.get("meta"),
            "oil_mass": oil_mass,
            "stress": stress,
            "seal": {
                "calendar_core_ok": seal["calendar_core_ok"],
                "alt_seed_pass": seal["alt_seed_pass"],
                "oos_window_pass": seal["oos_window_pass"],
                "thirds_pass_n": seal["thirds_pass_n"],
                "thirds_ok": seal["thirds_ok"],
                "discovery_joint": seal["discovery_joint"],
                "discovery_c15_p50": seal["discovery_c15_p50"],
                "discovery_gap": seal["discovery_gap"],
            },
            "stress_joint_pass": stress["joint_pass"],
            "seal_core_pass": seal["calendar_core_ok"],
            "stress_improved_vs_w31w32": stress_improved,
            "seal_improved_vs_w31w32": seal_improved,
            "both_gates_pass": both_pass,
            "both_clear_improve_or_pass": both_clear,
            "claim_eligible": both_pass,
            "process_layer": "frozen_w30",
        }
        fold_rows.append(row)
        if best_row is None or _rank_key(row) > _rank_key(best_row):
            best_row = row

        # Process micro-search on non-control IS-stable books
        if b.get("process_search") and oil_mass <= 7.0 + 1e-9:
            print(f"  micro-search {b['id']}…", flush=True)
            micros = process_micro_search(
                daily_r,
                combo=float(b["combo"]),
                e5=e5,
                mdd_hard=mdd_hard,
                seed_base=RNG_SEED + 9000 + 100 * bi,
                book_id=b["id"],
            )
            # Keep hard-ok frontier + joint if any
            hard_ok = [
                m
                for m in micros
                if m["baseline"]["hard_ok"] and m["cost_x1p5"]["hard_ok"]
            ]
            joint_ok = [m for m in micros if m["joint_pass"]]
            pick_pool = joint_ok or hard_ok or micros
            pick = max(
                pick_pool,
                key=lambda m: (
                    1 if m["joint_pass"] else 0,
                    1 if m["baseline"]["hard_ok"] and m["cost_x1p5"]["hard_ok"] else 0,
                    float(m["cost_x1p5"]["final_p50"]),
                ),
            )
            # Seal only the picked micro pack (cost)
            seal_m = calendar_core(
                proxy,
                combo=float(b["combo"]),
                e5=e5,
                mdd_hard=mdd_hard,
                seed0=RNG_SEED + 12000 + 37 * bi,
            )
            # Re-eval seal is process-invariant on combo; still record
            # For honesty: re-run seal uses frozen process in calendar_core —
            # disclose that micro process is stress-only unless joint+seal on frozen.
            both_m = bool(pick["joint_pass"] and seal_m["calendar_core_ok"])
            mrow = {
                "id": pick["id"],
                "note": f"process micro on {b['id']}",
                "combo_e_r": float(b["combo"]),
                "combo_meta": {
                    **(b.get("meta") or {}),
                    "deg": pick["deg"],
                    "tap": pick["tap"],
                    "floor": pick["floor"],
                    "scale": pick["scale"],
                },
                "oil_mass": oil_mass,
                "stress": {
                    "combo_e_r": float(b["combo"]),
                    "baseline": pick["baseline"],
                    "cost_x1p5": pick["cost_x1p5"],
                    "joint_pass": pick["joint_pass"],
                    "gap_c15": pick["gap_c15"],
                },
                "seal": {
                    "calendar_core_ok": seal_m["calendar_core_ok"],
                    "alt_seed_pass": seal_m["alt_seed_pass"],
                    "oos_window_pass": seal_m["oos_window_pass"],
                    "thirds_pass_n": seal_m["thirds_pass_n"],
                    "thirds_ok": seal_m["thirds_ok"],
                    "discovery_joint": seal_m["discovery_joint"],
                    "discovery_c15_p50": seal_m["discovery_c15_p50"],
                    "discovery_gap": seal_m["discovery_gap"],
                    "note": "calendar_core uses frozen W30 process; micro DEG/TAP/FL/S is stress-layer only",
                },
                "stress_joint_pass": pick["joint_pass"],
                "seal_core_pass": seal_m["calendar_core_ok"],
                "stress_improved_vs_w31w32": bool(
                    pick["joint_pass"]
                    or (
                        pick["baseline"]["hard_ok"]
                        and pick["cost_x1p5"]["hard_ok"]
                        and float(pick["cost_x1p5"]["final_p50"])
                        > max(W31_NEAREST_C15, W32_BEST_C15) + 500
                    )
                ),
                "seal_improved_vs_w31w32": bool(
                    seal_m["calendar_core_ok"]
                    or (
                        (seal_m["alt_seed_pass"] or seal_m["oos_window_pass"])
                        and seal_m["discovery_c15_p50"] > W31_NEAREST_C15
                    )
                ),
                "both_gates_pass": both_m,
                "both_clear_improve_or_pass": both_m,
                "claim_eligible": both_m,
                "process_layer": "micro_search",
                "micro_n": len(micros),
                "micro_joint_n": len(joint_ok),
                "micro_hard_ok_n": len(hard_ok),
            }
            fold_rows.append(mrow)
            micro_rows_all.append(
                {
                    "parent": b["id"],
                    "picked": pick,
                    "n_micros": len(micros),
                    "n_joint": len(joint_ok),
                    "n_hard_ok": len(hard_ok),
                }
            )
            if best_row is None or _rank_key(mrow) > _rank_key(best_row):
                best_row = mrow
            if micro_best is None or _rank_key(mrow) > _rank_key(micro_best):
                micro_best = mrow

    n_joint = sum(1 for r in fold_rows if r["stress_joint_pass"])
    n_seal = sum(1 for r in fold_rows if r["seal_core_pass"])
    n_both = sum(1 for r in fold_rows if r["both_gates_pass"])
    n_clear = sum(1 for r in fold_rows if r["both_clear_improve_or_pass"])

    # success_claim: BOTH gates must pass (clear improve alone insufficient without pass)
    success_claim = bool(n_both > 0)
    if n_both > 0:
        status = "IS_STABLE_STRESS_SEAL_PASS"
    elif n_clear > 0 and (n_joint > 0 or n_seal > 0):
        status = "IS_STABLE_PARTIAL_GATE"
    elif new_stable or champ_stable:
        status = "IS_STABLE_LINES_FOLD_FAIL"
    elif any(r.get("coarse_old_pass") for r in wf_rows):
        status = "IS_STABLE_GATE_REJECTS_OLD_PASSERS"
    else:
        status = "IS_STABLE_ABSENT_OR_FAIL"

    best_c15 = (
        float(best_row["stress"]["cost_x1p5"]["final_p50"]) if best_row else None
    )
    best_gap = float(best_row["stress"]["gap_c15"]) if best_row else None
    distance_zh = (
        f"IS穩態閘：刊出鎖定穩態{len(published_stable)}／5；真bar冠軍穩態{len(champ_stable)}／5；"
        f"新WF穩態{len(wf_stable)}／{len(wf_rows)}；油穩態{len(oil_stable)}；W32複篩穩態{len(w32_stable)}。"
        f"摺入聯合={n_joint} 密封={n_seal} 雙過={n_both}；"
        f"最佳×1.5≈{(best_c15 or 0):.0f}（距100k≈{(best_gap or 0):.0f}；"
        f"對照W31≈{W31_NEAREST_C15:.0f}／W32≈{W32_BEST_C15:.0f}）。"
        + (
            "兩閘同時過 → success_claim。"
            if success_claim
            else "兩閘未同時過 → success_claim=false；唔報十萬已成。"
        )
    )

    sealed_joint = bool(best_row and best_row["both_gates_pass"])
    upgrade = bool(success_claim and sealed_joint)

    summary = {
        "tag": "WAVE33_IS_STABLE_SUMMARY",
        "claim_id": "WAVE33-IS-STABLE-V1",
        "ts_hk": now_hk(),
        "tz": HK_NOTE,
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "demo_two_week_continues": True,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_joint,
        "six_digit_claim": bool(upgrade),
        "upgrade_shiwan_claim": bool(upgrade),
        "n_paths_note": N_PATHS_NOTE,
        "gate_definition": {
            "hard_n_is": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
            "reject": ["IS≪OOS luck", "knife IS", "severe OOS decay"],
        },
        "screens": {
            "published_locked": published_locked,
            "published_locked_stable_n": len(published_stable),
            "oil_published": oil_published,
            "oil_stable_n": len(oil_stable),
            "w32_passers_rescreen": w32_passers,
            "w32_stable_n": len(w32_stable),
            "champion_true_bar": champ_rows,
            "champion_stable_n": len(champ_stable),
            "wf_rows": wf_rows,
            "wf_stable_n": len(wf_stable),
            "wf_coarse_old_pass_n": sum(1 for r in wf_rows if r.get("coarse_old_pass")),
        },
        "portfolio": {
            "n_books": len(fold_rows),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both_gates": n_both,
            "n_clear_improve": n_clear,
            "best": best_row,
            "micro_best": micro_best,
            "micro_summaries": micro_rows_all,
            "rows": fold_rows,
        },
        "gport_spirit_locked5": gport,
        "anchors": {
            "w31_nearest_c15": W31_NEAREST_C15,
            "w31_gap": W31_NEAREST_GAP,
            "w32_best_c15": W32_BEST_C15,
            "w31_calendar_core": W31_CALENDAR_CORE,
            "w32_calendar_core": W32_CALENDAR_CORE,
        },
        "cost_overlay": cost_meta,
        "headline": {
            "status": status,
            "success_claim": success_claim,
            "published_locked_stable": len(published_stable),
            "champion_stable": len(champ_stable),
            "wf_stable": len(wf_stable),
            "oil_stable": len(oil_stable),
            "w32_rescreen_stable": len(w32_stable),
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "best_id": best_row["id"] if best_row else None,
            "best_c15_p50": best_c15,
            "best_gap": best_gap,
            "best_oil_mass": best_row.get("oil_mass") if best_row else None,
            "distance_summary_zh": distance_zh,
        },
        "gates": {
            "is_stable_line_any": bool(locked_stable or new_stable),
            "oil_oos_premium_avoided": all(
                float(r.get("oil_mass") or 0) <= 7.0
                or r["id"].startswith("ctrl_")
                for r in fold_rows
            ),
            "stress_joint_any": n_joint > 0,
            "seal_core_any": n_seal > 0,
            "both_any": n_both > 0,
            "gport_spirit_pass": bool(gport.get("pass")),
            "success_claim": success_claim,
            "upgrade_shiwan_claim": bool(upgrade),
        },
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "prod_mdd_8pct_unchanged": True,
            "expectation_ne_guarantee": True,
            "no_shiwan_without_stress_and_seal": True,
        },
        "e5_oos": e5,
        "e5_is": e5_is,
        "rng_seed": RNG_SEED,
    }

    handoff = {
        "handoff_id": "WAVE33-IS-STABLE-DESKTOP",
        "ts_hk": summary["ts_hk"],
        "RESEARCH_ONLY": True,
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "status": status,
        "success_claim": success_claim,
        "sealed_success_claim": sealed_joint,
        "six_digit_claim": bool(upgrade),
        "upgrade_shiwan_claim": bool(upgrade),
        "gaps": {
            "best_c15": best_c15,
            "best_gap": best_gap,
            "w31_nearest_c15": W31_NEAREST_C15,
            "w32_best_c15": W32_BEST_C15,
            "n_stress_joint": n_joint,
            "n_seal_core": n_seal,
            "n_both": n_both,
            "distance_summary_zh": distance_zh,
        },
        "gates": summary["gates"],
        "best": best_row,
        "stable_lines": {
            "champion": [
                {k: r[k] for k in ("symbol", "cell_id", "e_r_is", "e_r_oos", "n_is", "is_ratio", "oos_keep") if k in r}
                for r in champ_stable
            ],
            "wf": [
                {k: r[k] for k in ("symbol", "cell_id", "e_r_is", "e_r_oos", "n_is", "is_ratio", "oos_keep") if k in r}
                for r in wf_stable
            ],
            "oil": oil_stable,
            "w32_rescreen": w32_stable,
        },
    }

    cal = {
        "tag": "WAVE33_IS_STABLE_CALIBRATION",
        "ts_hk": summary["ts_hk"],
        "gate_definition": summary["gate_definition"],
        "pack_process": {
            "deg": PACK_DEG,
            "tap": PACK_TAP,
            "floor": PACK_FLOOR,
            "risk": PACK_RISK,
            "scale": PACK_SCALE,
            "vol_shrink": PACK_VS,
        },
        "published_locked": published_locked,
        "oil_published": oil_published,
        "w32_rescreen": w32_passers,
        "champion": champ_rows,
        "wf": wf_rows,
        "portfolio_rows": fold_rows,
        "micro_summaries": micro_rows_all,
        "cost_overlay": cost_meta,
        "e5_oos": e5,
        "e5_is": e5_is,
        "rng_seed": RNG_SEED,
    }

    cal_path = OUT_DIR / "wave33_is_stable_calibration.json"
    sum_path = OUT_DIR / "wave33_is_stable_summary.json"
    hand_path = OUT_DIR / "wave33_is_stable_handoff.json"
    idx_path = OUT_DIR / "wave33_is_stable_index.json"

    write_json(cal_path, cal)
    write_json(sum_path, summary)
    write_json(hand_path, handoff)
    write_json(
        idx_path,
        {
            "tag": "WAVE33_IS_STABLE_INDEX",
            "ts_hk": summary["ts_hk"],
            "files": {
                "calibration": str(cal_path),
                "summary": str(sum_path),
                "handoff": str(hand_path),
                "cost_overlay": str(COST_PROBE_PATH),
            },
            "sha256": {
                "calibration": sha256_file(cal_path),
                "summary": sha256_file(sum_path),
                "handoff": sha256_file(hand_path),
            },
            "status": status,
            "success_claim": success_claim,
            "ENABLE": False,
        },
    )

    print(
        f"WAVE33 status={status} champ_stable={len(champ_stable)} "
        f"wf_stable={len(wf_stable)} oil_stable={len(oil_stable)} "
        f"joint={n_joint} seal={n_seal} both={n_both} "
        f"success_claim={success_claim} ENABLE=false",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
