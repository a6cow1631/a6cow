"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → ~1.9×/3y; need ~0.61–0.70%/day (~7–8× edge lift)
  - Exhausted / paused / below through CISD/RB/…; SMT PASS_BELOW; … VWAP/POC/VAH-VAL/HVN-LVN/IB/SP/halfback 0/24 EXHAUSTED
  - Opening-gap family (overnight/NWOG/NDOG/NMOG/NYOG) sample wall → OPENING_GAP_PAUSE
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - No more calendar-seasonality / session-range-break / bar-pattern / meanrev-stat / MQ /
    BO-retest / FBF / LSR / FVG-fill / OB / breaker / displacement / mss-bos / choch /
    eqh-eql / inducement / IFVG / BPR / PB / RB / CISD / SMT / Judas / SilverBullet /
    OTE / NWOG / TurtleSoup / PowerOfThree / LiquidityVoid / VolumeImbalance /
    UnfinishedAuction / PoorHighLow / CE / PD / BISI / MMXM / IPDA / NDOG / NMOG / NYOG /
    opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location / body-dominance / wick-asymmetry / open-location / signed-body variants

Declared before results (no post-hoc expand / no gate relax):
  Family: quarter-open-liquidity-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  TF: H1 (TS=48; RT=48; QolMin=1; QuietLook=24; FadeMax=6; QolBars=8; LiqHi=0.60; ImpHi=0.75; ImpFail=0.15; ExtImp=0.25; mode∈{QolFail,QolClear,QolBoth})
       H4 (TS=18; RT=18; QolMin=1; QuietLook=12; FadeMax=3; QolBars=2; same LiqHi/Fail/Ext; same modes)
  Setup: UTC calendar quarter start → first QOL_BARS; liq_x=(H−L)/ATR/quiet_med≥LiqHi ∧ |imp=(C−qol_open)/ATR|≥ImpHi ×QolMin → CLEAR/FAIL
         (≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix; ≠ asia-london; ≠ rollover; ≠ event; ≠ overlap; ≠ session-range; ≠ ORB; ≠ HCW; ≠ bar OHLC)
         ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ value-area-migration; ≠ ledge-reclaim; ≠ one-time-framing; ≠ spike-day; ≠ initiative-responsive; ≠ double-distribution; ≠ trend-day; ≠ normal-variation; ≠ normal-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ opening-gap; ≠ session-range; ≠ IPDA / MMXM / …
  Success: ≥1 IS-stable passer under cost×1.5; then measure day-rate proxy gap to 0.61%/day
  Declared cells: 4 symbols × 6 TF-mode = 24
"""
from __future__ import annotations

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

from a6research.wave23_er_push_v1 import (  # type: ignore  # noqa: E402
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    HARD_N_IS,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    install_a6cost,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.quarter_open_liquidity_htf_strats_v1 import (  # type: ignore  # noqa: E402
    EXT_IMP,
    LIQ_HI,
    IMP_HI,
    IMP_FAIL,
    QUIET_LOOK_H1,
    QUIET_LOOK_H4,
    QOL_MIN_H1,
    QOL_MIN_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    QOL_HOURS_H1,
    QUIET_HOURS_H1,
    QOL_HOURS_H4,
    QUIET_HOURS_H4,
    QOL_BARS_H1,
    QOL_BARS_H4,
    QUARTER_BOUNDARY_SENTINEL,
    MODE_NAMES,
    assert_quarter_open_liquidity_htf_geometry,
    register_quarter_open_liquidity_htf_runners,
)
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402

HK_NOTE = "Asia/Hong_Kong"
COST_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
FAMILY = "quarter-open-liquidity-htf"
RISK_FRAC_PROXY = 0.01  # disclosed 1% risk/trade → equity day-rate proxy only
TARGET_DAILY_100X = 0.006110
TARGET_DAILY_200X = 0.007033
W33_DAILY = 0.000846
# After SMT PASS_BELOW + CISD/RB/… exhausted + pauses + PASS_BELOW FVG/IFVG.
# Next shortest non-paused / non-exhausted if this also fails / below:
NEXT_FAMILY = "xasset-basis-proxy-htf"
NEXT_FAMILY_IF_PASS_BELOW = "xasset-basis-proxy-htf"
# Prior holding-cost-wall PASS_BELOW; range-return… BAR_OHLC_GEOM_PAUSE; SESSION_RANGE_PAUSE.
# THIS FAMILY = quarter-open-liquidity liq_x=(H−L)/ATR / quiet_med × |imp|≥IMP_HI on first QOL_BARS of UTC quarter → CLEAR/FAIL — ≠ OPENING_GAP/NMOG; ≠ CALENDAR_PAUSE; ≠ month-open; ≠ week-open; ≠ london-fix/asia-london/rollover/event/session-overlap/session-range/ORB/HCW/bar OHLC.
CALENDAR_PAUSED = True
SESSION_RANGE_PAUSED = True
BAR_PATTERN_PAUSED = True
MEANREV_STAT_PAUSED = True
MQ_EXHAUSTED = True
BO_RETEST_EXHAUSTED = True
FAILED_BO_FADE_EXHAUSTED = True
LSR_EXHAUSTED = True
FVG_PASS_BELOW = True
OB_EXHAUSTED = True
BREAKER_EXHAUSTED = True
DISPLACEMENT_EXHAUSTED = True
MSS_BOS_EXHAUSTED = True
CHOCH_EXHAUSTED = True
EQH_EQL_EXHAUSTED = True
INDUCEMENT_EXHAUSTED = True
IFVG_PASS_BELOW = True
BPR_EXHAUSTED = True
PB_EXHAUSTED = True
RB_EXHAUSTED = True
CISD_EXHAUSTED = True
SMT_PASS_BELOW = True
JUDAS_EXHAUSTED = True
SILVER_BULLET_EXHAUSTED = True
OTE_EXHAUSTED = True
NWOG_EXHAUSTED = True
TURTLE_SOUP_EXHAUSTED = True
POWER_OF_THREE_EXHAUSTED = True
LIQUIDITY_VOID_EXHAUSTED = True
VOLUME_IMBALANCE_PASS_BELOW = True
UNFINISHED_AUCTION_PASS_BELOW = True
POOR_HIGH_LOW_EXHAUSTED = True
CONSEQUENT_ENCROACHMENT_EXHAUSTED = True
PREMIUM_DISCOUNT_EXHAUSTED = True
BISI_SIBI_EXHAUSTED = True
MMXM_EXHAUSTED = True
IPDA_EXHAUSTED = True
NDOG_EXHAUSTED = True
NMOG_EXHAUSTED = True
NYOG_EXHAUSTED = True
OPENING_GAP_PAUSED = True
VWAP_EXHAUSTED = True
POC_EXHAUSTED = True
VAH_VAL_EXHAUSTED = True
HVN_LVN_EXHAUSTED = True
IB_EXHAUSTED = True
SP_EXHAUSTED = True
HALFBACK_EXHAUSTED = True
EXCESS_PASS_BELOW = True
RANGE_EXTENSION_EXHAUSTED = True
OPEN_DRIVE_EXHAUSTED = True
OPEN_TEST_DRIVE_EXHAUSTED = True
OPEN_REJECTION_REVERSE_EXHAUSTED = True
OPEN_AUCTION_EXHAUSTED = True
NEUTRAL_DAY_EXHAUSTED = True
NORMAL_DAY_EXHAUSTED = True
NORMAL_VARIATION_EXHAUSTED = True
TREND_DAY_EXHAUSTED = True
DOUBLE_DISTRIBUTION_EXHAUSTED = True
SPIKE_DAY_EXHAUSTED = True
MP_DAYTYPE_PAUSED = True
INITIATIVE_RESPONSIVE_EXHAUSTED = True
BUYING_SELLING_TAIL_EXHAUSTED = True
ONE_TIME_FRAMING_PASS_BELOW = True
BALANCE_ROTATION_EXHAUSTED = True
LEDGE_RECLAIM_EXHAUSTED = True
VALUE_AREA_MIGRATION_EXHAUSTED = True
COMPOSITE_PROFILE_EXHAUSTED = True
BRACKETED_AUCTION_PASS_BELOW = True
PROFILE_SHAPE_EXHAUSTED = True
OVERNIGHT_INVENTORY_PASS_BELOW = True
FAILED_AUCTION_EXHAUSTED = True
ACCEPTANCE_REJECTION_PASS_BELOW = True
VOL_COMPRESSION_BREAK_EXHAUSTED = True  # prior quantile-VCB; ≠ this ATR-ratio family
RETURN_AUTOCORR_FADE_EXHAUSTED = True
VOLATILITY_COMPRESSION_EXHAUSTED = True  # ATR-ratio family; ≠ this CLV
PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this overlap-thick-impulse
CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV (C−L)/(H−L); ≠ this range-return
BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this range-return (C−C_prev)/(H−L)
WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this range-return
OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this range-return
SIGNED_BODY_EXHAUSTED = True  # ≠ quarter-open-liquidity
RANGE_RETURN_EXHAUSTED = True  # (C−C_prev)/(H−L); ≠ quarter-open-liquidity
BAR_OHLC_GEOM_PAUSED = True  # single-bar OHLC micro-variants paused
HOLDING_COST_WALL_PASS_BELOW = True  # prior cost-wall; ≠ this Quarter Open liquidity
SESSION_OVERLAP_EXHAUSTED = True  # prior session-overlap 0/24; ≠ this Quarter Open
EVENT_WINDOW_EXHAUSTED = True  # prior event-window 0/24; ≠ this Quarter Open
ROLLOVER_EXHAUSTED = True  # prior rollover 0/24; ≠ this Quarter Open
ASIA_LONDON_HANDOFF_EXHAUSTED = True  # prior asia-london-handoff 0/24; ≠ this Quarter Open
LONDON_FIX_EXHAUSTED = True  # prior london-fix 0/24; ≠ this Quarter Open
WEEK_OPEN_EXHAUSTED = True  # prior week-open 0/24; ≠ this Quarter Open
MONTH_OPEN_EXHAUSTED = True  # prior month-open 0/24; ≠ this Quarter Open

OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_quarter_open_liquidity_htf_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

SYMBOLS_CANDIDATE: List[str] = ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]
OIL_LINKED_FX = ["USDCAD"]

TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "qol_min_bars": QOL_MIN_H1,
        "fade_max_bars": FADE_MAX_H1,
        "quiet_look": QUIET_LOOK_H1,
        "liq_hi": LIQ_HI,
        "imp_hi": IMP_HI,
        "imp_fail": IMP_FAIL,
        "ext_imp": EXT_IMP,
        "qol_bars": QOL_BARS_H1,
        "quarter_boundary_sentinel": QUARTER_BOUNDARY_SENTINEL,
        "quiet_hours": list(QUIET_HOURS_H1),
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "qol_min_bars": QOL_MIN_H4,
        "fade_max_bars": FADE_MAX_H4,
        "quiet_look": QUIET_LOOK_H4,
        "liq_hi": LIQ_HI,
        "imp_hi": IMP_HI,
        "imp_fail": IMP_FAIL,
        "ext_imp": EXT_IMP,
        "qol_bars": QOL_BARS_H4,
        "quarter_boundary_sentinel": QUARTER_BOUNDARY_SENTINEL,
        "quiet_hours": list(QUIET_HOURS_H4),
        "modes": list(MODE_NAMES),
    },
]
_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "qol_min_bars": int(_tf["qol_min_bars"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "quiet_look": int(_tf["quiet_look"]),
                "liq_hi": float(_tf["liq_hi"]),
                "imp_hi": float(_tf["imp_hi"]),
                "imp_fail": float(_tf["imp_fail"]),
                "ext_imp": float(_tf["ext_imp"]),
                "qol_bars": int(_tf["qol_bars"]),
                "quarter_boundary_sentinel": int(_tf["quarter_boundary_sentinel"]),
                "quiet_hours": list(_tf["quiet_hours"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-QUARTEROPENLIQUIDITYHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-RT{int(spec['retest_max'])}"
        f"-Smin{int(spec['qol_min_bars'])}"
        f"-Look{int(spec['quiet_look'])}"
        f"-L{float(spec['liq_hi']):.2f}"
        f"-I{float(spec['imp_hi']):.2f}"
        f"-E{float(spec['ext_imp']):.2f}"
        f"-Fade{int(spec['fade_max_bars'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )

def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


def cost_keys() -> set[str]:
    import a6cost

    params = a6cost.load_live_params()
    return {str(s["key"]) for s in (params.get("symbols") or [])}


def resolve_universe() -> Dict[str, Any]:
    keys = cost_keys()
    valid: List[str] = []
    skipped: List[Dict[str, str]] = []
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED or sym in OIL_LINKED_FX:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        cache_ok = has_m5_cache(sym)
        cost_ok = sym in keys
        if cache_ok and cost_ok:
            valid.append(sym)
        else:
            reasons = []
            if not cache_ok:
                reasons.append("no_m5_cache")
            if not cost_ok:
                reasons.append("no_a6cost_key")
            skipped.append({"symbol": sym, "reason": "+".join(reasons) or "unknown"})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "cost_keys_n": len(keys),
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "quarter_open_liquidity_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "retest_max": int(spec["retest_max"]),
                        "qol_min_bars": int(spec["qol_min_bars"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "quiet_look": int(spec["quiet_look"]),
                        "liq_hi": float(spec["liq_hi"]),
                        "imp_hi": float(spec["imp_hi"]),
                        "imp_fail": float(spec["imp_fail"]),
                        "ext_imp": float(spec["ext_imp"]),
                        "qol_bars": int(spec["qol_bars"]),
                        "quarter_boundary_sentinel": int(spec["quarter_boundary_sentinel"]),
                        "quiet_hours": list(spec["quiet_hours"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} quarter-open-liquidity-htf "
                        f"retest_max={spec['retest_max']} "
                        f"qol_min={spec['qol_min_bars']} "
                        f"quiet_look={spec['quiet_look']} "
                        f"ext={spec['ext_imp']} "
                        f"fade_max={spec['fade_max_bars']} "
                        f"mode={spec['mode_name']} "
                        f"liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} ×{spec['qol_min_bars']} quiet_look={spec['quiet_look']} quarter-open window → CLEAR/FAIL "
                        f"(≠ path-efficiency |ΔC|/Σ(H−L); ≠ Kaufman ER; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB quantile; ≠ return-autocorr; ≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite-profile; ≠ ledge-reclaim; ≠ initiative-responsive; ≠ excess; ≠ spike-day; ≠ neutral-day; ≠ open-auction; ≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ halfback; ≠ SP; ≠ IB-reclaim; ≠ PoorHighLow; ≠ HVN/LVN; ≠ VAH/VAL; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA H/L); "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0; "
                        f"≠ spike-day / double-distribution / trend-day / normal-variation / normal-day / neutral-day / open-auction / open-rejection-reverse / open-test-drive / open-drive / range-extension / excess-reclaim / halfback-reclaim / single-prints-reclaim / ib-reclaim / hvn-lvn-reclaim / vah-val-reclaim / poc-reclaim / vwap-reclaim / nyog-reclaim / nmog-reclaim / ndog-reclaim / nwog-reclaim / overnight-gap / ipda-data / mmxm / bisi-sibi / premium-discount / CE / "
                        f"poor-high-low / unfinished-auction / volume-imbalance / "
                        f"liquidity-void / power-of-three / turtle-soup / nwog-reclaim / "
                        f"ote-reclaim / silver-bullet / judas-swing / smt-divergence / "
                        f"cisd-reclaim / rejection-block / propulsion-block / BPR-zone / "
                        f"IFVG / FVG-fill-fade / inducement-raid / eqh-eql-raid / "
                        f"choch-reclaim / mss-bos / displacement-leg / breaker / OB / "
                        f"LSR / failed-BO-fade / Donchian-BO-retest / MQ-ER / "
                        f"meanrev-stat / bar-pattern / session-range-break / ORB / "
                        f"calendar-seasonality / overnight-gap-continuation / W33-FAILFADE / leadlag"
                    ),
                }
            )
    return books


def reason_tags(reasons: List[str]) -> List[str]:
    tags = []
    for reason in reasons:
        if reason.startswith("n_is<"):
            tags.append("n_is")
        elif reason.startswith("e_is<=0"):
            tags.append("e_is_nonpos")
        elif reason.startswith("e_is_knife"):
            tags.append("e_is_knife")
        elif reason.startswith("e_oos<=0"):
            tags.append("e_oos_nonpos")
        elif reason.startswith("IS≪OOS") or reason.startswith("IS<<OOS"):
            tags.append("is_ratio")
        elif reason.startswith("OOS_decay"):
            tags.append("oos_keep")
        else:
            tags.append("other")
    return tags


def net_cap(e_is: float, e_oos: float) -> float:
    return float(min(float(e_is or 0.0), float(e_oos or 0.0)))


def day_rate_proxy(e_r: float, tpd: float, risk_frac: float = RISK_FRAC_PROXY) -> float:
    """Disclosed proxy: equity day-rate ≈ risk_frac × E[R] × trades/day. Not a seal."""
    return float(risk_frac) * float(e_r) * float(tpd)


def _pick_m5_npz(cache: Path, symbol: str) -> Path:
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(f"no M5 npz for {symbol} in {cache}")
    return matches[0]


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
    npz_path = _pick_m5_npz(cache, symbol)
    try:
        bars, _meta = mb.load_bars_cache(npz_path)
    except Exception:
        packed = np.load(npz_path, allow_pickle=False)
        bars = packed["bars"]
    info = {
        "cache_dir": str(cache),
        "npz_path": str(npz_path),
        "bars_sha256": sha256_file(npz_path),
        "m5_n": int(len(bars)),
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
        "source": "local_npz_cache_force_fetch_false",
        "bar_count_cap_note": f"BAR_COUNT const={BAR_COUNT}; using full cached len",
    }
    return bars, info


def clock_hold_hours(spec: Dict[str, Any]) -> float:
    return float(int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0)


def gap_vs_gate(row: Dict[str, Any]) -> Dict[str, Any]:
    n_is = int(row.get("n_is") or 0)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    is_ratio = float(row.get("is_ratio") or 0.0)
    oos_keep = float(row.get("oos_keep") or 0.0)
    return {
        "n_is_gap": max(HARD_N_IS - n_is, 0),
        "e_is_gap": max(E_IS_FLOOR - e_is, 0.0) if e_is > 0 else None,
        "e_oos_nonpos": e_oos <= 0,
        "is_ratio_gap": max(IS_RATIO_MIN - is_ratio, 0.0) if e_oos > 0 else None,
        "oos_keep_gap": max(OOS_KEEP_MIN - oos_keep, 0.0) if e_is > 0 else None,
    }


def run_book(
    w19: Any,
    mb: Any,
    book: Dict[str, Any],
    hid: str,
    eur_atr: float,
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
) -> Dict[str, Any]:
    symbol = book["symbol"]
    spec = book["spec"]
    try:
        if symbol not in bar_cache:
            bar_cache[symbol] = load_m5(mb, symbol)
        m5, m5_info = bar_cache[symbol]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = int(spec["atr_len"]) + int(spec["retest_max"]) + int(spec["qol_min_bars"]) + int(spec["quiet_look"]) + 16
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: n={len(bars)} need={need}")
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_MULT,
        )
        ver = w19.wf_verdict(res, counts_for_stop_line=True)
        n_is = int(res.is_fold.n_trades)
        n_oos = int(res.oos_fold.n_trades)
        e_is = float(res.is_fold.metrics.e_r_net_stress or 0.0)
        e_oos = float(res.oos_fold.metrics.e_r_net_stress or 0.0)
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max(
            (int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9
        )
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_h = clock_hold_hours(spec)
        proxy_is = day_rate_proxy(e_is, float(n_is) / max(span_days * IS_FRAC, 1e-9))
        proxy_oos = day_rate_proxy(e_oos, tpd_oos)
        evidence = {
            "kind": "QUARTER_OPEN_LIQUIDITY_HTF_COARSE_WF",
            "hypothesis_id": hid,
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": book["timeframe"],
            "spec": spec,
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "bars_n": int(len(bars)),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "m5": m5_info,
            "cost_stress_mult": COST_MULT,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "entry_rule": "month_open_thick_impulse_clear_fail",
            "retest_max": int(spec["retest_max"]),
            "qol_min_bars": int(spec["qol_min_bars"]),
            "fade_max_bars": int(spec["fade_max_bars"]),
            "quiet_look": int(spec["quiet_look"]),
            "liq_hi": float(spec["liq_hi"]),
            "imp_fail": float(spec["imp_fail"]),
            "ext_imp": float(spec["ext_imp"]),
            "imp_hi": float(spec["imp_hi"]),
            "qol_bars": int(spec["qol_bars"]),
            "quarter_boundary_sentinel": int(spec["quarter_boundary_sentinel"]),
            "quiet_hours": list(spec["quiet_hours"]),
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "THICK_EDGE_QUARTER_OPEN_LIQUIDITY_HTF",
            "independent_of_w33_failfade": True,
            "not_calendar": True,
            "not_session_range": True,
            "not_bar_pattern": True,
            "not_meanrev_stat": True,
            "not_momentum_quality": True,
            "not_breakout_retest_continuation": True,
            "not_failed_breakout_fade": True,
            "not_liquidity_sweep_reclaim": True,
            "not_kaufman_er": True,
            "not_kpss": True,
            "not_adf_tau": True,
            "not_half_life_band": True,
            "not_hurst_rs": True,
            "not_variance_ratio": True,
            "not_return_autocorr_fade": True,
            "not_wr7": True,
            "not_nr7": True,
            "not_outside_bar": True,
            "not_inside_bar": True,
            "bar_pattern_pause_honored": True,
            "not_vol_compression_atr_ratio": True,
            "not_kaufman_er": True,
            "not_path_efficiency": True,
            "not_close_location": True,
            "not_body_dominance": True,
            "not_wick_asymmetry": True,
            "not_open_location": True,
            "not_abs_body_dominance": True,
            "not_signed_body": True,
            "uses_quarter_open_liquidity": True,
            "uses_quarter_open_thick_impulse": True,
            "not_holding_cost_wall": True,
            "not_month_open_liquidity": True,
            "not_week_open_liquidity": True,
            "not_calendar_seasonality": True,
            "not_opening_gap": True,
            "not_london_fix_liquidity": True,
            "not_asia_london_handoff": True,
            "not_rollover_liquidity": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_week_open_liquidity": True,
            "not_calendar_seasonality": True,
            "not_opening_gap": True,
            "not_london_fix_liquidity": True,
            "not_asia_london_handoff": True,
            "not_rollover_liquidity": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_opening_gap": True,
            "not_london_fix_liquidity": True,
            "not_asia_london_handoff": True,
            "not_rollover_liquidity": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_asia_london_handoff": True,
            "not_rollover_liquidity": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_rollover_liquidity": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_event_window_liquidity": True,
            "not_session_overlap": True,
            "not_session_orb": True,
            "session_range_pause_honored": SESSION_RANGE_PAUSED,
            "holding_cost_wall_pass_below_honored": HOLDING_COST_WALL_PASS_BELOW,
            "session_overlap_exhausted_honored": SESSION_OVERLAP_EXHAUSTED,
            "event_window_exhausted_honored": EVENT_WINDOW_EXHAUSTED,
            "rollover_exhausted_honored": ROLLOVER_EXHAUSTED,
            "asia_london_handoff_exhausted_honored": ASIA_LONDON_HANDOFF_EXHAUSTED,
            "london_fix_exhausted_honored": LONDON_FIX_EXHAUSTED,
            "week_open_exhausted_honored": WEEK_OPEN_EXHAUSTED,
            "month_open_exhausted_honored": MONTH_OPEN_EXHAUSTED,
            "bar_ohlc_geom_pause_honored": BAR_OHLC_GEOM_PAUSED,
            "not_atr_expansion": True,
            "not_vol_regime_gate": True,
            "is_quarter_open_liquidity": True,
            "not_overnight_gap": True,
            "not_ote_reclaim": True,
            "ote_exhausted_honored": OTE_EXHAUSTED,
            "nwog_exhausted_honored": NWOG_EXHAUSTED,
            "turtle_soup_exhausted_honored": TURTLE_SOUP_EXHAUSTED,
            "power_of_three_exhausted_honored": POWER_OF_THREE_EXHAUSTED,
            "liquidity_void_exhausted_honored": LIQUIDITY_VOID_EXHAUSTED,
            "volume_imbalance_pass_below_honored": VOLUME_IMBALANCE_PASS_BELOW,
            "unfinished_auction_pass_below_honored": UNFINISHED_AUCTION_PASS_BELOW,
            "poor_high_low_exhausted_honored": POOR_HIGH_LOW_EXHAUSTED,
            "ce_exhausted_honored": CONSEQUENT_ENCROACHMENT_EXHAUSTED,
            "pd_exhausted_honored": PREMIUM_DISCOUNT_EXHAUSTED,
            "bisi_exhausted_honored": BISI_SIBI_EXHAUSTED,
            "mmxm_exhausted_honored": MMXM_EXHAUSTED,
            "ipda_exhausted_honored": IPDA_EXHAUSTED,
            "ndog_exhausted_honored": NDOG_EXHAUSTED,
            "nmog_exhausted_honored": NMOG_EXHAUSTED,
            "nyog_exhausted_honored": NYOG_EXHAUSTED,
            "opening_gap_pause_honored": OPENING_GAP_PAUSED,
            "vwap_exhausted_honored": VWAP_EXHAUSTED,
            "poc_exhausted_honored": POC_EXHAUSTED,
            "vah_val_exhausted_honored": VAH_VAL_EXHAUSTED,
            "hvn_lvn_exhausted_honored": HVN_LVN_EXHAUSTED,
            "ib_exhausted_honored": IB_EXHAUSTED,
            "sp_exhausted_honored": SP_EXHAUSTED,
            "halfback_exhausted_honored": HALFBACK_EXHAUSTED,
            "excess_pass_below_honored": EXCESS_PASS_BELOW,
            "range_extension_exhausted_honored": RANGE_EXTENSION_EXHAUSTED,
            "open_drive_exhausted_honored": OPEN_DRIVE_EXHAUSTED,
            "open_test_drive_exhausted_honored": OPEN_TEST_DRIVE_EXHAUSTED,
            "open_rejection_reverse_exhausted_honored": OPEN_REJECTION_REVERSE_EXHAUSTED,
            "open_auction_exhausted_honored": OPEN_AUCTION_EXHAUSTED,
            "neutral_day_exhausted_honored": NEUTRAL_DAY_EXHAUSTED,
            "normal_day_exhausted_honored": NORMAL_DAY_EXHAUSTED,
            "normal_variation_exhausted_honored": NORMAL_VARIATION_EXHAUSTED,
            "trend_day_exhausted_honored": TREND_DAY_EXHAUSTED,
            "double_distribution_exhausted_honored": DOUBLE_DISTRIBUTION_EXHAUSTED,
            "spike_day_exhausted_honored": SPIKE_DAY_EXHAUSTED,
            "mp_daytype_pause_honored": MP_DAYTYPE_PAUSED,
            "initiative_responsive_exhausted_honored": INITIATIVE_RESPONSIVE_EXHAUSTED,
            "buying_selling_tail_exhausted_honored": BUYING_SELLING_TAIL_EXHAUSTED,
            "one_time_framing_pass_below_honored": ONE_TIME_FRAMING_PASS_BELOW,
            "balance_rotation_exhausted_honored": BALANCE_ROTATION_EXHAUSTED,
            "ledge_reclaim_exhausted_honored": LEDGE_RECLAIM_EXHAUSTED,
            "value_area_migration_exhausted_honored": VALUE_AREA_MIGRATION_EXHAUSTED,
            "composite_profile_exhausted_honored": COMPOSITE_PROFILE_EXHAUSTED,
            "bracketed_auction_pass_below_honored": BRACKETED_AUCTION_PASS_BELOW,
            "profile_shape_exhausted_honored": PROFILE_SHAPE_EXHAUSTED,
            "overnight_inventory_pass_below_honored": OVERNIGHT_INVENTORY_PASS_BELOW,
            "failed_auction_exhausted_honored": FAILED_AUCTION_EXHAUSTED,
            "acceptance_rejection_pass_below_honored": ACCEPTANCE_REJECTION_PASS_BELOW,
            "not_vwap": True,
            "not_poc": True,
            "not_vah_val": True,
            "not_hvn_lvn_nodes": True,
            "not_ib_first_bar": True,
            "not_ndog_day": True,
            "not_nmog_month": True,
            "not_nyog_year": True,
            "not_opening_gap": True,
            "not_ipda_data": True,
            "not_mmxm": True,
            "not_bisi_sibi": True,
            "not_premium_discount": True,
            "not_consequent_encroachment": True,
            "not_poor_high_low": True,
            "not_unfinished_auction": True,
            "not_volume_imbalance": True,
            "not_liquidity_void": True,
            "not_power_of_three": True,
            "not_turtle_soup": True,
            "not_channel_meanrev": True,
            "not_vrp_ratio": True,
            "not_xs_mom": True,
            "not_donchian_immediate": True,
            "not_pullback_ma_reclaim": True,
            "uses_cisd_reclaim": False,
            "continuation_after_cisd_retest": False,
            "not_rejection_block": True,
            "not_cisd_reclaim": True,
            "not_smt_divergence": True,
            "uses_quarter_open_liquidity": True,
            "not_acceptance_rejection": True,
            "not_vol_compression_atr_ratio_break_quantile": True,
            "vol_compression_break_exhausted_honored": VOL_COMPRESSION_BREAK_EXHAUSTED,
            "return_autocorr_fade_exhausted_honored": RETURN_AUTOCORR_FADE_EXHAUSTED,
            "volatility_compression_exhausted_honored": VOLATILITY_COMPRESSION_EXHAUSTED,
            "path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,
            "close_location_exhausted_honored": CLOSE_LOCATION_EXHAUSTED,
            "body_dominance_exhausted_honored": BODY_DOMINANCE_EXHAUSTED,
            "wick_asymmetry_exhausted_honored": WICK_ASYMMETRY_EXHAUSTED,
            "open_location_exhausted_honored": OPEN_LOCATION_EXHAUSTED,
            "signed_body_exhausted_honored": SIGNED_BODY_EXHAUSTED,
            "range_return_exhausted_honored": RANGE_RETURN_EXHAUSTED,
            "bar_ohlc_geom_paused_honored": BAR_OHLC_GEOM_PAUSED,
            "not_failed_auction": True,
            "not_overnight_inventory": True,
            "not_open_rejection_reverse": True,
            "not_unfinished_auction": True,
            "not_opening_gap": True,
            "not_profile_shape": True,
            "not_bracketed_auction": True,
            "not_composite_profile": True,
            "not_value_area_migration": True,
            "not_vah_val_static_reclaim": True,
            "not_ledge_reclaim": True,
            "not_balance_rotation": True,
            "not_one_time_framing": True,
            "not_spike_day": True,
            "not_double_distribution": True,
            "not_trend_day": True,
            "not_normal_variation": True,
            "not_normal_day": True,
            "not_neutral_day": True,
            "not_open_auction": True,
            "not_open_rejection_reverse": True,
            "not_open_test_drive": True,
            "not_open_drive": True,
            "not_range_extension": True,
            "not_excess": True,
            "not_halfback": True,
            "not_single_prints": True,
            "not_initial_balance_reclaim": True,
            "not_poor_high_low": True,
            "not_halfback": True,
            "not_single_prints": True,
            "not_initial_balance": True,
            "not_poor_high_low": True,
            "not_single_prints": True,
            "not_initial_balance": True,
            "not_hvn_lvn": True,
            "not_nmog_month": True,
            "not_ndog_day": True,
            "not_nwog_weekend": True,
            "not_silver_bullet": True,
            "not_judas_swing": True,
            "cisd_exhausted_honored": CISD_EXHAUSTED,
            "smt_pass_below_honored": SMT_PASS_BELOW,
            "judas_exhausted_honored": JUDAS_EXHAUSTED,
            "not_session_range_break_continuation": True,
            "not_bpr_zone_retest": True,
            "not_propulsion_block": True,
            "pb_exhausted_honored": PB_EXHAUSTED,
            "rb_exhausted_honored": RB_EXHAUSTED,
            "not_fvg_imbalance_fill": True,  # fade family; RR = continuation
            "not_inversion_fvg": True,
            "not_inducement_raid": True,
            "not_eqh_eql_raid": True,
            "not_choch_reclaim": True,
            "not_mss_bos_continuation": True,
            "not_displacement_leg_reclaim": True,
            "not_breaker_block_retest": True,
            "not_order_block_mitigation": True,
            "fvg_pass_below_honored": FVG_PASS_BELOW,
            "ob_exhausted_honored": OB_EXHAUSTED,
            "breaker_exhausted_honored": BREAKER_EXHAUSTED,
            "displacement_exhausted_honored": DISPLACEMENT_EXHAUSTED,
            "mss_bos_exhausted_honored": MSS_BOS_EXHAUSTED,
            "choch_exhausted_honored": CHOCH_EXHAUSTED,
            "eqh_eql_exhausted_honored": EQH_EQL_EXHAUSTED,
            "inducement_exhausted_honored": INDUCEMENT_EXHAUSTED,
            "ifvg_pass_below_honored": IFVG_PASS_BELOW,
            "bpr_exhausted_honored": BPR_EXHAUSTED,
            "close_location_trend": True,  # family marker (≠ path-efficiency / ≠ Kaufman / ≠ vol-compression)
            "silver_bullet_exhausted_honored": SILVER_BULLET_EXHAUSTED,
            "calendar_pause_honored": CALENDAR_PAUSED,
            "session_range_pause_honored": SESSION_RANGE_PAUSED,
            "bar_pattern_pause_honored": BAR_PATTERN_PAUSED,
            "meanrev_stat_pause_honored": MEANREV_STAT_PAUSED,
            "mq_exhausted_honored": MQ_EXHAUSTED,
            "bo_retest_exhausted_honored": BO_RETEST_EXHAUSTED,
            "failed_bo_fade_exhausted_honored": FAILED_BO_FADE_EXHAUSTED,
            "lsr_exhausted_honored": LSR_EXHAUSTED,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode_name": str(spec["mode_name"]),
            "retest_max": int(spec["retest_max"]),
            "qol_min_bars": int(spec["qol_min_bars"]),
            "fade_max_bars": int(spec["fade_max_bars"]),
            "quiet_look": int(spec["quiet_look"]),
            "liq_hi": float(spec["liq_hi"]),
            "imp_fail": float(spec["imp_fail"]),
            "ext_imp": float(spec["ext_imp"]),
            "imp_hi": float(spec["imp_hi"]),
            "qol_bars": int(spec["qol_bars"]),
            "quarter_boundary_sentinel": int(spec["quarter_boundary_sentinel"]),
            "quiet_hours": list(spec["quiet_hours"]),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "net_cap": net_cap(e_is, e_oos),
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "bars_n": int(len(bars)),
            "bars_sha256": m5_info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "source": "quarter_open_liquidity_htf_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode_name": spec.get("mode_name"),
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "net_cap": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "quarter_open_liquidity_htf_resample_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def disclosure_closest(rows: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        n_is = int(row.get("n_is") or 0)
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        score = 0.0
        score += min(n_is / float(HARD_N_IS), 1.0)
        if e_is > 0:
            score += min(e_is / E_IS_FLOOR, 2.0)
        if e_oos > 0:
            score += min(e_oos / E_IS_FLOOR, 2.0)
            score += min(float(row.get("is_ratio") or 0.0) / IS_RATIO_MIN, 1.5)
            score += min(float(row.get("oos_keep") or 0.0) / OOS_KEEP_MIN, 1.5)
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "symbol": row.get("symbol"),
                "timeframe": row["timeframe"],
                "mode_name": row.get("mode_name"),
                "retest_max": row.get("retest_max"),
                "qol_min_bars": row.get("qol_min_bars"),
                "fade_max_bars": row.get("fade_max_bars"),
                "quiet_look": row.get("quiet_look"),
                "liq_hi": row.get("liq_hi"),
                "imp_hi": row.get("imp_hi"),
                "ext_imp": row.get("ext_imp"),
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "net_cap": row.get("net_cap"),
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "day_rate_proxy_oos_1pct_risk": row.get("day_rate_proxy_oos_1pct_risk"),
                "clock_hold_hours": row.get("clock_hold_hours"),
                "fail_reasons": row.get("fail_reasons"),
                "gap_vs_gate": row.get("gap_vs_gate"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def capability_gap_block(
    passers: List[Dict[str, Any]],
    closest: List[Dict[str, Any]],
    scanned: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    best_proxy = 0.0
    best_cell = None
    pool = passers if passers else []
    for r in pool:
        px = float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0)
        if px > best_proxy:
            best_proxy = px
            best_cell = r.get("cell_id")
    if not passers and scanned:
        for r in scanned:
            px = float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0)
            if px > best_proxy:
                best_proxy = px
                best_cell = r.get("cell_id")
        source = (
            "best_positive_oos_proxy_nonpass_not_admitted"
            if best_proxy > 0
            else "scanned_nonpass_proxy_not_admitted"
        )
    elif not passers and closest:
        px = float(closest[0].get("day_rate_proxy_oos_1pct_risk") or 0.0)
        best_proxy = px
        best_cell = closest[0].get("cell_id")
        source = "closest_nonpass_proxy_not_admitted"
    elif passers:
        source = "is_stable_passer_proxy"
    else:
        source = "no_scanned_proxy"
    return {
        "w33_sealed_daily_rate": W33_DAILY,
        "target_daily_100x": TARGET_DAILY_100X,
        "target_daily_200x": TARGET_DAILY_200X,
        "edge_lift_needed_vs_w33_100x": TARGET_DAILY_100X / W33_DAILY,
        "best_day_rate_proxy_1pct_risk": best_proxy,
        "best_cell_id": best_cell,
        "proxy_source": source,
        "gap_daily_to_100x": max(TARGET_DAILY_100X - best_proxy, 0.0),
        "gap_multiple_to_100x_vs_proxy": (
            (TARGET_DAILY_100X / best_proxy) if best_proxy > 1e-12 else None
        ),
        "gap_multiple_to_100x_vs_w33": TARGET_DAILY_100X / W33_DAILY,
        "near_0p61_claim": bool(passers) and best_proxy >= 0.9 * TARGET_DAILY_100X,
        "risk_frac_proxy": RISK_FRAC_PROXY,
        "note_zh": (
            "日率代理＝1%風險／筆 × E[R] × 日成交；只作厚邊數量級對照，"
            "唔等於已密封組合日率；未過閘唔准入。"
        ),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    assert_quarter_open_liquidity_htf_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])

    scope = {
        "seal": "THICK_EDGE_QUARTER_OPEN_LIQUIDITY_HTF",
        "title": "thick-edge candidate: Quarter Open liquidity HTF",
        "family": FAMILY,
        "symbols_candidate": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "oil_linked_fx_skipped": list(OIL_LINKED_FX),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "retest_max_h1": RETEST_MAX_H1,
        "retest_max_h4": RETEST_MAX_H4,
        "rl_min_h1": QOL_MIN_H1,
        "rl_min_h4": QOL_MIN_H4,
        "fade_max_h1": FADE_MAX_H1,
        "fade_max_h4": FADE_MAX_H4,
        "quiet_look_h1": QUIET_LOOK_H1,
        "quiet_look_h4": QUIET_LOOK_H4,
        "liq_hi": LIQ_HI,
        "imp_hi": IMP_HI,
        "imp_fail": IMP_FAIL,
        "ext_imp": EXT_IMP,
        "qol_bars_h1": QOL_BARS_H1,
        "qol_bars_h4": QOL_BARS_H4,
        "quarter_boundary_sentinel": QUARTER_BOUNDARY_SENTINEL,
        "qol_hours_h1": list(QOL_HOURS_H1),
        "quiet_hours_h1": list(QUIET_HOURS_H1),
        "modes": list(MODE_NAMES),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "hold_definition": (
            "H1 TS=48 → 48h clock; H4 TS=18 → 72h clock; mid/low frequency over Quarter Open handoff"
        ),
        "mechanism": (
            f"Quarter Open Liquidity HTF: QOL window liq_x≥{LIQ_HI} ∧ |imp|≥{IMP_HI} for QOL_MIN bars "
            f"→ lock dir + imp_ref → EXT≥{EXT_IMP} CLEAR (QolClear) / "
            f"|imp|≤{IMP_FAIL} FAIL FADE (QolFail) / QolBoth; "
            "mode∈{QolFail,QolClear,QolBoth}; ≠ range-return; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; "
            "≠ NR7/inside; ≠ session-range; ≠ acceptance-rejection; ≠ failed-auction; ≠ overnight-inventory; ≠ ORR; ≠ UA; "
            "≠ opening-gap; ≠ profile-shape; ≠ bracketed-auction; ≠ composite VP; ≠ VA migration; ≠ static VAH-VAL; ≠ ledge; ≠ BR; ≠ OTF; ≠ BST; ≠ IR; ≠ Excess; ≠ DD/TD/NV day-type labels; "
            "≠ open-rejection-reverse; ≠ open-test-drive; ≠ open-drive; ≠ range-extension; ≠ excess; ≠ halfback; ≠ SP; ≠ PoorHighLow; ≠ HVN/LVN; ≠ POC; ≠ VWAP; ≠ LV gap; ≠ session-range; ≠ IPDA data H/L; "
            "≠ MMXM/BISI/PD/CE/OTE/PHL/UA/VI/LV/AMD/TurtleSoup/RR/Judas/"
            "SMT/CISD/RB/PB/BPR/IFVG/inducement/eqh-eql/choch/mss-bos/"
            "displacement/breaker/OB/BO-retest/MQ/meanrev-stat/bar/calendar; ≠ BAR_OHLC_GEOM"
        ),
        "success_rule": (
            "≥1 cell passes IS-stable under cost×1.5; then check day-rate proxy vs 0.61%/day"
        ),
        "capability_targets": {
            "daily_100x": TARGET_DAILY_100X,
            "daily_200x": TARGET_DAILY_200X,
            "w33_daily": W33_DAILY,
        },
        "exhausted_context": (
            "W33 Seal-B; ema-trend; xasset-leadlag; overnight-gap; ultrashort; "
            "pair-spread-zscore; fx-carry-swap-pinned; commodity-fx-residual; "
            "vol-risk-premium; turn-of-month-calendar; weekday-seasonality; "
            "holiday-calendar (CALENDAR_PAUSE); quarter-open-liquidity; "
            "asia-range-break; london-range-break; ny-range-break (SESSION_RANGE_PAUSE); "
            "session-orb; E1–E3; GHI; JKL; atr-expansion; vol-regime-gate; "
            "vol-compression-break; inside-bar-break; nr7-break; outside-bar-break; "
            "wr7-break (BAR_PATTERN_PAUSE); return-autocorr-fade; "
            "variance-ratio-meanrev; hurst-exponent-meanrev; half-life-zscore-meanrev; "
            "adf-gated-zscore-meanrev; kpss-confirm-zscore-meanrev (MEANREV_STAT_PAUSE); "
            "momentum-quality-htf (FAMILY_EXHAUSTED); breakout-retest-htf (FAMILY_EXHAUSTED); "
            "failed-breakout-fade-htf (FAMILY_EXHAUSTED); "
            "liquidity-sweep-reclaim-htf (FAMILY_EXHAUSTED); fvg-imbalance-fill-htf (PASS_BELOW_0P61); order-block-mitigation-htf (FAMILY_EXHAUSTED); breaker-block-retest-htf (FAMILY_EXHAUSTED); displacement-leg-reclaim-htf (FAMILY_EXHAUSTED); mss-bos-continuation-htf (FAMILY_EXHAUSTED); choch-reclaim-htf (FAMILY_EXHAUSTED); eqh-eql-raid-htf (FAMILY_EXHAUSTED); inducement-raid-htf (FAMILY_EXHAUSTED); inversion-fvg-htf (PASS_BELOW_0P61); bpr-reclaim-htf (FAMILY_EXHAUSTED); propulsion-block-htf (FAMILY_EXHAUSTED); rejection-block-htf (FAMILY_EXHAUSTED); cisd-reclaim-htf (FAMILY_EXHAUSTED); smt-divergence-htf (PASS_BELOW_0P61); judas-swing-htf (FAMILY_EXHAUSTED); silver-bullet-htf (FAMILY_EXHAUSTED); ote-reclaim-htf (FAMILY_EXHAUSTED); nwog-reclaim-htf (FAMILY_EXHAUSTED); turtle-soup-htf (FAMILY_EXHAUSTED); power-of-three-htf (FAMILY_EXHAUSTED); liquidity-void-htf (FAMILY_EXHAUSTED); volume-imbalance-htf (PASS_BELOW_0P61); unfinished-auction-htf (PASS_BELOW_0P61); poor-high-low-htf (FAMILY_EXHAUSTED); consequent-encroachment-htf (FAMILY_EXHAUSTED); premium-discount-htf (FAMILY_EXHAUSTED); bisi-sibi-htf (FAMILY_EXHAUSTED); mmxm-htf (FAMILY_EXHAUSTED); ipda-data-htf (FAMILY_EXHAUSTED); ndog-reclaim-htf (FAMILY_EXHAUSTED); nmog-reclaim-htf (FAMILY_EXHAUSTED); nyog-reclaim-htf (FAMILY_EXHAUSTED); opening-gap family (OPENING_GAP_PAUSE); vwap-reclaim-htf (FAMILY_EXHAUSTED); poc-reclaim-htf (FAMILY_EXHAUSTED); vah-val-reclaim-htf (FAMILY_EXHAUSTED); hvn-lvn-reclaim-htf (FAMILY_EXHAUSTED); initial-balance-reclaim-htf (FAMILY_EXHAUSTED); single-prints-reclaim-htf (FAMILY_EXHAUSTED); halfback-reclaim-htf (FAMILY_EXHAUSTED); excess-reclaim-htf (PASS_BELOW_0P61); range-extension-htf (FAMILY_EXHAUSTED); open-drive-htf (FAMILY_EXHAUSTED); open-test-drive-htf (FAMILY_EXHAUSTED); open-rejection-reverse-htf (FAMILY_EXHAUSTED); open-auction-htf (FAMILY_EXHAUSTED); neutral-day-htf (FAMILY_EXHAUSTED); normal-day-htf (FAMILY_EXHAUSTED); normal-variation-htf (FAMILY_EXHAUSTED); trend-day-htf (FAMILY_EXHAUSTED); double-distribution-htf (FAMILY_EXHAUSTED); spike-day-htf (FAMILY_EXHAUSTED); initiative-responsive-htf (FAMILY_EXHAUSTED); buying-selling-tail-htf (FAMILY_EXHAUSTED); one-time-framing-htf (PASS_BELOW_0P61); balance-rotation-htf (FAMILY_EXHAUSTED); ledge-reclaim-htf (FAMILY_EXHAUSTED); value-area-migration-htf (FAMILY_EXHAUSTED); composite-profile-htf (FAMILY_EXHAUSTED); bracketed-auction-htf (PASS_BELOW_0P61); profile-shape-htf (FAMILY_EXHAUSTED); overnight-inventory-htf (PASS_BELOW_0P61); failed-auction-htf (FAMILY_EXHAUSTED); acceptance-rejection-htf (PASS_BELOW_0P61); volatility-compression-htf (FAMILY_EXHAUSTED); path-efficiency-trend-htf (FAMILY_EXHAUSTED); close-location-trend-htf (FAMILY_EXHAUSTED); body-dominance-trend-htf (FAMILY_EXHAUSTED); wick-asymmetry-trend-htf (FAMILY_EXHAUSTED); open-location-trend-htf (FAMILY_EXHAUSTED); signed-body-trend-htf (FAMILY_EXHAUSTED); MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE"
        ),
        "calendar_pause": "THICK_EDGE_CALENDAR_PAUSE",
        "session_range_pause": "SESSION_RANGE_PAUSE",
        "bar_pattern_pause": "BAR_PATTERN_PAUSE",
        "meanrev_stat_pause": "MEANREV_STAT_PAUSE",
        "mq_status": "FAMILY_EXHAUSTED",
        "bo_retest_status": "FAMILY_EXHAUSTED",
        "failed_bo_fade_status": "FAMILY_EXHAUSTED",
        "lsr_status": "FAMILY_EXHAUSTED",
        "fvg_status": "PASS_BELOW_0P61",
        "ob_status": "FAMILY_EXHAUSTED",
        "breaker_status": "FAMILY_EXHAUSTED",
        "displacement_status": "FAMILY_EXHAUSTED",
        "mss_bos_status": "FAMILY_EXHAUSTED",
        "choch_status": "FAMILY_EXHAUSTED",
        "eqh_eql_status": "FAMILY_EXHAUSTED",
        "inducement_status": "FAMILY_EXHAUSTED",
        "ifvg_status": "PASS_BELOW_0P61",
        "bpr_status": "FAMILY_EXHAUSTED",
        "pb_status": "FAMILY_EXHAUSTED",
        "rb_status": "FAMILY_EXHAUSTED",
        "cisd_status": "FAMILY_EXHAUSTED",
        "smt_status": "PASS_BELOW_0P61",
        "judas_status": "FAMILY_EXHAUSTED",
        "silver_bullet_status": "FAMILY_EXHAUSTED",
        "ote_status": "FAMILY_EXHAUSTED",
        "nwog_status": "FAMILY_EXHAUSTED",
        "turtle_soup_status": "FAMILY_EXHAUSTED",
        "power_of_three_status": "FAMILY_EXHAUSTED",
        "liquidity_void_status": "FAMILY_EXHAUSTED",
        "volume_imbalance_status": "PASS_BELOW_0P61",
        "unfinished_auction_status": "PASS_BELOW_0P61",
        "poor_high_low_status": "FAMILY_EXHAUSTED",
        "consequent_encroachment_status": "FAMILY_EXHAUSTED",
        "premium_discount_status": "FAMILY_EXHAUSTED",
        "bisi_sibi_status": "FAMILY_EXHAUSTED",
        "mmxm_status": "FAMILY_EXHAUSTED",
        "ipda_status": "FAMILY_EXHAUSTED",
        "ndog_status": "FAMILY_EXHAUSTED",
        "nmog_status": "FAMILY_EXHAUSTED",
        "no_calendar_restart": True,
        "no_session_range_restart": True,
        "no_bar_pattern_restart": True,
        "no_meanrev_stat_restart": True,
        "no_mq_restart": True,
        "no_bo_retest_restart": True,
        "no_failed_bo_fade_restart": True,
        "no_lsr_restart": True,
            "no_fvg_restart": True,
            "no_ob_restart": True,
            "no_breaker_restart": True,
            "no_displacement_restart": True,
            "no_mss_bos_restart": True,
            "no_choch_restart": True,
            "no_eqh_eql_restart": True,
            "no_inducement_restart": True,
            "no_ifvg_restart": True,
            "no_bpr_restart": True,
            "no_pb_restart": True,
            "no_rb_restart": True,
            "no_cisd_restart": True,
            "no_smt_restart": True,
            "no_judas_restart": True,
            "no_silver_bullet_restart": True,
            "no_ote_restart": True,
            "no_nwog_restart": True,
            "no_turtle_soup_restart": True,
            "no_power_of_three_restart": True,
            "no_liquidity_void_restart": True,
            "no_volume_imbalance_restart": True,
            "no_unfinished_auction_restart": True,
            "no_poor_high_low_restart": True,
            "no_ce_restart": True,
            "no_pd_restart": True,
            "no_bisi_restart": True,
            "no_mmxm_restart": True,
            "no_ipda_restart": True,
            "no_ndog_restart": True,
            "no_nmog_restart": True,
            "no_nyog_restart": True,
            "no_opening_gap_restart": True,
            "no_vwap_restart": True,
            "no_poc_restart": True,
            "no_vah_val_restart": True,
            "no_hvn_lvn_restart": True,
            "no_ib_restart": True,
            "no_sp_restart": True,
            "no_halfback_restart": True,
            "no_excess_restart": True,
            "no_range_extension_restart": True,
            "no_open_drive_restart": True,
            "no_open_test_drive_restart": True,
            "no_open_rejection_reverse_restart": True,
            "no_open_auction_restart": True,
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "no_fake_leverage": True,
        "independent_of_w33_failfade": True,
        "next_family_if_fail": NEXT_FAMILY,
        "cost_overlay": cost_meta,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "thick_edge_quarter_open_liquidity_htf_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_quarter_open_liquidity_htf_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SPECS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(w19.atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    print(
        f"THICK_EDGE_QUARTEROPENLIQUIDITYHTF books n={len(books)} "
        f"valid={universe['valid_symbols']} skipped={universe['skipped_symbols']} "
        f"modes={list(MODE_NAMES)} "
        f"retest_h1={RETEST_MAX_H1} retest_h4={RETEST_MAX_H4} "
        f"rl_h1={QOL_MIN_H1} rl_h4={QOL_MIN_H4} "
        f"quiet_h1={QUIET_LOOK_H1} fade_h1={FADE_MAX_H1} "
        f"ext={EXT_IMP} liq_hi={LIQ_HI} imp_hi={IMP_HI} imp_fail={IMP_FAIL}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    for i, book in enumerate(books):
        hid = f"H-QUARTEROPENLIQUIDITYHTF-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "THICK_EDGE_QUARTER_OPEN_LIQUIDITY_HTF",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"thick-edge-quarter-open-liquidity-htf: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(
            w19,
            mb,
            book,
            hid,
            eur_atr_by_tf[book["timeframe"]],
            bar_cache,
        )
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} net_cap={row.get('net_cap')} "
            f"proxy_oos={row.get('day_rate_proxy_oos_1pct_risk')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    skipped_rows = [r for r in rows if not r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_closest(scanned)
    cap = capability_gap_block(passers, closest, scanned)

    by_tf: Dict[str, Dict[str, int]] = {}
    by_symbol: Dict[str, Dict[str, int]] = {}
    by_mode: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        tb = by_tf.setdefault(row["timeframe"], {"scanned": 0, "pass": 0})
        tb["scanned"] += 1
        if row.get("is_stable_pass"):
            tb["pass"] += 1
        rr = by_symbol.setdefault(row["symbol"], {"scanned": 0, "pass": 0})
        rr["scanned"] += 1
        if row.get("is_stable_pass"):
            rr["pass"] += 1
        mbucket = by_mode.setdefault(str(row.get("mode_name")), {"scanned": 0, "pass": 0})
        mbucket["scanned"] += 1
        if row.get("is_stable_pass"):
            mbucket["pass"] += 1

    family_pass = len(passers) >= 1
    near_target = bool(cap.get("near_0p61_claim"))
    edge_lift_pause = not near_target

    if near_target:
        status = "THICK_EDGE_QUARTEROPENLIQUIDITYHTF_NEAR_0P61_PROXY"
        next_step = (
            "日率代理接近 0.61%/日 → 下一步＝組合摺入＋密封（另票）；"
            "唔 ENABLE；唔放寬閘；唔報 success_claim_3y_100x；"
            "唔開日曆／session-range／bar-pattern／meanrev-stat／MQ／FBF 變體。"
        )
        distance_zh = (
            f"厚邊族 quarter-open-liquidity-htf：IS-stable 過閘 {len(passers)}／"
            f"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 "
            f"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。"
        )
        next_family = FAMILY
    elif family_pass:
        status = "THICK_EDGE_QUARTEROPENLIQUIDITYHTF_PASS_BELOW_0P61"
        gap_pp = cap["gap_daily_to_100x"] * 100.0
        next_step = (
            "有過閘但日率代理遠低於 0.61%/日 → "
            f"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN／非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution／非 spike-day／非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory／非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location／非 signed-body／非 range-return＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
            "（xasset-basis-proxy-htf；跨市基差代理；≠ quarter-open／month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE／Kaufman／MQ／vol-compression／VCB／return-autocorr／NR7／inside／acceptance-rejection／failed-auction／overnight／profile／bracketed／composite／VA-mig／ledge／balance／OTF／BST／IR／spike／DD／trend-day／NV／normal／neutral／open-auction／ORR／OTD／OD／RE／excess／halfback／SP／IB／PHL／HVN／LVN／VAH／VAL／POC／VWAP／開盤缺口；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／UA／VI／LV／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
            "inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／"
            "LSR／failed-BO／BO-retest／MQ／meanrev-stat／bar-range／session-range／日曆季節／超短；"
            "oil_mass=0）；唔放寬閘；唔開暫停系變體。"
        )
        distance_zh = (
            f"厚邊族 quarter-open-liquidity-htf：過閘 {len(passers)}／{len(scanned)}；"
            f"最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日，"
            f"距 0.6110%/日 仲差 ≈{gap_pp:.4f} 個百分點／日"
            f"（約 {cap['gap_multiple_to_100x_vs_proxy']}×）。"
            f"success_claim=false。"
        )
        next_family = NEXT_FAMILY_IF_PASS_BELOW
    else:
        status = "THICK_EDGE_QUARTEROPENLIQUIDITYHTF_ZERO_FAMILY_EXHAUSTED"
        _proxy = float(cap.get("best_day_rate_proxy_1pct_risk") or 0.0)
        next_step = (
            "本族 IS-stable 0 → `FAMILY_EXHAUSTED`；"
            f"下一最短非 meanrev／非 MQ／非 BO-retest／非 FBF／非 LSR／非 FVG／非 OB／非 breaker／非 displacement／非 mss-bos／非 choch／非 eqh-eql／非 inducement／非 IFVG／非 BPR／非 PB／非 RB／非 CISD／非 SMT／非 Judas／非 SilverBullet／非 OTE／非 NWOG／非 TurtleSoup／非 PowerOfThree／非 LiquidityVoid／非 VolumeImbalance／非 UnfinishedAuction／非 PoorHighLow／非 CE／非 PD／非 BISI／非 MMXM／非 IPDA／非 NDOG／非 NMOG／非 NYOG／非開盤缺口族／非 VWAP／非 POC／非 VAH-VAL／非 HVN-LVN／非 IB／非 SP／非 halfback／非 excess／非 range-extension／非 open-drive／非 open-test-drive／非 open-rejection-reverse／非 open-auction／非 neutral-day／非 normal-day／非 normal-variation／非 trend-day／非 double-distribution／非 spike-day／非 buying-selling-tail／非 one-time-framing／非 balance-rotation／非 ledge-reclaim／非 value-area-migration／非 composite-profile／非 bracketed-auction／非 profile-shape／非 overnight-inventory／非 failed-auction／非 acceptance-rejection／非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location／非 signed-body／非 range-return＝`{NEXT_FAMILY}`"
            "（xasset-basis-proxy-htf；跨市基差代理；≠ quarter-open／month-open／week-open／london-fix／asia-london-handoff／rollover／event-window／session-overlap／holding-cost-wall／range-return／SB／OL／CLV／BD／WA／PE／Kaufman／MQ／vol-compression／VCB／return-autocorr／NR7／inside／acceptance-rejection／failed-auction／overnight／profile／bracketed／composite／VA-mig／ledge／balance／OTF／BST／IR／spike／DD／trend-day／NV／normal／neutral／open-auction／ORR／OTD／OD／RE／excess／halfback／SP／IB／PHL／HVN／LVN／VAH／VAL／POC／VWAP／開盤缺口；≠ session-range；≠ IPDA／MMXM／TurtleSoup／OTE／UA／VI／LV／Judas／SMT／CISD／RB／PB／BPR／IFVG／"
            "inducement／eqh-eql／choch／mss-bos／displacement／breaker／OB／FVG-fill／"
            "LSR／failed-BO／BO-retest／Kaufman ER／meanrev-stat／bar-range／"
            "session-range／日曆季節／超短；中低頻；oil_mass=0）。"
            "日曆系維持 `THICK_EDGE_CALENDAR_PAUSE`；"
            "session-range 維持 `SESSION_RANGE_PAUSE`；"
            "bar-pattern 維持 `BAR_PATTERN_PAUSE`；"
            "meanrev-stat 維持 `MEANREV_STAT_PAUSE`；"
            "MQ／BO-retest／FBF／LSR／CISD／Judas／OTE／NWOG／TurtleSoup／PowerOfThree／LiquidityVoid／PoorHighLow／CE／PD／BISI／MMXM／IPDA／NDOG／NMOG／NYOG／VWAP／POC／VAH-VAL／HVN-LVN／IB／SP／halfback／open-drive／open-test-drive 維持 `FAMILY_EXHAUSTED`；開盤缺口族維持 `OPENING_GAP_PAUSE`；SMT／VI／UA／excess PASS_BELOW 維持；"
            "本族耗盡 → 下一＝xasset-basis-proxy-htf（跨市基差／相關代理；跳離週／月／季開流動性微變層；≠ quarter-open／month-open／week-open／london-fix／CALENDAR_PAUSE／OPENING_GAP／paused）；唔假槓桿；唔放寬閘；唔問用戶。"
        )
        distance_zh = (
            f"厚邊族 quarter-open-liquidity-htf：IS-stable 過閘 0／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。"
            f"近失代理≈{_proxy*100:.4f}%/日 ≪0.6110%/日；"
            f"相對 W33 仍要 ≈7.22× 邊抬先到 0.61%/日；"
            f"本族無密封過閘線。"
            f"success_claim_3y_100x=false。ENABLE=false。"
        )
        next_family = NEXT_FAMILY

    summary = {
        "status": status,
        "family": FAMILY,
        "sleeve_is_stable_pass": family_pass,
        "near_0p61_claim": near_target,
        "edge_lift_pause": edge_lift_pause,
        "calendar_pause": CALENDAR_PAUSED,
        "calendar_pause_status": "THICK_EDGE_CALENDAR_PAUSE",
        "session_range_pause": SESSION_RANGE_PAUSED,
        "session_range_pause_status": "SESSION_RANGE_PAUSE",
        "bar_pattern_pause": BAR_PATTERN_PAUSED,
        "bar_pattern_pause_status": "BAR_PATTERN_PAUSE",
        "meanrev_stat_pause": MEANREV_STAT_PAUSED,
        "meanrev_stat_pause_status": "MEANREV_STAT_PAUSE",
        "mq_exhausted": MQ_EXHAUSTED,
        "bo_retest_exhausted": BO_RETEST_EXHAUSTED,
        "failed_bo_fade_exhausted": FAILED_BO_FADE_EXHAUSTED,
        "lsr_exhausted": LSR_EXHAUSTED,
        "fvg_pass_below": FVG_PASS_BELOW,
        "ob_exhausted": OB_EXHAUSTED,
        "breaker_exhausted": BREAKER_EXHAUSTED,
        "displacement_exhausted": DISPLACEMENT_EXHAUSTED,
        "mss_bos_exhausted": MSS_BOS_EXHAUSTED,
        "choch_exhausted": CHOCH_EXHAUSTED,
        "eqh_eql_exhausted": EQH_EQL_EXHAUSTED,
        "inducement_exhausted": INDUCEMENT_EXHAUSTED,
        "ifvg_pass_below": IFVG_PASS_BELOW,
        "bpr_exhausted": BPR_EXHAUSTED,
        "pb_exhausted": PB_EXHAUSTED,
        "rb_exhausted": RB_EXHAUSTED,
        "cisd_exhausted": CISD_EXHAUSTED,
        "smt_pass_below": SMT_PASS_BELOW,
        "judas_exhausted": JUDAS_EXHAUSTED,
        "silver_bullet_exhausted": SILVER_BULLET_EXHAUSTED,
        "ote_exhausted": OTE_EXHAUSTED,
        "nwog_exhausted": NWOG_EXHAUSTED,
        "turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,
        "power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,
        "liquidity_void_exhausted": LIQUIDITY_VOID_EXHAUSTED,
        "volume_imbalance_pass_below": VOLUME_IMBALANCE_PASS_BELOW,
        "unfinished_auction_pass_below": UNFINISHED_AUCTION_PASS_BELOW,
        "poor_high_low_exhausted": POOR_HIGH_LOW_EXHAUSTED,
        "consequent_encroachment_exhausted": CONSEQUENT_ENCROACHMENT_EXHAUSTED,
        "premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,
        "bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,
        "mmxm_exhausted": MMXM_EXHAUSTED,
        "ipda_exhausted": IPDA_EXHAUSTED,
        "ndog_exhausted": NDOG_EXHAUSTED,
        "nmog_exhausted": NMOG_EXHAUSTED,
        "nyog_exhausted": NYOG_EXHAUSTED,
        "opening_gap_pause": OPENING_GAP_PAUSED,
        "vwap_exhausted": VWAP_EXHAUSTED,
        "poc_exhausted": POC_EXHAUSTED,
        "vah_val_exhausted": VAH_VAL_EXHAUSTED,
        "hvn_lvn_exhausted": HVN_LVN_EXHAUSTED,
        "ib_exhausted": IB_EXHAUSTED,
        "sp_exhausted": SP_EXHAUSTED,
        "halfback_exhausted": HALFBACK_EXHAUSTED,
        "excess_pass_below": EXCESS_PASS_BELOW,
        "range_extension_exhausted": RANGE_EXTENSION_EXHAUSTED,
        "open_drive_exhausted": OPEN_DRIVE_EXHAUSTED,
        "open_test_drive_exhausted": OPEN_TEST_DRIVE_EXHAUSTED,
        "open_rejection_reverse_exhausted": OPEN_REJECTION_REVERSE_EXHAUSTED,
        "open_auction_exhausted": OPEN_AUCTION_EXHAUSTED,
        "neutral_day_exhausted": NEUTRAL_DAY_EXHAUSTED,
        "normal_day_exhausted": NORMAL_DAY_EXHAUSTED,
        "normal_variation_exhausted": NORMAL_VARIATION_EXHAUSTED,
        "trend_day_exhausted": TREND_DAY_EXHAUSTED,
        "double_distribution_exhausted": DOUBLE_DISTRIBUTION_EXHAUSTED,
        "spike_day_exhausted": SPIKE_DAY_EXHAUSTED,
        "mp_daytype_paused": MP_DAYTYPE_PAUSED,
        "initiative_responsive_exhausted": INITIATIVE_RESPONSIVE_EXHAUSTED,
        "buying_selling_tail_exhausted": BUYING_SELLING_TAIL_EXHAUSTED,
        "one_time_framing_pass_below": ONE_TIME_FRAMING_PASS_BELOW,
        "balance_rotation_exhausted": BALANCE_ROTATION_EXHAUSTED,
        "ledge_reclaim_exhausted": LEDGE_RECLAIM_EXHAUSTED,
        "value_area_migration_exhausted": VALUE_AREA_MIGRATION_EXHAUSTED,
        "composite_profile_exhausted": COMPOSITE_PROFILE_EXHAUSTED,
        "bracketed_auction_pass_below": BRACKETED_AUCTION_PASS_BELOW,
        "profile_shape_exhausted": PROFILE_SHAPE_EXHAUSTED,
        "overnight_inventory_pass_below": OVERNIGHT_INVENTORY_PASS_BELOW,
        "failed_auction_exhausted": FAILED_AUCTION_EXHAUSTED,
        "acceptance_rejection_pass_below": ACCEPTANCE_REJECTION_PASS_BELOW,
        "vol_compression_break_exhausted": VOL_COMPRESSION_BREAK_EXHAUSTED,
        "return_autocorr_fade_exhausted": RETURN_AUTOCORR_FADE_EXHAUSTED,
        "volatility_compression_exhausted": VOLATILITY_COMPRESSION_EXHAUSTED,
        "path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,
        "close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,
        "body_dominance_exhausted": BODY_DOMINANCE_EXHAUSTED,
        "wick_asymmetry_exhausted": WICK_ASYMMETRY_EXHAUSTED,
        "open_location_exhausted": OPEN_LOCATION_EXHAUSTED,
        "signed_body_exhausted": SIGNED_BODY_EXHAUSTED,
        "range_return_exhausted": RANGE_RETURN_EXHAUSTED,
        "bar_ohlc_geom_paused": BAR_OHLC_GEOM_PAUSED,
        "holding_cost_wall_pass_below": HOLDING_COST_WALL_PASS_BELOW,
        "session_overlap_exhausted": SESSION_OVERLAP_EXHAUSTED,
        "event_window_exhausted": EVENT_WINDOW_EXHAUSTED,
        "rollover_exhausted": ROLLOVER_EXHAUSTED,
        "asia_london_handoff_exhausted": ASIA_LONDON_HANDOFF_EXHAUSTED,
        "london_fix_exhausted": LONDON_FIX_EXHAUSTED,
        "week_open_exhausted": WEEK_OPEN_EXHAUSTED,
        "month_open_exhausted": MONTH_OPEN_EXHAUSTED,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "production_mdd_gate_unchanged": 0.08,
        "gate_relaxed": False,
        "headline": {
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "n_declared": universe["declared_n"],
            "n_skipped_runtime": len(skipped_rows),
            "n_books": len(books),
        },
        "capability_gap": cap,
        "by_tf": by_tf,
        "by_symbol": by_symbol,
        "by_mode": by_mode,
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "symbol": r["symbol"],
                "timeframe": r["timeframe"],
                "mode_name": r["mode_name"],
                "retest_max": r.get("retest_max"),
                "qol_min_bars": r.get("qol_min_bars"),
                "fade_max_bars": r.get("fade_max_bars"),
                "quiet_look": r.get("quiet_look"),
                "liq_hi": r.get("liq_hi"),
                "imp_hi": r.get("imp_hi"),
                "ext_imp": r.get("ext_imp"),
                "n_is": r["n_is"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "net_cap": r["net_cap"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
                "tpd_oos_measured": r.get("tpd_oos_measured"),
                "day_rate_proxy_oos_1pct_risk": r.get("day_rate_proxy_oos_1pct_risk"),
                "clock_hold_hours": r.get("clock_hold_hours"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in passers
        ],
        "closest_nonpass": closest,
        "scope_path": str(scope_path),
        "ts_hk": now_hk(),
        "red_lines": {
            "ENABLE_false": True,
            "AllowSend_false": True,
            "production_8pct_unchanged": True,
            "oil_mass_0": True,
            "cost_x1_5": True,
            "no_gate_relax": True,
            "no_ultrashort_restart": True,
            "no_failfade_knob_retune": True,
            "no_fake_leverage": True,
            "no_calendar_restart": True,
            "no_session_range_restart": True,
            "no_bar_pattern_restart": True,
            "no_meanrev_stat_restart": True,
            "no_mq_restart": True,
            "no_bo_retest_restart": True,
            "no_failed_bo_fade_restart": True,
        "no_lsr_restart": True,
            "no_fvg_restart": True,
            "no_ob_restart": True,
            "no_breaker_restart": True,
            "no_displacement_restart": True,
            "no_mss_bos_restart": True,
            "no_choch_restart": True,
            "no_eqh_eql_restart": True,
            "no_inducement_restart": True,
            "no_ifvg_restart": True,
            "no_bpr_restart": True,
            "no_pb_restart": True,
            "no_rb_restart": True,
            "no_cisd_restart": True,
            "no_smt_restart": True,
            "no_judas_restart": True,
            "no_silver_bullet_restart": True,
            "no_ote_restart": True,
            "no_nwog_restart": True,
            "no_turtle_soup_restart": True,
            "no_power_of_three_restart": True,
            "no_liquidity_void_restart": True,
            "no_volume_imbalance_restart": True,
            "no_unfinished_auction_restart": True,
            "no_poor_high_low_restart": True,
            "no_ce_restart": True,
            "no_pd_restart": True,
            "no_bisi_restart": True,
            "no_mmxm_restart": True,
            "no_ipda_restart": True,
            "no_ndog_restart": True,
            "no_nmog_restart": True,
            "no_nyog_restart": True,
            "no_opening_gap_restart": True,
            "no_vwap_restart": True,
            "no_poc_restart": True,
            "no_vah_val_restart": True,
            "no_hvn_lvn_restart": True,
            "no_ib_restart": True,
            "no_sp_restart": True,
            "no_halfback_restart": True,
            "no_ib_restart": True,
            "no_normal_day_restart": True,
            "no_neutral_day_restart": True,
            "no_normal_variation_restart": True,
            "no_trend_day_restart": True,
            "no_double_distribution_restart": True,
            "no_spike_day_restart": True,
            "no_mp_daytype_restart": True,
        },
        "next_family": next_family,
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "rows": rows,
    }
    summary_path = OUT_DIR / "thick_edge_quarter_open_liquidity_htf_summary.json"
    write_json(summary_path, summary)

    index = {
        "family": FAMILY,
        "status": status,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "cells": [
            {
                "cell_id": r["cell_id"],
                "scanned": r.get("scanned"),
                "is_stable_pass": r.get("is_stable_pass"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in rows
        ],
        "summary_path": str(summary_path),
        "scope_path": str(scope_path),
    }
    index_path = OUT_DIR / "thick_edge_quarter_open_liquidity_htf_index.json"
    write_json(index_path, index)

    handoff = {
        "status": status,
        "family": FAMILY,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "near_0p61_claim": near_target,
        "edge_lift_pause": edge_lift_pause,
        "calendar_pause": CALENDAR_PAUSED,
        "session_range_pause": SESSION_RANGE_PAUSED,
        "bar_pattern_pause": BAR_PATTERN_PAUSED,
        "meanrev_stat_pause": MEANREV_STAT_PAUSED,
        "mq_exhausted": MQ_EXHAUSTED,
        "bo_retest_exhausted": BO_RETEST_EXHAUSTED,
        "failed_bo_fade_exhausted": FAILED_BO_FADE_EXHAUSTED,
        "lsr_exhausted": LSR_EXHAUSTED,
        "fvg_pass_below": FVG_PASS_BELOW,
        "ob_exhausted": OB_EXHAUSTED,
        "breaker_exhausted": BREAKER_EXHAUSTED,
        "displacement_exhausted": DISPLACEMENT_EXHAUSTED,
        "mss_bos_exhausted": MSS_BOS_EXHAUSTED,
        "choch_exhausted": CHOCH_EXHAUSTED,
        "eqh_eql_exhausted": EQH_EQL_EXHAUSTED,
        "inducement_exhausted": INDUCEMENT_EXHAUSTED,
        "ifvg_pass_below": IFVG_PASS_BELOW,
        "bpr_exhausted": BPR_EXHAUSTED,
        "pb_exhausted": PB_EXHAUSTED,
        "rb_exhausted": RB_EXHAUSTED,
        "cisd_exhausted": CISD_EXHAUSTED,
        "smt_pass_below": SMT_PASS_BELOW,
        "judas_exhausted": JUDAS_EXHAUSTED,
        "silver_bullet_exhausted": SILVER_BULLET_EXHAUSTED,
        "ote_exhausted": OTE_EXHAUSTED,
        "nwog_exhausted": NWOG_EXHAUSTED,
        "turtle_soup_exhausted": TURTLE_SOUP_EXHAUSTED,
        "power_of_three_exhausted": POWER_OF_THREE_EXHAUSTED,
        "liquidity_void_exhausted": LIQUIDITY_VOID_EXHAUSTED,
        "volume_imbalance_pass_below": VOLUME_IMBALANCE_PASS_BELOW,
        "unfinished_auction_pass_below": UNFINISHED_AUCTION_PASS_BELOW,
        "poor_high_low_exhausted": POOR_HIGH_LOW_EXHAUSTED,
        "consequent_encroachment_exhausted": CONSEQUENT_ENCROACHMENT_EXHAUSTED,
        "premium_discount_exhausted": PREMIUM_DISCOUNT_EXHAUSTED,
        "bisi_sibi_exhausted": BISI_SIBI_EXHAUSTED,
        "mmxm_exhausted": MMXM_EXHAUSTED,
        "ipda_exhausted": IPDA_EXHAUSTED,
        "ndog_exhausted": NDOG_EXHAUSTED,
        "nmog_exhausted": NMOG_EXHAUSTED,
        "nyog_exhausted": NYOG_EXHAUSTED,
        "opening_gap_pause": OPENING_GAP_PAUSED,
        "vwap_exhausted": VWAP_EXHAUSTED,
        "poc_exhausted": POC_EXHAUSTED,
        "vah_val_exhausted": VAH_VAL_EXHAUSTED,
        "hvn_lvn_exhausted": HVN_LVN_EXHAUSTED,
        "ib_exhausted": IB_EXHAUSTED,
        "sp_exhausted": SP_EXHAUSTED,
        "halfback_exhausted": HALFBACK_EXHAUSTED,
        "excess_pass_below": EXCESS_PASS_BELOW,
        "range_extension_exhausted": RANGE_EXTENSION_EXHAUSTED,
        "open_drive_exhausted": OPEN_DRIVE_EXHAUSTED,
        "open_test_drive_exhausted": OPEN_TEST_DRIVE_EXHAUSTED,
        "open_rejection_reverse_exhausted": OPEN_REJECTION_REVERSE_EXHAUSTED,
        "open_auction_exhausted": OPEN_AUCTION_EXHAUSTED,
        "neutral_day_exhausted": NEUTRAL_DAY_EXHAUSTED,
        "normal_day_exhausted": NORMAL_DAY_EXHAUSTED,
        "normal_variation_exhausted": NORMAL_VARIATION_EXHAUSTED,
        "trend_day_exhausted": TREND_DAY_EXHAUSTED,
        "double_distribution_exhausted": DOUBLE_DISTRIBUTION_EXHAUSTED,
        "spike_day_exhausted": SPIKE_DAY_EXHAUSTED,
        "mp_daytype_paused": MP_DAYTYPE_PAUSED,
        "initiative_responsive_exhausted": INITIATIVE_RESPONSIVE_EXHAUSTED,
        "buying_selling_tail_exhausted": BUYING_SELLING_TAIL_EXHAUSTED,
        "one_time_framing_pass_below": ONE_TIME_FRAMING_PASS_BELOW,
        "balance_rotation_exhausted": BALANCE_ROTATION_EXHAUSTED,
        "ledge_reclaim_exhausted": LEDGE_RECLAIM_EXHAUSTED,
        "value_area_migration_exhausted": VALUE_AREA_MIGRATION_EXHAUSTED,
        "composite_profile_exhausted": COMPOSITE_PROFILE_EXHAUSTED,
        "bracketed_auction_pass_below": BRACKETED_AUCTION_PASS_BELOW,
        "profile_shape_exhausted": PROFILE_SHAPE_EXHAUSTED,
        "overnight_inventory_pass_below": OVERNIGHT_INVENTORY_PASS_BELOW,
        "failed_auction_exhausted": FAILED_AUCTION_EXHAUSTED,
        "acceptance_rejection_pass_below": ACCEPTANCE_REJECTION_PASS_BELOW,
        "vol_compression_break_exhausted": VOL_COMPRESSION_BREAK_EXHAUSTED,
        "return_autocorr_fade_exhausted": RETURN_AUTOCORR_FADE_EXHAUSTED,
        "volatility_compression_exhausted": VOLATILITY_COMPRESSION_EXHAUSTED,
        "path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,
        "close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,
        "body_dominance_exhausted": BODY_DOMINANCE_EXHAUSTED,
        "wick_asymmetry_exhausted": WICK_ASYMMETRY_EXHAUSTED,
        "open_location_exhausted": OPEN_LOCATION_EXHAUSTED,
        "signed_body_exhausted": SIGNED_BODY_EXHAUSTED,
        "range_return_exhausted": RANGE_RETURN_EXHAUSTED,
        "bar_ohlc_geom_paused": BAR_OHLC_GEOM_PAUSED,
        "holding_cost_wall_pass_below": HOLDING_COST_WALL_PASS_BELOW,
        "session_overlap_exhausted": SESSION_OVERLAP_EXHAUSTED,
        "event_window_exhausted": EVENT_WINDOW_EXHAUSTED,
        "rollover_exhausted": ROLLOVER_EXHAUSTED,
        "asia_london_handoff_exhausted": ASIA_LONDON_HANDOFF_EXHAUSTED,
        "london_fix_exhausted": LONDON_FIX_EXHAUSTED,
        "week_open_exhausted": WEEK_OPEN_EXHAUSTED,
        "month_open_exhausted": MONTH_OPEN_EXHAUSTED,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "capability_gap": cap,
        "closest_nonpass": closest[:5],
        "passers": summary["passers"],
        "next_shortest_step": next_step,
        "next_family": next_family,
        "distance_zh": distance_zh,
        "evidence_dir": str(OUT_DIR),
        "summary_path": str(summary_path),
        "ts_hk": now_hk(),
        "handoff_to": next_family,
    }
    handoff_path = OUT_DIR / "thick_edge_quarter_open_liquidity_htf_handoff.json"
    write_json(handoff_path, handoff)

    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"declared={universe['declared_n']} near_0p61={near_target} "
        f"proxy={cap['best_day_rate_proxy_1pct_risk']}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
