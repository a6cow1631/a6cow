"""
RESEARCH_ONLY — signed-large-trade-count-share-abs-return-crosscorr-htf
Upstream: signed-large-trade-count-share-return-crosscorr 0/24 FAMILY_EXHAUSTED (SLTCS×r done; claim≈0.2782%/day).
SLTCS×|r| lag-1; ≠ SLTCSRC; ≠ LTCSARC/LTCSRC; ≠ SLTSARC/SLTSRC; ≠ LTSARC/LTSRC; ≠ TSARC/TSRC; ≠ LTS/SLTS/LTCS/SLTCS/TS/TD climax; ≠ TDARC/TDRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
from __future__ import annotations

import json
import math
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

from a6research.wave23_er_push_v1 import now_hk, sha256_file, write_json  # type: ignore  # noqa: E402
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
from a6research.wave9_wf_v1 import stress_cost_price  # type: ignore  # noqa: E402
from a6research.wave12_wf_v1 import atr_median, resolve_atr_matched_stops  # type: ignore  # noqa: E402
from a6research.wave6_wf_v1 import IS_FRAC, _calendar_split  # type: ignore  # noqa: E402
from a6research.signed_large_trade_count_share_abs_return_crosscorr_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    FADE_MAX_H1,
    FADE_MAX_H4,
    CLIMAX_MULT,
    FADE_FRAC,
    SLTCSARC_WIN,
    SLTCS_WIN,
    VOL_FLOOR,
    LARGE_K,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_signed_large_trade_count_share_abs_return_crosscorr_htf_geometry,
    register_signed_large_trade_count_share_abs_return_crosscorr_htf_runners,
)
from a6research.pass_below_sleeve_stack_htf_v1 import (  # type: ignore  # noqa: E402
    FROZEN_SLEEVES,
    RISK_FRAC,
    SESSION_WINDOWS,
    TARGET_DAILY_100X,
    W33_DAILY,
    _daily_from_trades,
    _day_utc,
    _hour_utc,
    _session_of_ts,
    build_eqw_concurrent,
    build_naive_sum_ub,
    build_session_order_token,
    capability_block,
    day_rate_proxy,
    load_m5,
)
from a6research.orthogonal_edge_sleeve_htf_v1 import (  # type: ignore  # noqa: E402
    CANDIDATE_SLEEVES as ORTHO_CANDIDATES,
)
from a6research.orthogonal_edge_sleeve_htf_v1 import (  # type: ignore  # noqa: E402
    session_order_daily_map,
)

ENABLE = False
ALLOW_SEND = False
FAMILY = "signed-large-trade-count-share-abs-return-crosscorr-htf"
COST_MULT = 1.5
CORR_MAX = 0.45
RISK_FRAC_PROXY = 0.01
TARGET_DAILY_200X = 0.007033
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0

OUT_DIR = (
    REPO_ROOT / "research" / "evidence" / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_2026_12_10"
)
LINES_DIR = OUT_DIR / "lines"
UPSTREAM_STACK = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_pass_below_sleeve_stack_htf_2026_12_10"
)
UPSTREAM_ORTHO = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_orthogonal_edge_sleeve_htf_2026_12_10"
)
UPSTREAM_ORTHO_OOS = 0.002390  # ortho sleeve base
UPSTREAM_AR_CLAIMABLE = 0.002565  # AR 1/24 admitted session_order
UPSTREAM_SLTCSRC = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_signed_large_trade_count_share_return_crosscorr_htf_2026_12_10"
)
UPSTREAM_AR = (
    REPO_ROOT
    / "research"
    / "evidence"
    / "thick_edge_abdi_ranaldo_spread_htf_2026_12_10"
)

NEXT_FAMILY = "trade-size-dispersion-htf"
NEXT_FAMILY_NOTE = (
    "Next after signed-large-trade-count-share-abs-return-crosscorr "
    "(LTS/SLTS/LTCS/SLTCS×{r,|r|} done; SLTCS climax exhausted): "
    "trade-size-dispersion-htf — CV=std(V|event)/mean(V|event) "
    "(!= SLTCSARC; != SLTCSRC; != LTCSARC/LTCSRC; != SLTSARC/SLTSRC; "
    "!= LTSARC/LTSRC; != TSARC/TSRC; != LTS/SLTS/LTCS/SLTCS/TS/TD climax; "
    "!= TDARC/TDRC; != Amihud)."
)



SYMBOLS_CANDIDATE: List[str] = ["EURUSD", "GBPUSD", "XAUUSD", "XAGUSD"]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]
OIL_LINKED_FX = ["USDCAD"]

# A priori session for stacking (signed-signed-large-trade-count-share-abs-return-crosscorr fade often clusters in London liquidity).
DEFAULT_SESSION = "london"
DEFAULT_PRIORITY = 50  # after pair-spread(35); metals/FX London

TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "look": LOOK_H1,
        "fade_max": FADE_MAX_H1,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "sltcsarc_win": SLTCSARC_WIN,
        "sltcs_win": SLTCS_WIN,
        "vol_floor": VOL_FLOOR,
        "large_k": LARGE_K,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "fade_max": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "sltcsarc_win": SLTCSARC_WIN,
        "sltcs_win": SLTCS_WIN,
        "vol_floor": VOL_FLOOR,
        "large_k": LARGE_K,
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
                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "sltcsarc_win": int(_tf["sltcsarc_win"]),
                "sltcs_win": int(_tf.get("sltcs_win", SLTCS_WIN)),
                "vol_floor": float(_tf.get("vol_floor", VOL_FLOOR)),
                "large_k": float(_tf.get("large_k", LARGE_K)),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD


def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-SLTCSARCHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look'])}"
        f"-F{int(spec['fade_max'])}"
        f"-W{int(spec['sltcsarc_win'])}"
        f"-I{int(spec['sltcs_win'])}"
        f"-VF"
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
                    "runner": "signed_large_trade_count_share_abs_return_crosscorr_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "look": int(spec["look"]),
                        "fade_max": int(spec["fade_max"]),
                        "climax_mult": float(spec["climax_mult"]),
                        "fade_frac": float(spec["fade_frac"]),
                        "sltcsarc_win": int(spec["sltcsarc_win"]),
                        "sltcs_win": int(spec.get("sltcs_win", SLTCS_WIN)),
                        "vol_floor": float(spec.get("vol_floor", VOL_FLOOR)),
                        "large_k": float(spec.get("large_k", LARGE_K)),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} signed-large-trade-count-share-abs-return-crosscorr-htf "
                        f"look={spec['look']} fade_max={spec['fade_max']} "
                        f"sltcsarc_win={spec['sltcsarc_win']} sltcs_win={spec['sltcs_win']} vol_floor={spec['vol_floor']} large_k={spec.get('large_k', LARGE_K)} mode={spec['mode_name']}; "
                        f"signed-large-trade-count-share-abs-return lag-1 crosscorr climax→fade; ≠ LTS climax; ≠ TSRC/TSARC; ≠ TDARC/TDRC; ≠ SVRC s×r; ≠ UVARC V×|r|; ≠ SVARC; ≠ UVAC/SVAC/TSA; ≠ Amihud; ≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ RVOL; ≠ ITS short/long π gap; ≠ ICX π-vs-size curvature; ≠ IAS buy/sell asymmetry; ≠ PTIS single-H level; ≠ TID temporary HL; ≠ Kyle linear λ; ≠ RHL range-HL; ≠ DR volume HL; ≠ quote-slope λ; ≠ ES−RS; ≠ MRR |λ|; ≠ HS; ≠ GH; ≠ VPIN; ≠ Gibbs latent-q; ≠ EDGE GMM; ≠ Effective Tick; ≠ PS γ; ≠ Amihud |r|/V; ≠ FHT z×σ; ≠ VPIN tau; "
                        f"≠ Roll-only; "
                        f"≠ Kyle |dP|/|sum_s|; ≠ absorption; ≠ VDE |s|; ≠ AR mid-range; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; "
                        f"≠ kurtosis; ≠ skew; ≠ volume-imbalance body-gap; ≠ ADF/Hurst/VR/KPSS/HL; "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0"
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
        need = (
            int(spec["look"])
            + int(spec["atr_len"])
            + int(spec["fade_max"])
            + int(spec["sltcsarc_win"])
            + int(spec.get("sltcs_win", SLTCS_WIN))
            + 30
        )
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} need={need}")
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
        hold_h = float(int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0)
        proxy_is = day_rate_proxy(e_is, float(n_is) / max(span_days * IS_FRAC, 1e-9))
        proxy_oos = day_rate_proxy(e_oos, tpd_oos)
        evidence = {
            "kind": "signed_large_trade_count_share_abs_return_crosscorr_htf_COARSE_WF",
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
            "entry_rule": "signed_large_trade_count_share_abs_return_crosscorr_climax_then_fade",
            "verdict": {
                "metric_pass_is100_both_pos": ver.get("metric_pass_is100_both_pos"),
                "fail_reason": ver.get("fail_reason"),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "THICK_EDGE_SLTCSARC",
            "not_meanrev_stat_adf_hurst_vr_kpss": True,
            "not_cross_residual_iso": True,
            "not_return_autocorr_fade": True,
            "not_jump_intensity_decay": True,
            "not_signed_jump_asymmetry": True,
            "not_realized_skew_fade": True,
            "not_realized_kurtosis_crush": True,
            "not_volume_imbalance_body_gap": True,
            "not_relative_volume_thrust": True,
            "not_order_flow_imbalance_level": True,
            "not_cum_delta_divergence": True,
            "not_signed_volume_persistence": True,
            "not_volume_delta_exhaustion": True,
            "not_absorption_delta": True,
            "not_kyle_lambda_proxy": True,
            "not_vpin_toxicity_proxy": True,
            "not_roll_effective_spread": True,
            "not_corwin_schultz_spread": True,
            "not_abdi_ranaldo_spread": True,
            "not_fht_zero_return_spread": True,
            "not_amihud_illiquidity": True,
            "not_pastor_stambaugh_liquidity": True,
            "not_effective_tick": True,
        "not_holden_edge": True,
        "not_hasbrouck_gibbs": True,
        "not_glosten_harris": True,
        "not_huang_stoll": True,
        "not_mrr_unexpected_lambda": True,
        "not_espread_rspread": True,
        "not_pin_ekop": True,
        "not_quote_slope": True,
        "not_resilience_half_life": True,
            "not_depth_replenishment_climax": True,
            "not_temp_impact_decay_climax": True,
            "not_perm_temp_impact_share_climax": True,
            "not_impact_asymmetry_climax": True,
            "not_impact_convexity_climax": True,
            "not_impact_term_structure_climax": True,
            "not_trade_quote_ratio_climax": True,
            "not_quote_arrival_rate_climax": True,
            "not_quote_duration_climax": True,
            "not_trade_duration_climax": True,
            "trade_duration_climax_exhausted_honored": True,
            "quote_duration_climax_exhausted_honored": True,
            "quote_arrival_rate_climax_exhausted_honored": True,
            "trade_quote_ratio_climax_exhausted_honored": True,
            "impact_term_structure_climax_exhausted_honored": True,
            "impact_convexity_climax_exhausted_honored": True,
            "impact_asymmetry_climax_exhausted_honored": True,
            "perm_temp_impact_share_climax_exhausted_honored": True,
            "temp_impact_decay_climax_exhausted_honored": True,
            "depth_replenishment_climax_exhausted_honored": True,
            "not_resilience_half_life_climax": True,
            "resilience_half_life_climax_exhausted_honored": True,
        "not_depth_replenishment": True,
        "not_temp_impact_decay": True,
        "not_perm_temp_impact_share": True,
        "not_impact_asymmetry": True,
        "not_impact_convexity": True,
        "not_impact_term_structure": True,
            "not_quote_revision_intensity": True,
            "not_trade_quote_ratio": True,
            "not_ofi_ratio": True,
            "not_volume_arrival_intensity": True,
            "not_signed_volume_arrival_intensity": True,
            "not_signed_trade_arrival_intensity": True,
            "not_trade_sign_autocorr": True,
            "not_signed_volume_autocorr": True,
            "not_absorption_abs_return_crosscorr": True,
            "absorption_abs_return_crosscorr_exhausted_honored": True,
            "not_absorption_return_crosscorr": True,
            "absorption_return_crosscorr_exhausted_honored": True,
            "not_pin_climax_level": True,
            "not_vpin_abs_return_crosscorr": True,
            "vpin_abs_return_crosscorr_exhausted_honored": True,
            "not_absorption_climax_binary": True,
            "not_kyle_lambda_return_crosscorr": True,
            "kyle_lambda_return_crosscorr_exhausted_honored": True,
            "not_ofi_climax_level": True,
            "not_quoted_relative_spread_return_crosscorr": True,
            "quoted_relative_spread_return_crosscorr_exhausted_honored": True,
            "not_kyle_lambda_proxy_intensity": True,
            "not_realized_spread_return_crosscorr": True,
            "realized_spread_return_crosscorr_exhausted_honored": True,
            "not_effective_spread_return_crosscorr": True,
            "effective_spread_return_crosscorr_exhausted_honored": True,
            "not_signed_quote_revision_abs_return_crosscorr": True,
            "signed_quote_revision_abs_return_crosscorr_exhausted_honored": True,
            "not_signed_quote_revision_return_crosscorr": True,
            "signed_quote_revision_return_crosscorr_exhausted_honored": True,
            "not_quote_arrival_abs_return_crosscorr": True,
            "quote_arrival_abs_return_crosscorr_exhausted_honored": True,
            "not_quote_arrival_return_crosscorr": True,
            "quote_arrival_return_crosscorr_exhausted_honored": True,
            "not_signed_large_trade_count_share_return_crosscorr": True,
            "signed_large_trade_count_share_return_crosscorr_exhausted_honored": True,
            "not_large_trade_count_share_abs_return_crosscorr": True,
            "large_trade_count_share_abs_return_crosscorr_exhausted_honored": True,
            "not_large_trade_count_share_return_crosscorr": True,
            "large_trade_count_share_return_crosscorr_exhausted_honored": True,
            "not_signed_large_trade_count_share_climax": True,
            "signed_large_trade_count_share_climax_exhausted_honored": True,
            "not_signed_large_trade_share_abs_return_crosscorr": True,
            "signed_large_trade_share_abs_return_crosscorr_exhausted_honored": True,
            "not_signed_large_trade_share_return_crosscorr": True,
            "signed_large_trade_share_return_crosscorr_exhausted_honored": True,
            "not_large_trade_share_abs_return_crosscorr": True,
            "large_trade_share_abs_return_crosscorr_exhausted_honored": True,
            "not_large_trade_share_return_crosscorr": True,
            "large_trade_share_return_crosscorr_exhausted_honored": True,
            "not_large_trade_count_share_climax": True,
            "large_trade_count_share_climax_exhausted_honored": True,
            "not_trade_size_abs_return_crosscorr": True,
            "trade_size_abs_return_crosscorr_exhausted_honored": True,
            "not_trade_size_return_crosscorr": True,
            "trade_size_return_crosscorr_exhausted_honored": True,
            "not_large_trade_share_climax": True,
            "large_trade_share_climax_exhausted_honored": True,
            "not_trade_duration_abs_return_crosscorr": True,
            "trade_duration_abs_return_crosscorr_exhausted_honored": True,
            "not_trade_duration_return_crosscorr": True,
            "trade_duration_return_crosscorr_exhausted_honored": True,
            "not_trade_size_climax": True,
            "trade_size_climax_exhausted_honored": True,
            "not_trade_size_dispersion": True,
            "not_trade_size_skew": True,
            "not_trade_size_kurtosis": True,
            "not_quote_duration_abs_return_crosscorr": True,
            "quote_duration_abs_return_crosscorr_exhausted_honored": True,
            "not_quote_duration_return_crosscorr": True,
            "quote_duration_return_crosscorr_exhausted_honored": True,
            "not_quote_arrival_rate_abs_return_crosscorr": True,
            "quote_arrival_rate_abs_return_crosscorr_exhausted_honored": True,
            "not_quote_arrival_rate_return_crosscorr": True,
            "quote_arrival_rate_return_crosscorr_exhausted_honored": True,
            "not_trade_quote_ratio_abs_return_crosscorr": True,
            "trade_quote_ratio_abs_return_crosscorr_exhausted_honored": True,
            "not_trade_quote_ratio_return_crosscorr": True,
            "trade_quote_ratio_return_crosscorr_exhausted_honored": True,
            "not_impact_term_structure_abs_return_crosscorr": True,
            "impact_term_structure_abs_return_crosscorr_exhausted_honored": True,
            "not_impact_term_structure_return_crosscorr": True,
            "impact_term_structure_return_crosscorr_exhausted_honored": True,
            "not_quote_revision_intensity_abs_return_crosscorr": True,
            "not_quote_revision_intensity_return_crosscorr": True,
            "quote_kappa_iota_return_lattice_exhausted_honored": True,
            "not_trade_arrival_abs_return_crosscorr": True,
            "trade_arrival_abs_return_crosscorr_exhausted_honored": True,
            "not_trade_arrival_return_crosscorr": True,
            "trade_arrival_return_crosscorr_exhausted_honored": True,
            "not_quote_arrival_rate": True,
            "not_unsigned_volume_return_crosscorr": True,
            "unsigned_volume_return_crosscorr_exhausted_honored": True,
            "not_trade_arrival_intensity": True,
            "not_trade_sign_abs_return_crosscorr": True,
            "trade_sign_abs_return_crosscorr_exhausted_honored": True,
            "not_unsigned_volume_abs_return_crosscorr": True,
            "unsigned_volume_abs_return_crosscorr_exhausted_honored": True,
            "not_signed_volume_abs_return_crosscorr": True,
            "signed_volume_abs_return_crosscorr_exhausted_honored": True,
            "not_trade_sign_return_crosscorr": True,
            "trade_sign_return_crosscorr_exhausted_honored": True,
            "not_unsigned_volume_autocorr": True,
            "unsigned_volume_autocorr_exhausted_honored": True,
            "signed_volume_autocorr_exhausted_honored": True,
            "trade_sign_autocorr_exhausted_honored": True,
            "signed_trade_arrival_intensity_exhausted_honored": True,
            "signed_volume_arrival_intensity_exhausted_honored": True,
            "volume_arrival_intensity_exhausted_honored": True,
            "not_trade_arrival_intensity": True,
            "not_large_trade_share_family": True,
            "not_trade_size_kurtosis": True,
            "not_trade_size_skew": True,
            "not_trade_size_dispersion": True,
            "not_trade_size": True,
            "not_trade_duration": True,
            "not_quote_duration": True,
            "not_quote_arrival_rate": True,
            "not_pair_spread_zscore": True,
            "higher_moment_jump_pause_honored": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode_name": str(spec["mode_name"]),
            "look": int(spec["look"]),
            "fade_max": int(spec["fade_max"]),
            "climax_mult": float(spec["climax_mult"]),
            "fade_frac": float(spec["fade_frac"]),
            "sltcsarc_win": int(spec["sltcsarc_win"]),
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
            "source": "signed_large_trade_count_share_abs_return_crosscorr_htf_resample_wf",
            "spec": dict(spec),
            "runner": book["runner"],
            "params_used": res.params_used,
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": symbol,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode_name": str(spec.get("mode_name") or ""),
            "look": int(spec.get("look") or 0),
            "fade_max": int(spec.get("fade_max") or 0),
            "climax_mult": float(spec.get("climax_mult") or 0.0),
            "fade_frac": float(spec.get("fade_frac") or 0.0),
            "sltcsarc_win": int(spec.get("sltcsarc_win") or 0),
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
            "source": "signed_large_trade_count_share_abs_return_crosscorr_htf_resample_wf",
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
                "look": row.get("look"),
                "fade_max": row.get("fade_max"),
                "climax_mult": row.get("climax_mult"),
                "fade_frac": row.get("fade_frac"),
                "sltcsarc_win": row.get("sltcsarc_win"),
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "net_cap": row.get("net_cap"),
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "day_rate_proxy_oos_1pct_risk": row.get("day_rate_proxy_oos_1pct_risk"),
                "fail_reasons": row.get("fail_reasons"),
                "gap_vs_gate": row.get("gap_vs_gate"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def load_base_ortho_sleeves() -> List[Dict[str, Any]]:
    """Base = sleeve-stack 9 + ortho-admitted (FVG, pair-spread) if present."""
    rows: List[Dict[str, Any]] = []
    for sleeve in FROZEN_SLEEVES:
        sid = sleeve["sleeve_id"]
        meta_p = UPSTREAM_STACK / f"sleeve_{sid}_meta.json"
        trades_p = UPSTREAM_STACK / f"sleeve_{sid}_trades.json"
        if not meta_p.is_file() or not trades_p.is_file():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        trades = list(
            (json.loads(trades_p.read_text(encoding="utf-8")).get("trades") or [])
        )
        rows.append(
            {
                "sleeve_id": sid,
                "family": meta.get("family") or sleeve["family"],
                "cell_id": meta.get("cell_id") or sleeve["cell_id"],
                "symbol": meta["symbol"],
                "session_assigned": meta.get("session_assigned") or sleeve["session"],
                "priority": int(meta.get("priority") or sleeve["priority"]),
                "n_is": int(meta.get("n_is") or 0),
                "n_oos": int(meta.get("n_oos") or 0),
                "e_r_is": float(meta.get("e_r_is") or 0.0),
                "e_r_oos": float(meta.get("e_r_oos") or 0.0),
                "day_rate_proxy_oos_1pct_risk": float(
                    meta.get("day_rate_proxy_oos_1pct_risk") or 0.0
                ),
                "t_cut": int(meta.get("t_cut") or 0),
                "trades": trades,
                "is_base": True,
            }
        )
    # Ortho admitted candidates (from prior run evidence)
    for cand in ORTHO_CANDIDATES:
        sid = cand["sleeve_id"]
        meta_p = UPSTREAM_ORTHO / f"cand_{sid}_meta.json"
        trades_p = UPSTREAM_ORTHO / f"cand_{sid}_trades.json"
        if not meta_p.is_file() or not trades_p.is_file():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        pack = meta.get("corr_pack") or {}
        if not pack.get("admitted"):
            continue
        trades = list(
            (json.loads(trades_p.read_text(encoding="utf-8")).get("trades") or [])
        )
        rows.append(
            {
                "sleeve_id": sid,
                "family": meta.get("family") or cand["family"],
                "cell_id": meta.get("cell_id") or cand["cell_id"],
                "symbol": meta["symbol"],
                "session_assigned": meta.get("session_assigned") or cand["session"],
                "priority": int(meta.get("priority") or cand["priority"]),
                "n_is": int(meta.get("n_is") or 0),
                "n_oos": int(meta.get("n_oos") or 0),
                "e_r_is": float(meta.get("e_r_is") or 0.0),
                "e_r_oos": float(meta.get("e_r_oos") or 0.0),
                "day_rate_proxy_oos_1pct_risk": float(
                    meta.get("day_rate_proxy_oos_1pct_risk") or 0.0
                ),
                "t_cut": int(meta.get("t_cut") or 0),
                "trades": trades,
                "is_base": True,
                "is_ortho_admitted": True,
            }
        )
    # AR admitted (upstream claimable lift) — continue stack from ≈0.2565%/day
    if UPSTREAM_AR.is_dir():
        for meta_p in sorted(UPSTREAM_AR.glob("cand_ar-*_meta.json")):
            trades_p = UPSTREAM_AR / meta_p.name.replace("_meta.json", "_trades.json")
            if not trades_p.is_file():
                continue
            meta = json.loads(meta_p.read_text(encoding="utf-8"))
            pack = meta.get("corr_pack") or {}
            if not pack.get("admitted"):
                continue
            trades = list(
                (json.loads(trades_p.read_text(encoding="utf-8")).get("trades") or [])
            )
            rows.append(
                {
                    "sleeve_id": meta.get("sleeve_id") or meta_p.stem.replace("_meta", ""),
                    "family": meta.get("family") or "abdi-ranaldo-spread-htf",
                    "cell_id": meta.get("cell_id") or "",
                    "symbol": meta["symbol"],
                    "session_assigned": meta.get("session_assigned") or DEFAULT_SESSION,
                    "priority": int(meta.get("priority") or DEFAULT_PRIORITY),
                    "n_is": int(meta.get("n_is") or 0),
                    "n_oos": int(meta.get("n_oos") or 0),
                    "e_r_is": float(meta.get("e_r_is") or 0.0),
                    "e_r_oos": float(meta.get("e_r_oos") or 0.0),
                    "day_rate_proxy_oos_1pct_risk": float(
                        meta.get("day_rate_proxy_oos_1pct_risk") or 0.0
                    ),
                    "t_cut": int(meta.get("t_cut") or 0),
                    "trades": trades,
                    "is_base": True,
                    "is_ar_admitted": True,
                }
            )
    return rows


def pearson_corr(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 8:
        return None
    ax = float(sum(xs) / n)
    ay = float(sum(ys) / n)
    num = 0.0
    dx = 0.0
    dy = 0.0
    for a, b in zip(xs, ys):
        xa = a - ax
        yb = b - ay
        num += xa * yb
        dx += xa * xa
        dy += yb * yb
    if dx <= 1e-18 or dy <= 1e-18:
        return 0.0
    return float(num / math.sqrt(dx * dy))


def corr_vs_base(
    candidate_daily: Dict[str, float], base_daily: Dict[str, float]
) -> Dict[str, Any]:
    days = sorted(set(candidate_daily) | set(base_daily))
    xs = [float(base_daily.get(d, 0.0)) for d in days]
    ys = [float(candidate_daily.get(d, 0.0)) for d in days]
    active_days = [
        d
        for d in days
        if abs(base_daily.get(d, 0.0)) > 1e-15 or abs(candidate_daily.get(d, 0.0)) > 1e-15
    ]
    xs_a = [float(base_daily.get(d, 0.0)) for d in active_days]
    ys_a = [float(candidate_daily.get(d, 0.0)) for d in active_days]
    rho_full = pearson_corr(xs, ys)
    rho_active = pearson_corr(xs_a, ys_a)
    rho_use = rho_full if rho_full is not None else rho_active
    abs_rho = None if rho_use is None else abs(float(rho_use))
    admitted = bool(abs_rho is not None and abs_rho <= CORR_MAX)
    return {
        "n_days_union": len(days),
        "n_days_active_either": len(active_days),
        "rho_full": rho_full,
        "rho_active_either": rho_active,
        "rho_used": rho_use,
        "abs_rho_used": abs_rho,
        "corr_max": CORR_MAX,
        "admitted_by_corr": admitted,
    }


def materialize_passer_trades(
    w19: Any,
    mb: Any,
    passer: Dict[str, Any],
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
    eur_atr_by_tf: Dict[str, float],
) -> Dict[str, Any]:
    """Rebuild full trade book for an IS-stable passer (for stacking)."""
    symbol = str(passer["symbol"])
    spec = dict(passer["spec"])
    tf = str(passer["timeframe"])
    if symbol not in bar_cache:
        bar_cache[symbol] = load_m5(mb, symbol)
    m5, m5_info = bar_cache[symbol]
    bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))

    params = {
        k: v
        for k, v in (passer.get("params_used") or {}).items()
        if not str(k).startswith("_")
    }
    params.update(
        {
            "mode_name": str(spec["mode_name"]),
            "look": int(spec["look"]),
            "fade_max": int(spec["fade_max"]),
            "climax_mult": float(spec["climax_mult"]),
            "fade_frac": float(spec["fade_frac"]),
            "sltcsarc_win": int(spec["sltcsarc_win"]),
            "sltcs_win": int(spec.get("sltcs_win", SLTCS_WIN)),
            "vol_floor": float(spec.get("vol_floor", VOL_FLOOR)),
            "large_k": float(spec.get("large_k", LARGE_K)),
            "time_stop_bars": int(spec["time_stop_bars"]),
            "rr_overlay": float(spec.get("rr") or RR),
            "atr_len": int(spec.get("atr_len") or ATR_LEN),
            "stop_atr_mult": float(spec.get("stop_atr_mult") or STOP_ATR),
            "timeframe": tf,
        }
    )
    cost_med, cost_stress, cost_pin = stress_cost_price(symbol, mult=COST_MULT)
    stop, take, atr_pin = resolve_atr_matched_stops(
        bars,
        cost_stress=float(cost_stress),
        eur_atr_med=float(eur_atr_by_tf.get(tf) or atr_median(bars)),
    )
    take = float(stop) * float(params["rr_overlay"])
    params["stop_distance_price"] = stop
    params["take_distance_price"] = take
    params["_atr_stop_pin"] = atr_pin
    params["_cost_stress_mult"] = COST_MULT
    params["_wave19_cost_pin"] = cost_pin

    runner = w19.RUNNERS["signed_large_trade_count_share_abs_return_crosscorr_htf"]
    trades = runner(bars, params)
    cost_r = float(cost_stress) / float(stop)
    trade_rows: List[Dict[str, Any]] = []
    for t in trades:
        entry_ts = int(bars["time"][int(t.entry_i)])
        exit_ts = int(bars["time"][int(t.exit_i)])
        r_g = float(t.gross_R())
        trade_rows.append(
            {
                "sleeve_id": f"sltcsarc-{passer['cell_id']}",
                "symbol": symbol,
                "entry_ts": entry_ts,
                "exit_ts": exit_ts,
                "entry_day": _day_utc(entry_ts),
                "exit_day": _day_utc(exit_ts),
                "entry_hour_utc": _hour_utc(entry_ts),
                "entry_session": _session_of_ts(entry_ts),
                "side": int(t.side),
                "r_gross": r_g,
                "r_net_stress": r_g - cost_r,
            }
        )
    t0, t_cut, t_end = _calendar_split(bars, IS_FRAC)
    is_rows = [r for r in trade_rows if t0 <= int(r["entry_ts"]) < t_cut]
    oos_rows = [r for r in trade_rows if t_cut <= int(r["entry_ts"]) < t_end]
    span_days = max((int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9)
    oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)

    def _er(rows: List[Dict[str, Any]]) -> float:
        if not rows:
            return 0.0
        return float(sum(float(r["r_net_stress"]) for r in rows) / len(rows))

    e_is = _er(is_rows)
    e_oos = _er(oos_rows)
    tpd_oos = float(len(oos_rows)) / oos_days
    proxy_oos = day_rate_proxy(e_oos, tpd_oos)
    # Priority by solo OOS day-rate (lower number wins); map high rate → low priority
    # Keep DEFAULT_PRIORITY floor; better solo → slightly higher priority (lower int).
    solo = float(proxy_oos)
    priority = int(DEFAULT_PRIORITY - min(max(solo * 10000.0, 0.0), 9.0))
    return {
        "sleeve_id": f"sltcsarc-{passer['cell_id']}",
        "family": FAMILY,
        "cell_id": passer["cell_id"],
        "symbol": symbol,
        "session_assigned": DEFAULT_SESSION,
        "priority": priority,
        "n_is": len(is_rows),
        "n_oos": len(oos_rows),
        "e_r_is": e_is,
        "e_r_oos": e_oos,
        "day_rate_proxy_oos_1pct_risk": proxy_oos,
        "t_cut": int(t_cut),
        "trades": trade_rows,
        "m5": m5_info,
        "is_base": False,
        "is_esrc_passer": True,
        "ENABLE": False,
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    assert_signed_large_trade_count_share_abs_return_crosscorr_htf_geometry()
    cost_meta = install_a6cost()
    universe = resolve_universe()
    books = build_books(universe["valid_symbols"])

    scope = {
        "seal": "THICK_EDGE_SLTCSARC",
        "title": "thick-edge candidate: signed-large-trade-count-share-abs-return-crosscorr HTF + ortho/AR stack lift",
        "family": FAMILY,
        "symbols_candidate": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": universe["valid_symbols"],
        "skipped_symbols": universe["skipped_symbols"],
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "look_h1": LOOK_H1,
        "look_h4": LOOK_H4,
        "fade_max_h1": FADE_MAX_H1,
        "fade_max_h4": FADE_MAX_H4,
        "climax_mult": CLIMAX_MULT,
        "fade_frac": FADE_FRAC,
        "sltcsarc_win": SLTCSARC_WIN,
        "sltcs_win": SLTCS_WIN,
        "vol_floor": VOL_FLOOR,
        "large_k": LARGE_K,
        "modes": list(MODE_NAMES),
        "corr_max": CORR_MAX,
        "upstream_ortho_oos": UPSTREAM_ORTHO_OOS,
        "upstream_ar_claimable": UPSTREAM_AR_CLAIMABLE,
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "mechanism": (
            "signed-large-trade-count-share-abs-return-crosscorr "
            "(SLTCSARC=lag-1 centered cross-corr of signed large-trade "
            "count share SLTCS and abs mid |r|; |rho| climax then fade "
            "-> SltcsarcFade/With/Both); != SLTCSRC SLTCS×r; != SLTCS climax; "
            "!= LTCS unsigned×|r|; != SLTS volume×|r|; != LTCSARC/LTCSRC; "
            "!= SLTSARC/SLTSRC; != LTSARC/LTSRC; != TSARC/TSRC; != TDARC/TDRC; "
            "!= QDARC/QDRC; != QARARC/QARRC; != TQRARC/TQRRC; "
            "!= ITSARC/ITSRC; != ICXARC/ICXRC; != IASARC/IASRC; "
            "!= PTISARC/PTISRC; != TIDARC/TIDRC; != DRARC/DRRC; "
            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "
            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "
            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "
            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "
            "!= Amihud |r|/V"
        ),

        "higher_moment_jump_pause_honored": True,
        "not_relative_volume_thrust": True,
        "not_order_flow_imbalance_level": True,
        "not_cum_delta_divergence": True,
        "not_signed_volume_persistence": True,
        "not_volume_delta_exhaustion": True,
        "not_absorption_delta": True,
        "not_kyle_lambda_proxy": True,
        "not_vpin_toxicity_proxy": True,
        "not_roll_effective_spread": True,
        "not_corwin_schultz_spread": True,
        "not_abdi_ranaldo_spread": True,
        "not_fht_zero_return_spread": True,
        "not_amihud_illiquidity": True,
        "not_pastor_stambaugh_liquidity": True,
        "not_effective_tick": True,
        "not_holden_edge": True,
        "not_hasbrouck_gibbs": True,
        "not_glosten_harris": True,
        "not_huang_stoll": True,
        "not_mrr_unexpected_lambda": True,
        "not_espread_rspread": True,
        "not_pin_ekop": True,
        "not_quote_slope": True,
        "not_resilience_half_life": True,
            "not_depth_replenishment_climax": True,
            "not_temp_impact_decay_climax": True,
            "not_perm_temp_impact_share_climax": True,
            "not_impact_asymmetry_climax": True,
            "not_impact_convexity_climax": True,
            "not_impact_term_structure_climax": True,
            "not_trade_quote_ratio_climax": True,
            "not_quote_arrival_rate_climax": True,
            "not_quote_duration_climax": True,
            "not_trade_duration_climax": True,
            "trade_duration_climax_exhausted_honored": True,
            "quote_duration_climax_exhausted_honored": True,
            "quote_arrival_rate_climax_exhausted_honored": True,
            "trade_quote_ratio_climax_exhausted_honored": True,
            "impact_term_structure_climax_exhausted_honored": True,
            "impact_convexity_climax_exhausted_honored": True,
            "impact_asymmetry_climax_exhausted_honored": True,
            "perm_temp_impact_share_climax_exhausted_honored": True,
            "temp_impact_decay_climax_exhausted_honored": True,
            "depth_replenishment_climax_exhausted_honored": True,
            "not_resilience_half_life_climax": True,
            "resilience_half_life_climax_exhausted_honored": True,
        "not_depth_replenishment": True,
        "not_temp_impact_decay": True,
        "not_perm_temp_impact_share": True,
        "not_impact_asymmetry": True,
        "not_impact_convexity": True,
        "not_impact_term_structure": True,
            "not_quote_revision_intensity": True,
            "not_trade_quote_ratio": True,
        "success_rule": (
            "stacked session_order OOS day-rate (ortho+AR base + admitted signed-large-trade-count-share-abs-return-crosscorr) >= 0.61%/day"
        ),
        "capability_targets": {
            "daily_100x": TARGET_DAILY_100X,
            "daily_200x": TARGET_DAILY_200X,
            "w33_daily": W33_DAILY,
        },
        "meanrev_stat_pause_honored": True,
        "cross_residual_iso_pause_honored": True,
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "no_fake_leverage": True,
        "next_family_if_below": NEXT_FAMILY,
        "cost_overlay": cost_meta,
        "ts_hk_declared": now_hk(),
    }
    scope_path = OUT_DIR / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_scope.json"
    write_json(scope_path, scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_signed_large_trade_count_share_abs_return_crosscorr_htf_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)
        mb.BROKER_BY_KEY.setdefault("AUDUSD", "AUDUSDm")

    eur_m5, _eur_info = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for tf_spec in TF_SPECS:
        key = tf_spec["tf"]
        eur_bars = resample_ohlc(
            eur_m5, int(tf_spec["minutes"]), int(tf_spec["min_children"])
        )
        eur_atr_by_tf[key] = float(atr_median(eur_bars))
        print(
            f"EURUSD {key} bars={len(eur_bars)} atr_med={eur_atr_by_tf[key]:.6g}",
            flush=True,
        )

    print(
        f"THICK_EDGE_SLTCSARC books n={len(books)} "
        f"valid={universe['valid_symbols']} skipped={universe['skipped_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    for i, book in enumerate(books):
        hid = f"H-SLTCSARC-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "THICK_EDGE_SLTCSARC",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"thick-edge-res: {book['hypothesis']}",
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

    # ---- stack lift vs ortho base ----
    base_sleeves = load_base_ortho_sleeves()
    base_sess = build_session_order_token(base_sleeves) if base_sleeves else {}
    base_oos = float((base_sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0)
    if base_oos <= 0:
        base_oos = float(UPSTREAM_AR_CLAIMABLE)
    if base_oos <= 0:
        base_oos = float(UPSTREAM_ORTHO_OOS)
    base_daily = session_order_daily_map(base_sleeves) if base_sleeves else {}

    admitted_stack: List[Dict[str, Any]] = []
    rejected_stack: List[Dict[str, Any]] = []
    corr_table: List[Dict[str, Any]] = []
    for p in sorted(
        passers,
        key=lambda r: float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0),
        reverse=True,
    ):
        try:
            matured = materialize_passer_trades(
                w19, mb, p, bar_cache, eur_atr_by_tf
            )
            cand_daily = _daily_from_trades(matured["trades"], fold="full")
            corr = corr_vs_base(cand_daily, base_daily) if base_daily else {
                "admitted_by_corr": True,
                "abs_rho_used": None,
                "rho_used": None,
                "note": "no_base_daily",
            }
            pos_ok = float(matured["day_rate_proxy_oos_1pct_risk"]) > 0.0
            n_is_ok = int(matured["n_is"]) >= HARD_N_IS
            e_is_ok = float(matured["e_r_is"]) >= E_IS_FLOOR
            admit = bool(
                corr.get("admitted_by_corr") and pos_ok and n_is_ok and e_is_ok
            )
            pack = {
                "cell_id": p["cell_id"],
                "sleeve_id": matured["sleeve_id"],
                "symbol": p["symbol"],
                "mode_name": p.get("mode_name"),
                "solo_oos_day_rate": float(matured["day_rate_proxy_oos_1pct_risk"]),
                "screen_proxy_oos": float(p.get("day_rate_proxy_oos_1pct_risk") or 0.0),
                "n_is": matured["n_is"],
                "e_r_is": matured["e_r_is"],
                "e_r_oos": matured["e_r_oos"],
                "corr": corr,
                "pos_ok": pos_ok,
                "n_is_ok": n_is_ok,
                "e_is_ok": e_is_ok,
                "admitted": admit,
                "session_assigned": matured["session_assigned"],
                "priority": matured["priority"],
            }
            corr_table.append(pack)
            slim = dict(matured)
            trades = slim.pop("trades")
            write_json(
                OUT_DIR / f"cand_{matured['sleeve_id']}_meta.json",
                {**slim, "n_trades_persisted": len(trades), "corr_pack": pack},
            )
            write_json(
                OUT_DIR / f"cand_{matured['sleeve_id']}_trades.json",
                {"sleeve_id": matured["sleeve_id"], "trades": trades},
            )
            if admit:
                matured["corr_pack"] = pack
                admitted_stack.append(matured)
                print(
                    f"  STACK ADMIT {p['cell_id']} |ρ|={corr.get('abs_rho_used')} "
                    f"proxy={matured['day_rate_proxy_oos_1pct_risk']*100:.4f}%/d",
                    flush=True,
                )
            else:
                rejected_stack.append(pack)
                print(
                    f"  STACK REJECT {p['cell_id']} |ρ|={corr.get('abs_rho_used')} "
                    f"pos={pos_ok} n_is_ok={n_is_ok} e_is_ok={e_is_ok}",
                    flush=True,
                )
        except Exception as e:
            rejected_stack.append(
                {
                    "cell_id": p["cell_id"],
                    "error": str(e),
                    "traceback": traceback.format_exc()[-1500:],
                    "admitted": False,
                }
            )
            print(f"  STACK ERROR {p['cell_id']}: {e}", flush=True)

    stacked = list(base_sleeves) + list(admitted_stack)
    stacked_sess = build_session_order_token(stacked) if stacked else {}
    stacked_eqw = build_eqw_concurrent(stacked) if stacked else {}
    stacked_naive = build_naive_sum_ub(stacked) if stacked else {"sum_oos_day_rate": 0.0}
    primary = float(
        (stacked_sess.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0
    )
    if not base_sleeves and not admitted_stack:
        # Fallback: best solo passer proxy (disclosure) when stack unavailable
        primary = max(
            (float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0) for r in passers),
            default=0.0,
        )
    eqw_oos = float(
        (stacked_eqw.get("oos") or {}).get("day_rate_proxy_1pct_risk") or 0.0
    )
    naive_oos = float(stacked_naive.get("sum_oos_day_rate") or 0.0)
    lift_vs_base = primary - base_oos
    cap = capability_block(primary)
    hit = primary >= TARGET_DAILY_100X
    best_solo = max(
        (float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0) for r in passers),
        default=0.0,
    )
    family_pass = len(passers) >= 1

    if hit:
        status = "THICK_EDGE_SLTCSARCHTF_HIT_0P61"
    elif family_pass and primary > 0:
        status = "THICK_EDGE_SLTCSARCHTF_PASS_BELOW_0P61"
    elif family_pass:
        status = "THICK_EDGE_SLTCSARCHTF_PASS_BELOW_0P61"
    else:
        status = "THICK_EDGE_SLTCSARCHTF_FAMILY_EXHAUSTED"

    if hit:
        next_step = (
            "主測 session_order ≥0.61%/日 → 另票密封／抗壓；唔 ENABLE；唔報已成。"
        )
        distance_zh = (
            f"族 signed-large-trade-count-share-abs-return-crosscorr-htf：過閘 {len(passers)}／{len(scanned)}；"
            f"疊加 session_order OOS≈{primary*100:.4f}%/日 ≥0.61%。仍要密封。"
        )
        next_family = None
    elif family_pass:
        next_step = NEXT_FAMILY_NOTE
        distance_zh = (
            f"族 signed-large-trade-count-share-abs-return-crosscorr-htf：IS-stable 過閘 {len(passers)}／{len(scanned)}；"
            f"袖疊加 session_order OOS≈{primary*100:.4f}%/日（ortho base≈{base_oos*100:.4f}%；"
            f"抬升 {lift_vs_base*100:.4f}pp；准入疊加 {len(admitted_stack)}；"
            f"最佳 solo≈{best_solo*100:.4f}%；eqw≈{eqw_oos*100:.4f}%；"
            f"naive_ub≈{naive_oos*100:.4f}%）；"
            f"距 0.61% 差約 {(cap.get('gap_vs_0p61_x') or float('nan')):.2f}×。"
            f"success_claim=false。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
        next_family = NEXT_FAMILY
    else:
        next_step = NEXT_FAMILY_NOTE
        distance_zh = (
            f"族 signed-large-trade-count-share-abs-return-crosscorr-htf：IS-stable 過閘 0／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。ortho base≈{base_oos*100:.4f}%/日維持；"
            f"本族無過閘線可疊加。距 0.61% 仍約 "
            f"{(TARGET_DAILY_100X / max(base_oos, 1e-12)):.2f}×。"
            f"success_claim_3y_100x=false。ENABLE=false。"
            f"※ 下一＝`{NEXT_FAMILY}`。"
        )
        next_family = NEXT_FAMILY

    summary: Dict[str, Any] = {
        "kind": "signed_large_trade_count_share_abs_return_crosscorr_htf",
        "status": status,
        "family": FAMILY,
        "sleeve_is_stable_pass": family_pass,
        "near_0p61_claim": bool(cap.get("near_0p61")),
        "success_claim": False,
        "success_claim_3y_100x": bool(hit),
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "production_mdd_gate_unchanged": 0.08,
        "gate_relaxed": False,
        "meanrev_stat_pause_honored": True,
        "cross_residual_iso_pause_honored": True,
        "higher_moment_jump_pause_honored": True,
        "no_fake_leverage": True,
        "ultrashort_paused": True,
        "corr_max": CORR_MAX,
        "headline": {
            "n_pass": len(passers),
            "n_scanned": len(scanned),
            "n_declared": universe["declared_n"],
            "n_skipped_runtime": len(skipped_rows),
            "n_books": len(books),
            "n_stack_admitted": len(admitted_stack),
            "n_stack_rejected": len(rejected_stack),
            "n_base_sleeves": len(base_sleeves),
        },
        "base_ortho_session_order_oos": base_oos,
        "upstream_ortho_published_oos": UPSTREAM_ORTHO_OOS,
        "primary_scheme": "session_order_token_ortho_base_plus_sltcsarc_admitted",
        "primary_oos_day_rate": primary,
        "lift_vs_base_oos": lift_vs_base,
        "best_solo_passer_oos": best_solo,
        "stacked_eqw_oos": eqw_oos,
        "stacked_naive_ub_oos": naive_oos,
        "capability_gap_primary": cap,
        "corr_table": corr_table,
        "admitted_sleeve_ids": [s["sleeve_id"] for s in admitted_stack],
        "rejected_stack": rejected_stack,
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "symbol": r["symbol"],
                "timeframe": r["timeframe"],
                "mode_name": r.get("mode_name"),
                "look": r.get("look"),
                "fade_max": r.get("fade_max"),
                "climax_mult": r.get("climax_mult"),
                "fade_frac": r.get("fade_frac"),
                "sltcsarc_win": r.get("sltcsarc_win"),
                "n_is": r["n_is"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "net_cap": r["net_cap"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
                "day_rate_proxy_oos_1pct_risk": r.get("day_rate_proxy_oos_1pct_risk"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in passers
        ],
        "closest_nonpass": closest,
        "stacked_session_order": stacked_sess,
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
            "no_fake_leverage": True,
            "meanrev_stat_pause": True,
            "cross_residual_iso_pause": True,
            "higher_moment_jump_pause": True,
        },
        "next_family": next_family,
        "next_shortest_step": next_step,
        "distance_zh": distance_zh,
        "rows": rows,
    }
    summary_path = OUT_DIR / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_summary.json"
    write_json(summary_path, summary)

    index = {
        "family": FAMILY,
        "status": status,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "primary_oos_day_rate": primary,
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
    write_json(OUT_DIR / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_index.json", index)

    handoff = {
        "status": status,
        "family": FAMILY,
        "n_pass": len(passers),
        "n_scanned": len(scanned),
        "n_declared": universe["declared_n"],
        "n_stack_admitted": len(admitted_stack),
        "primary_oos_day_rate": primary,
        "base_oos_day_rate": base_oos,
        "lift_vs_base_oos": lift_vs_base,
        "best_solo_passer_oos": best_solo,
        "hit_0p61": hit,
        "success_claim_3y_100x": bool(hit),
        "ENABLE": False,
        "next_family": next_family,
        "distance_zh": distance_zh,
        "evidence_dir": str(OUT_DIR),
        "summary_path": str(summary_path),
        "ts_hk": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_handoff.json", handoff)

    print(
        f"DONE status={status} pass={len(passers)}/{len(scanned)} "
        f"stack_admit={len(admitted_stack)} primary={primary} "
        f"base={base_oos} lift={lift_vs_base}",
        flush=True,
    )
    return summary


if __name__ == "__main__":
    main()
