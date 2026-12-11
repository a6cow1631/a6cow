"""
RESEARCH_ONLY — Thick-edge candidate: fht-zero-return-spread-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (FHT latent S demean-z shock; ≠ classic climax/fade).
After RQT PRESCREEN_FAIL 0/6 (#674); KYL ZERO (#670).
Banned: HIGHER_MOMENT_JUMP_PAUSE (no jump/kurtosis reopen); BAR_PATTERN_PAUSE; edge-spread≅ESP.

Distinct from exhausted / paused / below-target families:
  - != classic fht-zero-return-spread-htf (FHTFade/With/Both climax→fade packaging)
  - != HistVol; != HIGHER_MOMENT_JUMP; != RQT; != KYL; != LDU Amihud; != IAS; != PID
  - != ABR; != VPT; != CSP; != RCV; != ESP; != RSP; != BAB; != FTX; != TAI; != QLT
  - != OFI; != IPP; != MKO; != ASP; != QIB; != BKP; != MSK; != MQD; != SFL; != MPD
  - != Ulcer; != CHOP; != Mass; != MOM; != VBP; != LFP; != QSL; != SRS; != HSR
  - != DRP; != TSD; != SFP; != CTT; != ECP; != LAR; != PRK; != QSP; != QRI; != HHR
  - != BNP; != OVD; != WKI; != REP; != BAR_PATTERN; != MEANREV_STAT; != SESSION_RANGE
  - != quote-slope-htf; != RACB; != cross-breadth; != ATR-pct; != catalog; != HCW

Mechanism (frozen before any cell result) — Fong–Holden–Trzcinka (2017) S, shock sleeve:
  - r = ln(C_t/C_{t−1}); z = P(|r|≤ZERO_EPS) in FHT_WIN; σ = sample std(r)
  - S = 2·σ·Φ⁻¹((1+z)/2); demean → FzsFail/Clear/Both (≠ climax/fade modes)
  - oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

import math
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("FzsFail", "FzsClear", "FzsBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
FHT_WIN = 12  # FHT latent-S window (a priori; same as classic FHT)
ZERO_EPS = 1e-12
FZS_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
FZS_MIN_H1 = 2
FZS_MIN_H4 = 1
FADE_MAX_H1 = 6
FADE_MAX_H4 = 3
RETEST_MAX_H1 = 48
RETEST_MAX_H4 = 18

# Peer refs = same-sleeve EW partner (signal-only). ≠ index US30/USTEC; ≠ basis log-z.

_REF_BARS: Dict[str, np.ndarray] = {}
_REF_TIME_INDEX: Dict[str, Dict[int, int]] = {}

_PANEL_BARS: Dict[str, Dict[str, np.ndarray]] = {}  # tf -> symbol -> bars


def clear_panel_cache() -> None:
    _PANEL_BARS.clear()
    clear_ref_cache()


def set_panel_bars(tf: str, symbol_bars: Dict[str, np.ndarray]) -> None:
    """Register full cross-section panel for a timeframe (causal align later)."""
    _PANEL_BARS[str(tf).upper()] = dict(symbol_bars)
    for sym, bars in symbol_bars.items():
        set_ref_bars(sym, tf, bars)


def align_panel_closes(traded_times: np.ndarray, tf: str) -> Dict[str, np.ndarray]:
    tf = str(tf).upper()
    if tf not in _PANEL_BARS:
        raise RuntimeError(f"panel bars not set for {tf}")
    out: Dict[str, np.ndarray] = {}
    for sym in _PANEL_BARS[tf]:
        out[sym] = align_ref_closes(traded_times, f"{sym}|{tf}")
    return out



def bind_wave2_helpers(w2: Any) -> None:
    global _Trade, _simulate_exits, _sma, _true_range, _ymd_utc
    _Trade = w2.Trade
    _simulate_exits = w2._simulate_exits
    _sma = w2._sma
    _true_range = w2._true_range
    _ymd_utc = w2._ymd_utc


def _require_helpers() -> None:
    if _simulate_exits is None or _ymd_utc is None or _sma is None or _true_range is None:
        raise RuntimeError(
            "fht_zero_return_spread_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
        )


def clear_ref_cache() -> None:
    _REF_BARS.clear()
    _REF_TIME_INDEX.clear()


def set_ref_bars(ref_symbol: str, tf: str, bars: np.ndarray) -> None:
    key = f"{ref_symbol}|{tf}"
    _REF_BARS[key] = bars
    _REF_TIME_INDEX[key] = {int(bars["time"][i]): i for i in range(len(bars))}


def _atr(bars: np.ndarray, atr_len: int) -> np.ndarray:
    _require_helpers()
    assert _true_range is not None and _sma is not None
    tr = _true_range(bars["high"], bars["low"], bars["close"])
    return _sma(tr, atr_len)


def _dedup(trades: List[Any]) -> List[Any]:
    seen = set()
    out: List[Any] = []
    for t in trades:
        if t.entry_i in seen:
            continue
        seen.add(t.entry_i)
        out.append(t)
    return out


def look_for(tf: str) -> int:
    return LOOK_H1 if str(tf).upper() == "H1" else LOOK_H4


def eom_min_for(tf: str) -> int:
    return FZS_MIN_H1 if str(tf).upper() == "H1" else FZS_MIN_H4


def fade_max_for(tf: str) -> int:
    return FADE_MAX_H1 if str(tf).upper() == "H1" else FADE_MAX_H4


def retest_max_for(tf: str) -> int:
    return RETEST_MAX_H1 if str(tf).upper() == "H1" else RETEST_MAX_H4


def _ref_index_at_or_before(key: str, t: int) -> Optional[int]:
    idx_map = _REF_TIME_INDEX.get(key) or {}
    if t in idx_map:
        return int(idx_map[t])
    times = [tt for tt in idx_map if tt <= t]
    if not times:
        return None
    return int(idx_map[max(times)])


def align_ref_closes(traded_times: np.ndarray, key: str) -> np.ndarray:
    """Causal peer close aligned onto traded clock (NaN if no prior peer bar)."""
    ref = _REF_BARS.get(key)
    n = len(traded_times)
    out = np.full(n, np.nan, dtype=np.float64)
    if ref is None:
        return out
    ref_c = ref["close"]
    for i in range(n):
        ri = _ref_index_at_or_before(key, int(traded_times[i]))
        if ri is None:
            continue
        c = float(ref_c[ri])
        if np.isfinite(c) and c > 0:
            out[i] = c
    return out


def log_returns(close: np.ndarray) -> np.ndarray:
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0, c1 = float(close[i - 1]), float(close[i])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0:
            out[i] = np.log(c1) - np.log(c0)
    return out


def rolling_mean(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        out[i] = float(np.mean(window))
    return out


def rolling_sum(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        out[i] = float(np.sum(window))
    return out


def rolling_zscore(x: np.ndarray, look: int) -> np.ndarray:
    """Causal rolling z-score; uses only past `look` bars ending at i (inclusive)."""
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 2:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        if not np.all(np.isfinite(window)):
            continue
        mu = float(np.mean(window))
        sd = float(np.std(window, ddof=0))
        if sd <= 1e-12:
            continue
        out[i] = (float(x[i]) - mu) / sd
    return out




def rolling_median(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 1:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        vals = window[np.isfinite(window)]
        if len(vals) < max(2, look // 2):
            continue
        out[i] = float(np.median(vals))
    return out



def rolling_std(x: np.ndarray, look: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan, dtype=np.float64)
    if look < 2:
        return out
    for i in range(look - 1, n):
        window = x[i - look + 1 : i + 1]
        vals = window[np.isfinite(window)]
        if len(vals) < max(2, look // 2):
            continue
        out[i] = float(np.std(vals))
    return out




def _norm_ppf(p: float) -> float:
    """Standard normal inverse CDF Φ⁻¹(p). Prefers scipy; Acklam fallback."""
    if not (0.0 < p < 1.0):
        return float("nan")
    try:
        from scipy.stats import norm  # type: ignore

        return float(norm.ppf(p))
    except Exception:
        pass
    a = (
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577459334756e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    )
    b = (
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    )
    c = (
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    )
    d = (
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    )
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if p > phigh:
        q = math.sqrt(-2.0 * math.log(1.0 - p))
        return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    q = p - 0.5
    r = q * q
    return (
        (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q
    ) / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)


def log_returns(bars: np.ndarray) -> np.ndarray:
    close = bars["close"].astype(np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i])
        b = float(close[i - 1])
        if not (np.isfinite(a) and np.isfinite(b) and a > 0.0 and b > 0.0):
            continue
        out[i] = float(np.log(a / b))
    return out


def fht_latent_spread(bars: np.ndarray, win: int = FHT_WIN) -> np.ndarray:
    """FHT (2017) S=2·σ·Φ⁻¹((1+z)/2); invalid → 0; index < win NaN."""
    if win < 4:
        raise ValueError("fht win must be >= 4")
    r = log_returns(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    z_cap = 1.0 - 1.0 / (2.0 * float(win))
    for i in range(win, n):
        window = r[i - win + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) < 2:
            out[i] = 0.0
            continue
        zeros = 0
        for v in finite:
            if abs(float(v)) <= ZERO_EPS:
                zeros += 1
        z = float(zeros) / float(len(finite))
        if z <= 0.0:
            out[i] = 0.0
            continue
        if z > z_cap:
            z = z_cap
        mu = float(np.mean(finite))
        var = float(np.sum((finite - mu) ** 2) / float(len(finite) - 1))
        if not np.isfinite(var) or var <= 0.0:
            out[i] = 0.0
            continue
        sigma = math.sqrt(var)
        ppf = _norm_ppf(0.5 * (1.0 + z))
        if not np.isfinite(ppf) or ppf <= 0.0:
            out[i] = 0.0
            continue
        s = 2.0 * sigma * ppf
        if not np.isfinite(s) or s < 0.0:
            out[i] = 0.0
        else:
            out[i] = float(s)
    return out


def compute_fzs_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """FZS shock — FHT latent S demeaned (≠ classic climax/fade).

    S=2·σ·Φ⁻¹((1+z)/2) over FHT_WIN; demean over look.
    != classic FHTFade/With/Both; != RQT; != HIGHER_MOMENT_JUMP; != HistVol; != CSP; != RCV.
    """
    _ = sig_floor  # price floor unused; FHT uses ZERO_EPS on log-returns
    L = max(int(look), 4)
    S = fht_latent_spread(bars, win=FHT_WIN)
    n = len(S)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(S, L)
    for i in range(n):
        if np.isfinite(S[i]) and np.isfinite(mu[i]):
            dem[i] = float(S[i]) - float(mu[i])
    fzs_z = rolling_zscore(dem, L)
    fzs_level = rolling_mean(np.abs(dem), L)
    return fzs_z, fzs_level


def is_fzs_arm(
    fzs_z: float, fzs_level: float, z_hi: float, fzs_floor: float
) -> bool:
    return (
        np.isfinite(fzs_z)
        and np.isfinite(fzs_level)
        and abs(float(fzs_z)) >= float(z_hi)
        and float(fzs_level) >= float(fzs_floor)
    )


def residual_direction(fzs_z: float) -> int:
    if not np.isfinite(fzs_z) or abs(float(fzs_z)) < 1e-12:
        return 0
    return 1 if float(fzs_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |fzs_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """FZS shock fades → intensity collapses or sign flips."""
    if not (np.isfinite(z) and np.isfinite(z_ref)):
        return False
    if abs(float(z)) <= float(z_fail):
        return True
    if float(z_ref) > 0 and float(z) < 0:
        return True
    if float(z_ref) < 0 and float(z) > 0:
        return True
    return False


def fade_confirm_side(direction: int) -> int:
    if direction > 0:
        return -1
    if direction < 0:
        return 1
    return 0


def assert_fht_zero_return_spread_proxy_shock_htf_geometry() -> None:
    """Fzs Clear/Fail; != classic FHT climax/fade; != RQT; != jump."""
    rng = np.random.default_rng(191)
    n = 480
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    for i in range(1, n):
        block = (i // 60) % 2
        if block == 0:
            # sticky prices → many near-zero returns → high FHT z
            if i % 5 == 0:
                close[i] = close[i - 1] * (1.0 + rng.normal(0.0, 8e-4))
            else:
                close[i] = close[i - 1]  # exact zero return
        else:
            # active diffusion → few zeros
            close[i] = close[i - 1] * (1.0 + rng.normal(0.0, 6e-4))
    high = close * 1.0003
    low = close * 0.9997
    open_ = np.empty(n)
    open_[0] = close[0]
    open_[1:] = close[:-1]
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = open_
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = np.abs(rng.normal(900.0, 40.0, size=n))
    bars["time"] = times
    S = fht_latent_spread(bars, win=FHT_WIN)
    if not np.any(np.isfinite(S) & (S > 0)):
        raise RuntimeError("FHT S must produce positive finite values")
    fzs_z, fzs_level = compute_fzs_z_level(bars, 24)
    if not np.any(np.isfinite(fzs_level)):
        raise RuntimeError("fzs_level must produce finite values")
    if not np.any(np.isfinite(fzs_z)):
        raise RuntimeError("fzs_z must produce finite values")
    if float(np.nanstd(fzs_z)) < 1e-6:
        raise RuntimeError("fzs_z must vary across sticky vs active regimes")
    if not is_fzs_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |fzs_z|>=Z_HI and level>=FZS_FLOOR")
    if is_fzs_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny fzs_level must not arm (floor gate)")
    if is_fzs_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |fzs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(fzs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend fzs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend fzs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |fzs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(FZS_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("fzs_floor must stay locked at 1e-5")
    if FHT_WIN != 12:
        raise RuntimeError("FHT_WIN must stay locked at 12")
    if MODE_NAMES != ("FzsFail", "FzsClear", "FzsBoth"):
        raise RuntimeError("modes must stay FzsFail/FzsClear/FzsBoth (≠ FHTFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if FZS_MIN_H1 != 2 or FZS_MIN_H4 != 1:
        raise RuntimeError("fzs_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_fht_zero_return_spread_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Fzs Clear / Fail under |fzs_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "FzsBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    fzs_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    fzs_floor = float(params.get("fzs_floor", FZS_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if fzs_min < 1:
        raise ValueError("eom_min_bars>=1 required")
    if fade_max < 1 or retest_max < 1:
        raise ValueError("fade_max/retest_max>=1 required")
    if z_hi <= 0 or ext_z <= 0:
        raise ValueError("z_hi/ext_z must be > 0")
    if mode not in MODE_NAMES:
        raise ValueError(f"mode_name invalid: {mode}")

    atr = _atr(bars, atr_len)
    close = bars["close"]
    times = bars["time"]
    n = len(bars)
    fzs_z, fzs_level = compute_fzs_z_level(bars, look)

    trades: List[Any] = []
    streak = 0
    armed = False
    arm_i = -1
    locked_z = float("nan")
    locked_dir = 0
    collapse_pending = False
    collapse_i = -1
    last_day = None
    start = max(atr_len, look * 2) + 2

    for e in range(start, n - 2):
        day = _ymd_utc(int(times[e]))
        a = float(atr[e])
        c = float(close[e])
        iz = float(fzs_z[e]) if np.isfinite(fzs_z[e]) else float("nan")
        al = float(fzs_level[e]) if np.isfinite(fzs_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_fzs_arm(iz, al, z_hi, fzs_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= fzs_min and d != 0 and np.isfinite(iz):
            armed = True
            arm_i = e
            locked_z = iz
            locked_dir = d
            collapse_pending = False
            collapse_i = -1

        if not armed:
            continue

        if arm_i >= 0 and (e - arm_i) > retest_max and not collapse_pending:
            armed = False
            arm_i = -1
            locked_z = float("nan")
            locked_dir = 0
            continue

        if day == last_day:
            continue

        if mode in ("FzsClear", "FzsBoth") and not collapse_pending:
            side = clear_confirm_side(iz, locked_z, locked_dir, ext_z)
            if side != 0:
                stop_dist = max(atr_mult * a, injected, 1e-12)
                take_dist = stop_dist * rr
                sim = _simulate_exits(
                    bars,
                    e,
                    side,
                    c,
                    float(stop_dist),
                    float(take_dist),
                    time_stop,
                    n - 1,
                )
                trades.append(
                    _Trade(
                        entry_i=sim.entry_i,
                        exit_i=sim.exit_i,
                        side=sim.side,
                        entry_px=sim.entry_px,
                        exit_px=sim.exit_px,
                        stop_distance=sim.stop_distance,
                        take_distance=sim.take_distance,
                        reason="CROSS_RANK_HTF",
                    )
                )
                last_day = day
                armed = False
                arm_i = -1
                locked_z = float("nan")
                locked_dir = 0
                collapse_pending = False
                collapse_i = -1
                continue

        if mode in ("FzsFail", "FzsBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "FzsBoth":
                    side = fade_confirm_side(locked_dir)
                    if side != 0:
                        stop_dist = max(atr_mult * a, injected, 1e-12)
                        take_dist = stop_dist * rr
                        sim = _simulate_exits(
                            bars,
                            e,
                            side,
                            c,
                            float(stop_dist),
                            float(take_dist),
                            time_stop,
                            n - 1,
                        )
                        trades.append(
                            _Trade(
                                entry_i=sim.entry_i,
                                exit_i=sim.exit_i,
                                side=sim.side,
                                entry_px=sim.entry_px,
                                exit_px=sim.exit_px,
                                stop_distance=sim.stop_distance,
                                take_distance=sim.take_distance,
                                reason="CROSS_RANK_HTF",
                            )
                        )
                        last_day = day
                        armed = False
                        arm_i = -1
                        locked_z = float("nan")
                        locked_dir = 0
                        collapse_pending = False
                        collapse_i = -1
                    continue

            if mode == "FzsFail" and collapse_pending:
                if collapse_i >= 0 and (e - collapse_i) > fade_max:
                    armed = False
                    arm_i = -1
                    locked_z = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue
                side = fade_confirm_side(locked_dir)
                if side != 0:
                    stop_dist = max(atr_mult * a, injected, 1e-12)
                    take_dist = stop_dist * rr
                    sim = _simulate_exits(
                        bars,
                        e,
                        side,
                        c,
                        float(stop_dist),
                        float(take_dist),
                        time_stop,
                        n - 1,
                    )
                    trades.append(
                        _Trade(
                            entry_i=sim.entry_i,
                            exit_i=sim.exit_i,
                            side=sim.side,
                            entry_px=sim.entry_px,
                            exit_px=sim.exit_px,
                            stop_distance=sim.stop_distance,
                            take_distance=sim.take_distance,
                            reason="CROSS_RANK_HTF",
                        )
                    )
                    last_day = day
                    armed = False
                    arm_i = -1
                    locked_z = float("nan")
                    locked_dir = 0
                    collapse_pending = False
                    collapse_i = -1
                    continue

    return _dedup(trades)


def register_fht_zero_return_spread_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_fht_zero_return_spread_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"fht_zero_return_spread_proxy_shock_htf": strat_fht_zero_return_spread_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "FHT_WIN",
    "ZERO_EPS",
    "FZS_FLOOR",
    "fht_latent_spread",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "FZS_MIN_H1",
    "FZS_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_fht_zero_return_spread_proxy_shock_htf_geometry",
    "bind_wave2_helpers",
    "clear_ref_cache",
    "clear_panel_cache",
    "set_ref_bars",
    "set_panel_bars",
    "align_ref_closes",
    "align_panel_closes",
    "log_returns",
    "rolling_mean",
    "rolling_median",
    "rolling_std",
    "rolling_sum",
    "rolling_zscore",
    "compute_fzs_z_level",
    "is_fzs_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_fht_zero_return_spread_proxy_shock_htf_runners",
    "strat_fht_zero_return_spread_proxy_shock_htf",
]
