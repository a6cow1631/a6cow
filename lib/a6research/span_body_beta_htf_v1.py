"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - cross-dispersion-htf 0/24 → FAMILY_EXHAUSTED (near≈0.070%/day)
  - cross-corr-break-htf 0/24 → FAMILY_EXHAUSTED (near≈0.018%/day)
  - cross-vol-shock-htf 0/24 → FAMILY_EXHAUSTED (near≈0.044%/day)
  - cross-beta-shock-htf 1/24 → PASS_BELOW_0P61 (passer≈0.059%/day)
  - risk-on-off-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - xasset-basis-proxy-htf 0/24 → FAMILY_EXHAUSTED
  - CALENDAR_OPEN_LIQ_PAUSE — no week/month/quarter-open liquidity reopen
  - lead-lag EDGE_LIFT paused; SMT PASS_BELOW; basis / risk-on-off / cross-vol / cross-corr / cross-dispersion exhausted; cross-beta PASS_BELOW — no reopen
  - Next shortest non-paused mechanism = span-body-beta-htf
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused; no gate relax
  - ≠ cross-dispersion; ≠ cross-corr; ≠ cross-vol; ≠ cross-beta; ≠ risk-on-off; ≠ lead-lag; ≠ xasset-basis pair-z; ≠ SMT; ≠ calendar-open-liq

Declared before results (no post-hoc expand / no gate relax):
  Family: span-body-beta-htf
  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)
  Signal: signed cumulative mid-quote revision pressure (!= QRI intensity; != SQRC crosscorr; != CS rank)
  TF: H1 (TS=48; look=24; sbb_min=2; retest=48; mode∈{SbbFail,SbbClear,SbbBoth})
       H4 (TS=18; look=12; sbb_min=1; retest=18; same modes)
  Setup: |rank_z|≥Z_HI ∧ spread≥SBB_FLOOR ×SbbMin → Clear/Fail/Both
  Prescreen: EURUSD+XAUUSD H1; escalate full 24 only if n_is≥50 ∧ e_is>0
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
from a6research.span_body_beta_htf_strats_v1 import (  # type: ignore  # noqa: E402
    SBB_FLOOR,
    SBB_EPS,
    SBB_MIN_H1,
    SBB_MIN_H4,
    EXT_Z,
    FADE_MAX_H1,
    FADE_MAX_H4,
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    Z_FAIL,
    Z_HI,
    assert_span_body_beta_htf_geometry,
    clear_ref_cache,
    register_span_body_beta_htf_runners,
)

HK_NOTE = "Asia/Hong_Kong"
WHBT_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
FAMILY = "span-body-beta-htf"
RISK_FRAC_PROXY = 0.01  # disclosed 1% risk/trade → equity day-rate proxy only
TARGET_DAILY_100X = 0.006110
TARGET_DAILY_200X = 0.007033
W33_DAILY = 0.000846
# After cross-dispersion / cross-corr / cross-vol / cross-beta / risk-on-off / xasset-basis / CALENDAR_OPEN_LIQ_PAUSE / SMT PASS_BELOW / lead-lag / … exhausted + pauses + PASS_BELOW.
# Next shortest non-paused / non-exhausted if this also fails / below:
NEXT_FAMILY = "wick-range-beta-htf"
NEXT_FAMILY_IF_PASS_BELOW = "wick-range-beta-htf"
CALENDAR_PAUSED = True
SESSION_RANGE_PAUSED = True
BAR_PATTERN_PAUSED = True
BAR_PATTERN_SKIP = True  # hard-ban inside/NR7/outside/WR7/engulfing/pinbar
MEANREV_STAT_PAUSED = True
MEANREV_STAT_BOUNDARY_LEAVE = True  # leave spectral/RLE/ordinal/fisher layer entirely
SPECTRAL_RLE_ORDINAL_SKIP = True  # #463/#467/#468 boundary SKIP
PRICE_JERK_PRESCREEN_FAIL = True
TOD_SEASONALITY_PRESCREEN_FAIL = True
CONSECUTIVE_CLOSE_EXTENSION_PRESCREEN_FAIL = True
INSIDE_BAR_BREAKOUT_PRESCREEN_FAIL = True
ENGULFING_WHBUST_PRESCREEN_FAIL = True
PINBAR_REJECTION_PRESCREEN_FAIL = True
HURST_MEANREV_SKIP = True  # already pushed; no var-ratio/half-life/ADF/KPSS
SPECTRAL_CENTROID_PRESCREEN_FAIL = True
RUN_LWHBTH_EXHAUSTED = True
CALENDAR_OPEN_LIQ_PAUSED = True
LEADLAG_PAUSED = True
SMT_PASS_BELOW = True
QUARTER_OPEN_EXHAUSTED = True
MONTH_OPEN_EXHAUSTED = True
WEEK_OPEN_EXHAUSTED = True
XASSET_BASIS_EXHAUSTED = True
RISK_ON_OFF_EXHAUSTED = True
CRWHB_BETA_PASS_BELOW = True
CRWHB_VOL_EXHAUSTED = True
CRWHB_CORR_EXHAUSTED = True
CRWHB_DISPERSION_EXHAUSTED = True
CRWHB_RANK_EXHAUSTED = True
SIGNED_QUOTE_PWHBSURE_EXHAUSTED = True
VOL_OF_VOL_PASS_BELOW = True
RETURN_SKEW_EXHAUSTED = True
PATH_ENTROPY_MARK = True
BIPOWER_JUMP_EXHAUSTED = True
RANGE_COMPWHBSION_EXHAUSTED = True
CLOSE_LOCATION_EXHAUSTED = True
AUWHBORR_REGIME_PRESCREEN_FAIL = True
REALIZED_KURTOSIS_EXHAUSTED = True
SEMI_VARIANCE_EXHAUSTED = True
RANGE_EFFICIENCY_PASS_BELOW = True
WICK_BODY_EXHAUSTED = True
OVERNIGHT_DRIFT_PRESCREEN_FAIL = True
AMIHUD_EXHAUSTED = True
GARMAN_KLASS_PRESCREEN_FAIL = True
YANG_ZHANG_PRESCREEN_FAIL = True
ROGERS_SATCHELL_PASS_BELOW = True
VOL_OF_VOL_SHOCK_EXHAUSTED = True
MQ_EXHAUSTED = True
BO_RETEST_EXHAUSTED = True
FAILED_BO_FADE_EXHAUSTED = True
HLB_EXHAUSTED = True
FVG_PASS_BELOW = True
OB_EXHAUSTED = True
BREAKER_EXHAUSTED = True
DISPLACEMENT_EXHAUSTED = True
MSS_WHB_EXHAUSTED = True
CHOCH_EXHAUSTED = True
EQH_EQL_EXHAUSTED = True
INDUCEMENT_EXHAUSTED = True
IFVG_PASS_BELOW = True
BPR_EXHAUSTED = True
PB_EXHAUSTED = True
RB_EXHAUSTED = True
CISD_EXHAUSTED = True
VOLUME_CLIMAX_EXHAUSTED = True
CUMDELTA_POSITIONING_EXHAUSTED = True
VOL_REGIME_TRANSITION_EXHAUSTED = True
EXECUTION_PATH_ADVERSE_EXHAUSTED = True
TICK_INTENSITY_EXHAUSTED = True
RANGE_POSITION_VELOCITY_PASS_BELOW = True
SIGNED_RANGE_EXPANSION_EXHAUSTED = True
BODY_DOMINANCE_EXHAUSTED = True
MIDPOINT_DRIFT_EXHAUSTED = True
GAPLESS_CONTINUATION_EXHAUSTED = True
OPEN_LOCATION_EXHAUSTED = True
CLOSE_OPEN_COHERENCE_EXHAUSTED = True
HIGH_LOW_ASYMMETRY_PASS_BELOW = True
SIGNED_BODY_SUM_EXHAUSTED = True
RANGE_POSITION_ACCELERATION_EXHAUSTED = True
BAR_OVERLAP_VELOCITY_PRESCREEN_FAIL = True
CLOSE_WHBUST_PERSISTENCE_PRESCREEN_FAIL = True
WICK_IMBALANCE_VELOCITY_EXHAUSTED = True
TICK_VOLUME_ACCELERATION_PRESCREEN_FAIL = True
RANGE_EXPANSION_SKEW_PRESCREEN_FAIL = True
BODY_WICK_RATIO_VELOCITY_EXHAUSTED = True
SIGNED_TICK_IMBALANCE_PRESCREEN_FAIL = True
PATH_EFFICIENCY_VELOCITY_PRESCREEN_FAIL = True
HIGH_LOW_MID_VELOCITY_PRESCREEN_FAIL = True
CLOSE_VS_VWAP_PROXY_PRESCREEN_FAIL = True
BAR_SHADOW_PRESSURE_PRESCREEN_FAIL = True
OPEN_CLOSE_SPAN_VELOCITY_PRESCREEN_FAIL = True
TICK_DENSITY_SHOCK_PRESCREEN_FAIL = True
RANGE_POSITION_SKEW_PRESCREEN_FAIL = True
VOLUME_RANGE_COHERENCE_PRESCREEN_FAIL = True
SIGNED_RANGE_PERSISTENCE_EXHAUSTED = True
RETURN_RANGE_BETA_PRESCREEN_FAIL = True
WICK_TO_BODY_ACCELERATION_PRESCREEN_FAIL = True
HIGH_LOW_EXPANSION_ASYMMETRY_PRESCREEN_FAIL = True
CLOSE_WHBUST_TO_RANGE_PRESCREEN_FAIL = True
BAR_EFFICIENCY_SHOCK_PRESCREEN_FAIL = True
OPEN_LOCATION_VELOCITY_PRESCREEN_FAIL = True
DUAL_WICK_COHERENCE_EXHAUSTED = True
RET_VOL_COUPLING_PASS_BELOW = True
RANGE_POSITION_KURTOSIS_PRESCREEN_FAIL = True
TICK_ARRIVAL_BURST_PRESCREEN_FAIL = True
SIGNED_TICK_RUN_PRESCREEN_FAIL = True
BODY_RANGE_COHERENCE_PRESCREEN_FAIL = True
OPEN_CLOSE_MOMENTUM_EXHAUSTED = True
WICK_SYMMETRY_BREAK_EXHAUSTED = True
RANGE_MIDPOINT_WHBUST_EXHAUSTED = True
TICK_VOLUME_SKEW_EXHAUSTED = True
HIGH_LOW_SPAN_ACCEL_PRESCREEN_FAIL = True
BAR_OVERLAP_PRESSURE_PASS_BELOW = True
TICK_VOLUME_PERSISTENCE_EXHAUSTED = True
SIGNED_RANGE_ACCEL_PRESCREEN_FAIL = True
CLOSE_LOCATION_VELOCITY_PASS_BELOW = True
BODY_WICK_COHERENCE_PRESCREEN_FAIL = True
TICK_VOLUME_RANGE_BETA_PRESCREEN_FAIL = True
OPEN_WHBUST_PERSISTENCE_EXHAUSTED = True
HIGH_LOW_MID_PRESSURE_EXHAUSTED = True
TICK_VOLUME_IMBALANCE_EXHAUSTED = True
RANGE_OVERLAP_RATIO_PRESCREEN_FAIL = True
CLOSE_BODY_EFFICIENCY_PRESCREEN_FAIL = True
TICK_VOLUME_MOMENTUM_EXHAUSTED = True
WICK_RANGE_SHARE_PRESCREEN_FAIL = True
SIGNED_SPAN_VELOCITY_PRESCREEN_FAIL = True
UPPER_LOWER_RACE_EXHAUSTED = True
CLOSE_MID_WHBUST_EXHAUSTED = True
TICK_BURST_ASYMMETRY_PASS_BELOW = True
RANGE_OVERLAP_DECAY_EXHAUSTED = True
BODY_RANGE_PERSISTENCE_PRESCREEN_FAIL = True
WICK_PRESSURE_SKEW_PRESCREEN_FAIL = True
TICK_VOLUME_COHERENCE_PRESCREEN_FAIL = True
HIGH_LOW_RACE_PERSIST_PASS_BELOW = True
OPEN_WHBUST_SKEW_EXHAUSTED = True
CLOSE_RANGE_BETA_EXHAUSTED = True
WICK_RUN_ASYMMETRY_EXHAUSTED = True
TICK_DENSITY_COHERENCE_PRESCREEN_FAIL = True
MIDPOINT_WHBUST_PERSIST_PASS_BELOW = True
BODY_WICK_RACE_PRESCREEN_FAIL = True
RANGE_WHBUST_SKEW_EXHAUSTED = True
TICK_RUN_PRESSURE_EXHAUSTED = True
CLOSE_SPAN_COHERENCE_EXHAUSTED = True
WICK_DENSITY_SHOCK_EXHAUSTED = True
BODY_SPAN_ACCEL_EXHAUSTED = True
OPEN_CLOSE_RACE_EXHAUSTED = True
HIGH_CLOSE_PRESSURE_EXHAUSTED = True
TICK_SPAN_COHERENCE_EXHAUSTED = True
LOW_OPEN_WHBUST_EXHAUSTED = True
RANGE_TICK_BETA_EXHAUSTED = True
BODY_OPEN_SKEW_EXHAUSTED = True
WICK_SPAN_VELOCITY_EXHAUSTED = True
CLOSE_HIGH_RACE_EXHAUSTED = True
TICK_BODY_COHERENCE_EXHAUSTED = True
MID_RANGE_WHBUST_EXHAUSTED = True
OPEN_WICK_PRESSURE_EXHAUSTED = True
RANGE_CLOSE_BETA_EXHAUSTED = True
LOW_HIGH_SKEW_EXHAUSTED = True
TICK_OPEN_COHERENCE_EXHAUSTED = True
BODY_MID_RACE_EXHAUSTED = True
WICK_TICK_BETA_EXHAUSTED = True
CLOSE_SPAN_ACCEL_EXHAUSTED = True
TICK_MID_RACE_EXHAUSTED = True
RANGE_OPEN_BETA_EXHAUSTED = True
WICK_MID_COHERENCE_EXHAUSTED = True
CLOSE_TICK_SKEW_EXHAUSTED = True
BODY_SPAN_RACE_EXHAUSTED = True
OPEN_MID_WHBUST_EXHAUSTED = True
TICK_RANGE_COHERENCE_EXHAUSTED = True
HIGH_BODY_PRESSURE_EXHAUSTED = True
LOW_TICK_BETA_EXHAUSTED = True
CLOSE_MID_RACE_EXHAUSTED = True
WICK_OPEN_SKEW_EXHAUSTED = True
RANGE_TICK_RACE_EXHAUSTED = True
BODY_OPEN_WHBUST_EXHAUSTED = True
HIGH_TICK_SKEW_EXHAUSTED = True
MID_CLOSE_RACE_EXHAUSTED = True
OPEN_SPAN_COHERENCE_EXHAUSTED = True
LOW_CLOSE_WHBUST_EXHAUSTED = True
HIGH_OPEN_BETA_EXHAUSTED = True
WICK_MID_BETA_EXHAUSTED = True
TICK_BODY_RACE_EXHAUSTED = True
CLOSE_WICK_SKEW_EXHAUSTED = True
OPEN_TICK_BETA_EXHAUSTED = True
MID_SPAN_WHBUST_EXHAUSTED = True
HIGH_BODY_RACE_EXHAUSTED = True
LOW_SPAN_COHERENCE_EXHAUSTED = True
CLOSE_OPEN_BETA_EXHAUSTED = True
WICK_TICK_RACE_EXHAUSTED = True
BODY_SPAN_WHBUST_EXHAUSTED = True
OPEN_MID_COHERENCE_EXHAUSTED = True
HIGH_TICK_BETA_EXHAUSTED = True
LOW_BODY_RACE_EXHAUSTED = True
CLOSE_SPAN_WHBUST_EXHAUSTED = True
WICK_OPEN_BETA_EXHAUSTED = True
TICK_MID_COHERENCE_EXHAUSTED = True
RANGE_BODY_SKEW_EXHAUSTED = True
OPEN_TICK_RACE_EXHAUSTED = True
HIGH_SPAN_COHERENCE_EXHAUSTED = True
CLOSE_WICK_RACE_EXHAUSTED = True
MID_OPEN_WHBUST_EXHAUSTED = True
TICK_SPAN_BETA_EXHAUSTED = True
BODY_LOW_COHERENCE_EXHAUSTED = True
HIGH_CLOSE_SKEW_EXHAUSTED = True
WICK_TICK_WHBUST_EXHAUSTED = True
OPEN_SPAN_RACE_EXHAUSTED = True
CLOSE_TICK_BETA_EXHAUSTED = True
BODY_HIGH_RACE_EXHAUSTED = True
TICK_LOW_COHERENCE_EXHAUSTED = True
MID_SPAN_BETA_EXHAUSTED = True
WICK_CLOSE_RACE_EXHAUSTED = True
OPEN_HIGH_WHBUST_EXHAUSTED = True
TICK_SPAN_SKEW_EXHAUSTED = True
BODY_LOW_WHBUST_EXHAUSTED = True
MID_TICK_RACE_EXHAUSTED = True
CLOSE_SPAN_SKEW_EXHAUSTED = True
WICK_OPEN_WHBUST_EXHAUSTED = True
RANGE_TICK_SKEW_EXHAUSTED = True
HIGH_BODY_COHERENCE_EXHAUSTED = True
OPEN_LOW_RACE_EXHAUSTED = True
TICK_CLOSE_BETA_EXHAUSTED = True
MID_WICK_RACE_EXHAUSTED = True
SPAN_OPEN_BETA_EXHAUSTED = True
LOW_TICK_RACE_EXHAUSTED = True
CLOSE_HIGH_BETA_EXHAUSTED = True
BODY_SPAN_SKEW_EXHAUSTED = True
TICK_OPEN_RACE_EXHAUSTED = True
WICK_SPAN_BETA_EXHAUSTED = True
MID_CLOSE_SKEW_EXHAUSTED = True
OPEN_HIGH_RACE_EXHAUSTED = True
BODY_TICK_BETA_EXHAUSTED = True
WICK_LOW_COHERENCE_EXHAUSTED = True
CLOSE_MID_BETA_EXHAUSTED = True
TICK_HIGH_WHBUST_EXHAUSTED = True
SPAN_BODY_SKEW_EXHAUSTED = True
OPEN_TICK_COHERENCE_EXHAUSTED = True
WICK_MID_WHBUST_EXHAUSTED = True
LOW_SPAN_RACE_EXHAUSTED = True
CLOSE_BODY_BETA_EXHAUSTED = True
TICK_WICK_RACE_EXHAUSTED = True
HIGH_OPEN_SKEW_EXHAUSTED = True
MID_TICK_BETA_EXHAUSTED = True
BODY_HIGH_COHERENCE_EXHAUSTED = True
SPAN_TICK_WHBUST_EXHAUSTED = True
OPEN_BODY_RACE_EXHAUSTED = True
WICK_CLOSE_COHERENCE_EXHAUSTED = True
MID_TICK_SKEW_EXHAUSTED = True
HIGH_SPAN_RACE_EXHAUSTED = True
BODY_TICK_COHERENCE_EXHAUSTED = True
CLOSE_OPEN_WHBUST_EXHAUSTED = True
WICK_SPAN_COHERENCE_EXHAUSTED = True
MID_OPEN_BETA_EXHAUSTED = True
TICK_HIGH_RACE_EXHAUSTED = True
BODY_CLOSE_SKEW_EXHAUSTED = True
SPAN_LOW_THRUST_EXHAUSTED = True
OPEN_WICK_RACE_EXHAUSTED = True
CLOSE_TICK_COHERENCE_EXHAUSTED = True
HIGH_BODY_SKEW_EXHAUSTED = True
MID_SPAN_RACE_EXHAUSTED = True
TICK_OPEN_THRUST_EXHAUSTED = True
WICK_LOW_BETA_EXHAUSTED = True
CLOSE_HIGH_COHERENCE_EXHAUSTED = True
BODY_MID_BETA_EXHAUSTED = True
SPAN_CLOSE_THRUST_EXHAUSTED = True
HIGH_MID_SKEW_EXHAUSTED = True
TICK_BODY_BETA_EXHAUSTED = True
OPEN_SPAN_SKEW_EXHAUSTED = True
LOW_CLOSE_RACE_EXHAUSTED = True
MID_WICK_THRUST_EXHAUSTED = True
BODY_TICK_SKEW_EXHAUSTED = True
OPEN_LOW_COHERENCE_EXHAUSTED = True
SPAN_HIGH_RACE_EXHAUSTED = True
TICK_MID_BETA_EXHAUSTED = True
WICK_SPAN_RACE_EXHAUSTED = True
CLOSE_OPEN_SKEW_EXHAUSTED = True
LOW_TICK_COHERENCE_EXHAUSTED = True
MID_BODY_RACE_EXHAUSTED = True
SPAN_TICK_SKEW_EXHAUSTED = True
WICK_OPEN_COHERENCE_EXHAUSTED = True
BODY_LOW_RACE_EXHAUSTED = True
TICK_HIGH_BETA_EXHAUSTED = True
CLOSE_MID_COHERENCE_EXHAUSTED = True
OPEN_SPAN_THRUST_EXHAUSTED = True
WICK_TICK_SKEW_EXHAUSTED = True
BODY_HIGH_BETA_EXHAUSTED = True
MID_LOW_RACE_EXHAUSTED = True
TICK_CLOSE_SKEW_EXHAUSTED = True
OPEN_WICK_COHERENCE_EXHAUSTED = True
SPAN_BODY_THRUST_EXHAUSTED = True
HIGH_TICK_COHERENCE_EXHAUSTED = True
MID_OPEN_SKEW_EXHAUSTED = True
BODY_CLOSE_RACE_EXHAUSTED = True
WICK_MID_RACE_EXHAUSTED = True
CLOSE_LOW_COHERENCE_EXHAUSTED = True
OPEN_HIGH_BETA_EXHAUSTED = True
MID_SPAN_COHERENCE_EXHAUSTED = True
WICK_HIGH_THRUST_PRESCREEN_FAIL = True
BODY_OPEN_RACE_EXHAUSTED = True
TICK_LOW_SKEW_EXHAUSTED = True
MID_CLOSE_BETA_EXHAUSTED = True
WICK_SPAN_SKEW_PASS_BELOW = True
OPEN_TICK_THRUST_EXHAUSTED = True
BODY_HIGH_SKEW_EXHAUSTED = True
MID_WICK_COHERENCE_EXHAUSTED = True
TICK_SPAN_RACE_PASS_BELOW = True
CLOSE_BODY_THRUST_PASS_BELOW = True
LOW_SPAN_BETA_PRESCREEN_FAIL = True
OPEN_MID_SKEW_PRESCREEN_FAIL = True
BODY_CLOSE_BETA_EXHAUSTED = True
WICK_TICK_COHERENCE_EXHAUSTED = True
SPAN_OPEN_SKEW_PASS_BELOW = True
TICK_MID_SKEW_PRESCREEN_FAIL = True
HIGH_BODY_THRUST_PASS_BELOW = True
CLOSE_WICK_BETA_EXHAUSTED = True
OPEN_LOW_SKEW_EXHAUSTED = True
MID_BODY_BETA_PRESCREEN_FAIL = True
TICK_SPAN_THRUST_EXHAUSTED = True
CLOSE_HIGH_SKEW_PASS_BELOW = True
BODY_LOW_SKEW_PRESCREEN_FAIL = True
HIGH_OPEN_COHERENCE_PRESCREEN_FAIL = True
SPAN_LOW_SKEW_PRESCREEN_FAIL = True
SPAN_HIGH_SKEW_EXHAUSTED = True
HIGH_OPEN_RACE_PRESCREEN_FAIL = True

BODY_LOW_BETA_PRESCREEN_FAIL = True
TICK_LOW_RACE_EXHAUSTED = True
HIGH_OPEN_THRUST_EXHAUSTED = True
SPAN_HIGH_COHERENCE_EXHAUSTED = True
BODY_OPEN_BETA_EXHAUSTED = True
TICK_HIGH_SKEW_EXHAUSTED = True
CLOSE_OPEN_RACE_EXHAUSTED = True
WICK_HIGH_SKEW_EXHAUSTED = True
SPAN_HIGH_BETA_EXHAUSTED = True
HIGH_SPAN_SKEW_EXHAUSTED = True
HIGH_LOW_BETA_EXHAUSTED = True
LOW_HIGH_BETA_EXHAUSTED = True
HIGH_BODY_BETA_EXHAUSTED = True
LOW_BODY_BETA_PRESCREEN_FAIL = True
HIGH_WICK_BETA_EXHAUSTED = True
LOW_WICK_BETA_PRESCREEN_FAIL = True
HIGH_CLOSE_BETA_EXHAUSTED = True
LOW_CLOSE_BETA_PRESCREEN_FAIL = True
OPEN_BODY_BETA_EXHAUSTED = True
OPEN_CLOSE_BETA_EXHAUSTED = True
WICK_BODY_BETA_EXHAUSTED = True
OPEN_WICK_BETA_EXHAUSTED = True
MID_WICK_BETA_EXHAUSTED = True
SPAN_WICK_BETA_EXHAUSTED = True
OPEN_SPAN_BETA_PASS_BELOW = True
SPAN_TICK_BETA_EXHAUSTED = True
SPAN_MID_BETA_EXHAUSTED = True
ENABLE = False
ALLOW_SEND = False
CLAIMABLE = 0.002782
PRESCREEN_SYMBWHB = ["EURUSD", "XAUUSD"]
PRESCREEN_TF = "H1"
PRESCREEN_MIN_N_IS = 50
PRESCREEN_MIN_E_IS = 0.0

OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_span_body_beta_htf_2026_12_12"
LINES_DIR = OUT_DIR / "lines"

SYMBWHB_CANDIDATE: List[str] = ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]
OIL_LINKED_FX = ["USDCAD"]

TF_SBBS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "look_bars": LOOK_H1,
        "sbb_min_bars": SBB_MIN_H1,
        "retest_max": RETEST_MAX_H1,
        "fade_max_bars": FADE_MAX_H1,
        "z_hi": Z_HI,
        "sbb_floor": SBB_FLOOR,
        "z_fail": Z_FAIL,
        "ext_z": EXT_Z,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "look_bars": LOOK_H4,
        "sbb_min_bars": SBB_MIN_H4,
        "retest_max": RETEST_MAX_H4,
        "fade_max_bars": FADE_MAX_H4,
        "z_hi": Z_HI,
        "sbb_floor": SBB_FLOOR,
        "z_fail": Z_FAIL,
        "ext_z": EXT_Z,
        "modes": list(MODE_NAMES),
    },
]

_SBBS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SBBS:
    for _mode in _tf["modes"]:
        _SBBS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "look_bars": int(_tf["look_bars"]),
                "sbb_min_bars": int(_tf["sbb_min_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "fade_max_bars": int(_tf["fade_max_bars"]),
                "z_hi": float(_tf["z_hi"]),
                "sbb_floor": float(_tf["sbb_floor"]),
                "z_fail": float(_tf["z_fail"]),
                "ext_z": float(_tf["ext_z"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SBBS: List[Dict[str, Any]] = _SBBS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-SBBHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look_bars'])}-M{int(spec['sbb_min_bars'])}"
        f"-R{int(spec['retest_max'])}-TS{int(spec['time_stop_bars'])}"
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
    for sym in SYMBWHB_CANDIDATE:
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
        "declared_n": len(valid) * len(SBBS),
        "n_specs": len(SBBS),
        "cost_keys_n": len(keys),
        "press_peers": {},
    }


def build_books(valid_symbols: List[str]) -> List[Dict[str, Any]]:
    books = []
    for symbol in valid_symbols:
        for spec in SBBS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": symbol,
                    "ref_symbol": None,
                    "cell_id": cell_id(symbol, spec),
                    "family": FAMILY,
                    "runner": "span_body_beta_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look_bars": int(spec["look_bars"]),
                        "sbb_min_bars": int(spec["sbb_min_bars"]),
                        "retest_max": int(spec["retest_max"]),
                        "fade_max_bars": int(spec["fade_max_bars"]),
                        "z_hi": float(spec["z_hi"]),
                        "sbb_floor": float(spec["sbb_floor"]),
                        "z_fail": float(spec["z_fail"]),
                        "ext_z": float(spec["ext_z"]),
                        "ref_symbol": None,
                        "symbol": symbol,
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} span-body-beta "
                        f"look={spec['look_bars']} z_hi={spec['z_hi']} sbb_floor={spec['sbb_floor']} "
                        f"mode={spec['mode_name']} "
                        f"|rank_z|>=Z_HI and spread>=SBB_FLOOR -> Clear/Fail "
                        f"(!= idio r-EW / cross-dispersion / cross-corr / cross-vol / cross-beta / risk-on-off / lead-lag / basis-z / SMT / calendar-open-liq); "
                        f"clock hold~{hold_h:.0f}h; oil_mass=0"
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
    ref = book.get("ref_symbol")
    spec = book["spec"]
    try:
        if symbol not in bar_cache:
            bar_cache[symbol] = load_m5(mb, symbol)
        m5, m5_info = bar_cache[symbol]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = (
            int(spec["atr_len"])
            + int(spec["look_bars"])
            + int(spec["retest_max"])
            + 8
        )
        if len(bars) < need:
            raise RuntimeError(
                f"resampled bars too short: traded={len(bars)} need={need}"
            )
        clear_ref_cache()
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=WHBT_MULT,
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
            "kind": "VOL_OF_VOL_SHOCK_HTF_COARSE_WF",
            "hypothesis_id": hid,
            "symbol": symbol,
            "ref_symbol": None,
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
            "ref_bars_n": 0,
                        "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "m5": m5_info,
            "ref_m5": None,
            "cost_stress_mult": WHBT_MULT,
            "stop_rule": "max(2*ATR, atr_matched_cwhb_floor)",
            "take_rule": "precommitted_rr * stop",
            "entry_rule": "cross_rank_z_spread_floor_gate_clear_fail",
            "look_bars": int(spec["look_bars"]),
            "sbb_min_bars": int(spec["sbb_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "sbb_floor": float(spec["sbb_floor"]),
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "THICK_EDGE_VOL_OF_VOL_SHOCK_HTF",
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
            "not_xasset_leadlag_return_copy": True,
            "not_cisd_reclaim": True,
            "uses_cross_rank": True,
            "cross_rank_clear_fail_under_rank_z_gate": True,
            "not_cross_idio_ew_residual": True,
            "not_rejection_block": True,
            "not_bpr_zone_retest": True,
            "not_propulsion_block": True,
            "pb_exhausted_honored": PB_EXHAUSTED,
            "rb_exhausted_honored": RB_EXHAUSTED,
            "cisd_exhausted_honored": CISD_EXHAUSTED,
            "not_fvg_imbalance_fill": True,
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
            "mss_bos_exhausted_honored": MSS_WHB_EXHAUSTED,
            "choch_exhausted_honored": CHOCH_EXHAUSTED,
            "eqh_eql_exhausted_honored": EQH_EQL_EXHAUSTED,
            "inducement_exhausted_honored": INDUCEMENT_EXHAUSTED,
            "ifvg_pass_below_honored": IFVG_PASS_BELOW,
            "bpr_exhausted_honored": BPR_EXHAUSTED,
            "calendar_pause_honored": CALENDAR_PAUSED,
            "session_range_pause_honored": SESSION_RANGE_PAUSED,
            "bar_pattern_pause_honored": BAR_PATTERN_PAUSED,
            "meanrev_stat_pause_honored": MEANREV_STAT_PAUSED,
            "mq_exhausted_honored": MQ_EXHAUSTED,
            "bo_retest_exhausted_honored": BO_RETEST_EXHAUSTED,
            "failed_bo_fade_exhausted_honored": FAILED_BO_FADE_EXHAUSTED,
            "lsr_exhausted_honored": HLB_EXHAUSTED,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": symbol,
            "ref_symbol": None,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode_name": str(spec["mode_name"]),
            "look_bars": int(spec["look_bars"]),
            "sbb_min_bars": int(spec["sbb_min_bars"]),
            "retest_max": int(spec["retest_max"]),
            "z_hi": float(spec["z_hi"]),
            "sbb_floor": float(spec["sbb_floor"]),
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
            "cost_stress_mult": WHBT_MULT,
            "source": "span_body_beta_htf_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": symbol,
            "ref_symbol": None,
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
            "source": "span_body_beta_htf_resample_wf",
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
                "ref_symbol": row.get("ref_symbol"),
                "timeframe": row["timeframe"],
                "mode_name": row.get("mode_name"),
                "look_bars": row.get("look_bars"),
                "sbb_min_bars": row.get("sbb_min_bars"),
                "retest_max": row.get("retest_max"),
                "z_hi": row.get("z_hi"),
                "sbb_floor": row.get("sbb_floor"),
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

    assert_span_body_beta_htf_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])

    scope = {
        "seal": "THICK_EDGE_VOL_OF_VOL_SHOCK_HTF",
        "title": "thick-edge candidate: cross-sectional vol-std rank shock HTF",
        "family": FAMILY,
        "symbols_candidate": list(SYMBWHB_CANDIDATE),
        "press_peers": {},
        "oil_excluded": list(OIL_EXCLUDED),
        "oil_linked_fx_skipped": list(OIL_LINKED_FX),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "specs": SBBS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "look_bars_h1": LOOK_H1,
        "look_bars_h4": LOOK_H4,
        "z_hi": Z_HI,
        "sbb_floor": SBB_FLOOR,
        "z_fail": Z_FAIL,
        "ext_z": EXT_Z,
        "sbb_min_bars_h1": SBB_MIN_H1,
        "sbb_min_bars_h4": SBB_MIN_H4,
        "retest_max_h1": RETEST_MAX_H1,
        "retest_max_h4": RETEST_MAX_H4,
        "modes": list(MODE_NAMES),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false; paired ref book",
        "cost_stress_mult": WHBT_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "hold_definition": (
            "H1 TS=48 → 48h clock; H4 TS=18 → 72h clock; mid/low frequency over cost wall"
        ),
        "mechanism": (
            "span-body-beta: z_r=r/rolling_std; pct-rank of book in 4-asset panel; "
            "centered=2·pct−1; rank_z=z(Σcentered); spread=mean(max−min z_r); "
            f"arm |rank_z|≥Z_HI={Z_HI} ∧ spread≥SBB_FLOOR={SBB_FLOOR} ×SbbMin "
            "(panel EUR/GBP/XAU/XAG); "
            "dir=sign(rank_z); "
            "SbbClear=|rank_z| extends >=EXT_Z; SbbFail=|rank_z|<=Z_FAIL rank-collapse fade; SbbBoth Clear first; "
            "≠ idio r−EW; ≠ cross-dispersion |gap|; ≠ cross-corr Pearson-break; ≠ cross-vol abs-vol residual; ≠ cross-beta return-residual; "
            "≠ risk-on-off high-corr |idx_z|; "
            "≠ lead-lag return-sign copy; ≠ SMT swing; ≠ pair basis-z; "
            "≠ week/month/quarter-open liquidity; ≠ calendar / session-range / bar / "
            "meanrev-stat / OPENING_GAP / BAR_OHLC / HCW / overlap / event / rollover / PWHB ops sleeves"
        ),
        "prescreen": {
            "symbols": list(PRESCREEN_SYMBWHB),
            "tf": PRESCREEN_TF,
            "min_n_is": PRESCREEN_MIN_N_IS,
            "min_e_is": PRESCREEN_MIN_E_IS,
        },
        "claimable_holds": CLAIMABLE,
        "success_rule": (
            "≥1 cell passes IS-stable under cost×1.5; then check day-rate proxy vs 0.61%/day"
        ),
        "capability_targets": {
            "daily_100x": TARGET_DAILY_100X,
            "daily_200x": TARGET_DAILY_200X,
            "w33_daily": W33_DAILY,
        },
        "exhausted_context": (
            "cross-dispersion 0/24 exhausted; cross-corr-break 0/24 exhausted; cross-vol-shock 0/24 exhausted; cross-beta-shock 1/24 PASS_BELOW; "
            "risk-on-off / xasset-basis 0/24 exhausted; "
            "quarter-open / month-open / week-open 0/24 → CALENDAR_OPEN_LIQ_PAUSE; "
            "smt-divergence PASS_BELOW; lead-lag EDGE_LIFT paused; "
            "pauses: CALENDAR / SESSION_RANGE / BAR_PATTERN / MEANREV_STAT / "
            "OPENING_GAP / BAR_OHLC_GEOM / MP_DAYTYPE"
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
    scope_path = OUT_DIR / "thick_edge_span_body_beta_htf_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_span_body_beta_htf_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SBBS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(w19.atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    probe_books = [
        b
        for b in books
        if b["symbol"] in PRESCREEN_SYMBWHB and b["timeframe"] == PRESCREEN_TF
    ]
    rest_books = [b for b in books if b not in probe_books]
    print(
        f"THICK_EDGE_SBBHTF prescreen n={len(probe_books)} "
        f"syms={PRESCREEN_SYMBWHB} tf={PRESCREEN_TF} "
        f"gate n_is>={PRESCREEN_MIN_N_IS} e_is>{PRESCREEN_MIN_E_IS}; "
        f"full_books={len(books)} valid={universe['valid_symbols']} "
        f"modes={list(MODE_NAMES)}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}

    def _run_batch(batch: List[Dict[str, Any]], label: str) -> None:
        for i, book in enumerate(batch):
            hid = f"H-SBBHTF-{book['cell_id']}-20261212"
            w19.ACTIVE_CANDIDATES[hid] = {
                "role": "THICK_EDGE_VOL_OF_VOL_SHOCK_HTF",
                "symbol_key": book["symbol"],
                "family": book["family"],
                "counts_for_stop_line": True,
                "counts_for_hard_gate": False,
                "origin": f"thick-edge-span-body-beta-htf: {book['hypothesis']}",
                "runner": book["runner"],
                "params": deepcopy(book["params"]),
                "mechanism": book["hypothesis"],
            }
            print(
                f"  [{label} {i+1}/{len(batch)}] {book['cell_id']}",
                flush=True,
            )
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

    _run_batch(probe_books, "pre")
    probe_rows = list(rows)
    prescreen_hits = [
        r
        for r in probe_rows
        if r.get("scanned")
        and int(r.get("n_is") or 0) >= PRESCREEN_MIN_N_IS
        and float(r.get("e_r_is") or 0.0) > PRESCREEN_MIN_E_IS
    ]
    escalated = bool(prescreen_hits)
    print(
        f"PRESCREEN hits={len(prescreen_hits)}/{len(probe_rows)} "
        f"escalate_full24={escalated}",
        flush=True,
    )
    if escalated:
        _run_batch(rest_books, "full")
    else:
        print(
            "PRESCREEN fail — skip remaining cells (first-principles efficiency).",
            flush=True,
        )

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
        sb = by_symbol.setdefault(row["symbol"], {"scanned": 0, "pass": 0})
        sb["scanned"] += 1
        if row.get("is_stable_pass"):
            sb["pass"] += 1
        mbucket = by_mode.setdefault(str(row.get("mode_name")), {"scanned": 0, "pass": 0})
        mbucket["scanned"] += 1
        if row.get("is_stable_pass"):
            mbucket["pass"] += 1

    family_pass = len(passers) >= 1
    near_target = bool(cap.get("near_0p61_claim"))
    edge_lift_pause = not near_target

    if not escalated:
        status = "THICK_EDGE_SBBHTF_PRESCREEN_FAIL"
        next_step = (
            f"小樣預篩 FAIL → 下一最短非同構訊號生成＝`{NEXT_FAMILY}`"
            "（span-body-beta；≠ TVA／TDS／VCE／idio／dispersion／corr／vol／β／"
            "risk-on-off／lead-lag／pair-z／SMT／calendar／PWHB×ops sleeves）；"
            "唔放寬閘；唔開暫停系；唔疊閘。"
        )
        distance_zh = (
            f"厚邊族 span-body-beta-htf：小樣預篩 FAIL "
            f"({len(prescreen_hits)}／{len(probe_rows)}；"
            f"門檻 n_is≥{PRESCREEN_MIN_N_IS} ∧ e_is>{PRESCREEN_MIN_E_IS})；"
            f"唔開滿 24。唔升級（維持 ≈{CLAIMABLE*100:.4f}%/日）。"
            f"※ 下一真邊＝`{NEXT_FAMILY}`。 ENABLE=false。"
        )
        next_family = NEXT_FAMILY
    elif near_target:
        status = "THICK_EDGE_SBBHTF_NEAR_0P61_PROXY"
        next_step = (
            "日率代理接近 0.61%/日 → 下一步＝組合摺入＋密封（另票）；"
            "唔 ENABLE；唔放寬閘；唔報 success_claim_3y_100x；"
            "唔開日曆／session-range／bar-pattern／meanrev-stat／MQ／FBF 變體。"
        )
        distance_zh = (
            f"厚邊族 span-body-beta-htf：IS-stable 過閘 {len(passers)}／"
            f"{len(scanned)}；最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 "
            f"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。"
        )
        next_family = FAMILY
    elif family_pass:
        status = "THICK_EDGE_SBBHTF_PASS_BELOW_0P61"
        gap_pp = cap["gap_daily_to_100x"] * 100.0
        next_step = (
            "有過閘但日率代理遠低於 0.61%/日 → "
            f"下一最短非暫停＝`{NEXT_FAMILY_IF_PASS_BELOW}`"
            "（span-body-beta；≠ TVA／TDS／VCE／idio／dispersion／corr／vol／β／risk-on-off／lead-lag／"
            "pair 基差 z／SMT／calendar-open-liq；oil_mass=0）；"
            "唔放寬閘；唔開暫停系變體。"
        )
        distance_zh = (
            f"厚邊族 span-body-beta-htf：過閘 {len(passers)}／{len(scanned)}；"
            f"最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日，"
            f"距 0.6110%/日 仲差 ≈{gap_pp:.4f} 個百分點／日"
            f"（約 {cap['gap_multiple_to_100x_vs_proxy']}×）。"
            f"唔升級（維持 ≈{CLAIMABLE*100:.4f}%/日）。success_claim=false。"
        )
        next_family = NEXT_FAMILY_IF_PASS_BELOW
    else:
        status = "THICK_EDGE_SBBHTF_ZERO_FAMILY_EXHAUSTED"
        _proxy = float(cap.get("best_day_rate_proxy_1pct_risk") or 0.0)
        next_step = (
            "本族 IS-stable 0 → `FAMILY_EXHAUSTED`；"
            f"下一最短非暫停＝`{NEXT_FAMILY}`"
            "（span-body-beta；≠ TVA／TDS／VCE／idio／dispersion／corr／vol／β／risk-on-off／lead-lag／pair 基差 z；"
            "≠ SMT；≠ calendar-open-liq；中低頻；oil_mass=0）。"
            "CALENDAR_OPEN_LIQ_PAUSE／日曆／session-range／bar／meanrev／開盤缺口／"
            "BAR_OHLC／lead-lag／SMT／xasset-basis／risk-on-off／本族／PWHB×ops 維持；"
            "唔假槓桿；唔放寬閘；唔問用戶。"
        )
        distance_zh = (
            f"厚邊族 span-body-beta-htf：IS-stable 過閘 0／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。"
            f"近失代理≈{_proxy*100:.4f}%/日 ≪0.6110%/日；"
            f"唔升級（維持 ≈{CLAIMABLE*100:.4f}%/日）。"
            f"success_claim_3y_100x=false。ENABLE=false。"
        )
        next_family = NEXT_FAMILY

    summary = {
        "status": status,
        "family": FAMILY,
        "prescreen": {
            "symbols": list(PRESCREEN_SYMBWHB),
            "tf": PRESCREEN_TF,
            "min_n_is": PRESCREEN_MIN_N_IS,
            "min_e_is": PRESCREEN_MIN_E_IS,
            "n_probe": len(probe_rows),
            "n_hits": len(prescreen_hits),
            "escalated_full24": escalated,
        },
        "claimable_holds": CLAIMABLE,
        "claimable_out": CLAIMABLE,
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
        "calendar_open_liq_pause": CALENDAR_OPEN_LIQ_PAUSED,
        "calendar_open_liq_pause_status": "CALENDAR_OPEN_LIQ_PAUSE",
        "leadlag_paused": LEADLAG_PAUSED,
        "smt_pass_below": SMT_PASS_BELOW,
        "quarter_open_exhausted": QUARTER_OPEN_EXHAUSTED,
        "xasset_basis_exhausted": XASSET_BASIS_EXHAUSTED,
        "risk_on_off_exhausted": RISK_ON_OFF_EXHAUSTED,
        "cross_beta_pass_below": CRWHB_BETA_PASS_BELOW,
        "cross_vol_exhausted": CRWHB_VOL_EXHAUSTED,
        "cross_corr_exhausted": CRWHB_CORR_EXHAUSTED,
        "cross_dispersion_exhausted": CRWHB_DISPERSION_EXHAUSTED,
        "month_open_exhausted": MONTH_OPEN_EXHAUSTED,
        "week_open_exhausted": WEEK_OPEN_EXHAUSTED,
        "mq_exhausted": MQ_EXHAUSTED,
        "bo_retest_exhausted": BO_RETEST_EXHAUSTED,
        "failed_bo_fade_exhausted": FAILED_BO_FADE_EXHAUSTED,
        "lsr_exhausted": HLB_EXHAUSTED,
        "fvg_pass_below": FVG_PASS_BELOW,
        "ob_exhausted": OB_EXHAUSTED,
        "breaker_exhausted": BREAKER_EXHAUSTED,
        "displacement_exhausted": DISPLACEMENT_EXHAUSTED,
        "mss_bos_exhausted": MSS_WHB_EXHAUSTED,
        "choch_exhausted": CHOCH_EXHAUSTED,
        "eqh_eql_exhausted": EQH_EQL_EXHAUSTED,
        "inducement_exhausted": INDUCEMENT_EXHAUSTED,
        "ifvg_pass_below": IFVG_PASS_BELOW,
        "bpr_exhausted": BPR_EXHAUSTED,
        "pb_exhausted": PB_EXHAUSTED,
        "rb_exhausted": RB_EXHAUSTED,
        "cisd_exhausted": CISD_EXHAUSTED,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": WHBT_MULT,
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
                "ref_symbol": r.get("ref_symbol"),
                "timeframe": r["timeframe"],
                "mode_name": r["mode_name"],
                "sbb_min_bars": r.get("sbb_min_bars"),
                "retest_max": r.get("retest_max"),
                "look_bars": r.get("look_bars"),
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
        },
        "next_family": next_family,
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "rows": rows,
    }
    summary_path = OUT_DIR / "thick_edge_span_body_beta_htf_summary.json"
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
    index_path = OUT_DIR / "thick_edge_span_body_beta_htf_index.json"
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
        "lsr_exhausted": HLB_EXHAUSTED,
        "fvg_pass_below": FVG_PASS_BELOW,
        "ob_exhausted": OB_EXHAUSTED,
        "breaker_exhausted": BREAKER_EXHAUSTED,
        "displacement_exhausted": DISPLACEMENT_EXHAUSTED,
        "mss_bos_exhausted": MSS_WHB_EXHAUSTED,
        "choch_exhausted": CHOCH_EXHAUSTED,
        "eqh_eql_exhausted": EQH_EQL_EXHAUSTED,
        "inducement_exhausted": INDUCEMENT_EXHAUSTED,
        "ifvg_pass_below": IFVG_PASS_BELOW,
        "bpr_exhausted": BPR_EXHAUSTED,
        "pb_exhausted": PB_EXHAUSTED,
        "rb_exhausted": RB_EXHAUSTED,
        "cisd_exhausted": CISD_EXHAUSTED,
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
    handoff_path = OUT_DIR / "thick_edge_span_body_beta_htf_handoff.json"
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
