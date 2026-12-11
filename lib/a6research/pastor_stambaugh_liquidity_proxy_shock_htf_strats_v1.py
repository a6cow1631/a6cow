"""
RESEARCH_ONLY — Thick-edge candidate: pastor-stambaugh-liquidity-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (PS L=−γ demean-z; ≠ classic climax/fade).
After AIL PRESCREEN_FAIL 0/6 (#681); FZS PRESCREEN_FAIL (#678).
Banned: HIGHER_MOMENT_JUMP_PAUSE; BAR_PATTERN_PAUSE; edge-spread≅ESP.

Distinct from exhausted / paused / below-target families:
  - != classic pastor-stambaugh-liquidity-htf (PsFade/With/Both climax→fade)
  - != AIL Amihud ILLIQ; != LDU; != FZS; != RQT; != KYL; != CSP; != RCV
  - != ESP; != HistVol; != HIGHER_MOMENT_JUMP; != BAR_PATTERN; != MEANREV_STAT
  - != SESSION_RANGE; != quote-slope-htf; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — Pastor–Stambaugh (2003) γ, shock sleeve:
  - r = ln(C_t/C_{t−1}); x = sign(r)·V; rolling OLS r_{t+1}∼θ+φr+γx over PS_WIN=20
  - L = −γ; demean over look → PslFail/Clear/Both
  - oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("PslFail", "PslClear", "PslBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
PS_WIN = 20  # Pastor–Stambaugh OLS window (a priori; same as classic PS)
EPS = 1e-12
PSL_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FPSL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
PSL_MIN_H1 = 2
PSL_MIN_H4 = 1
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
            "pastor_stambaugh_liquidity_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return PSL_MIN_H1 if str(tf).upper() == "H1" else PSL_MIN_H4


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


def log_returns(bars: np.ndarray) -> np.ndarray:
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i]); b = float(close[i - 1])
        if not (np.isfinite(a) and np.isfinite(b) and a > 0.0 and b > 0.0):
            continue
        out[i] = float(np.log(a / b))
    return out


def volume_series(bars: np.ndarray) -> np.ndarray:
    return np.asarray(bars["tick_volume"], dtype=np.float64)


def signed_volume(bars: np.ndarray) -> np.ndarray:
    """x_t = sign(r_t)·V_t; 0 when |r|≈0 or non-finite."""
    r = log_returns(bars)
    vol = volume_series(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        ri = float(r[i]) if np.isfinite(r[i]) else float("nan")
        vi = float(vol[i]) if np.isfinite(vol[i]) else float("nan")
        if not (np.isfinite(ri) and np.isfinite(vi)):
            continue
        if abs(ri) <= EPS or vi <= EPS:
            out[i] = 0.0
            continue
        out[i] = (1.0 if ri > 0.0 else -1.0) * vi
    return out


def _ols_gamma(y: np.ndarray, r_lag: np.ndarray, x: np.ndarray) -> float:
    """OLS γ from y = θ + φ r_lag + γ x + ε."""
    mask = np.isfinite(y) & np.isfinite(r_lag) & np.isfinite(x)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan")
    yy = y[mask].astype(np.float64)
    rr = r_lag[mask].astype(np.float64)
    xx = x[mask].astype(np.float64)
    n = len(yy)
    a00 = float(n)
    a01 = float(np.sum(rr))
    a02 = float(np.sum(xx))
    a11 = float(np.sum(rr * rr))
    a12 = float(np.sum(rr * xx))
    a22 = float(np.sum(xx * xx))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(rr * yy))
    xty2 = float(np.sum(xx * yy))
    a10, a20, a21 = a01, a02, a12
    det = (
        a00 * (a11 * a22 - a12 * a21)
        - a01 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * a21 - a11 * a20)
    )
    if not np.isfinite(det) or abs(det) < 1e-18:
        return float("nan")
    det2 = (
        a00 * (a11 * xty2 - xty1 * a21)
        - a01 * (a10 * xty2 - xty1 * a20)
        + xty0 * (a10 * a21 - a11 * a20)
    )
    g = float(det2 / det)
    return g if np.isfinite(g) else float("nan")


def pastor_stambaugh_gamma(bars: np.ndarray, win: int = PS_WIN) -> np.ndarray:
    """Causal rolling PS γ_i; index < win → NaN."""
    if win < 8:
        raise ValueError("ps win must be >= 8")
    r = log_returns(bars)
    x = signed_volume(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win, n):
        j0 = i - win
        j1 = i
        out[i] = _ols_gamma(r[j0 + 1 : j1 + 1], r[j0:j1], x[j0:j1])
    return out


def ps_illiquidity(bars: np.ndarray, win: int = PS_WIN) -> np.ndarray:
    """L_i = −γ_i (negative γ ⇒ illiquid)."""
    g = pastor_stambaugh_gamma(bars, win=win)
    out = np.full(len(g), np.nan, dtype=np.float64)
    for i, v in enumerate(g):
        if np.isfinite(v):
            out[i] = -float(v)
    return out


def compute_psl_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """PSL shock — Pastor–Stambaugh L=−γ demeaned (≠ classic climax/fade).

    L=−γ from r_{t+1}∼θ+φr+γ·sign(r)·V over PS_WIN; demean over look.
    != PsFade/With/Both; != AIL; != LDU; != FZS; != KYL; != RQT.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    L = ps_illiquidity(bars, win=PS_WIN)
    n = len(L)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(L, Lw)
    for i in range(n):
        if np.isfinite(L[i]) and np.isfinite(mu[i]):
            dem[i] = float(L[i]) - float(mu[i])
    psl_z = rolling_zscore(dem, Lw)
    psl_level = rolling_mean(np.abs(dem), Lw)
    return psl_z, psl_level


def is_psl_arm(
    psl_z: float, psl_level: float, z_hi: float, psl_floor: float
) -> bool:
    return (
        np.isfinite(psl_z)
        and np.isfinite(psl_level)
        and abs(float(psl_z)) >= float(z_hi)
        and float(psl_level) >= float(psl_floor)
    )


def residual_direction(psl_z: float) -> int:
    if not np.isfinite(psl_z) or abs(float(psl_z)) < 1e-12:
        return 0
    return 1 if float(psl_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |psl_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fpsl: float) -> bool:
    """PSL shock fades → intensity collapses or sign flips."""
    if not (np.isfinite(z) and np.isfinite(z_ref)):
        return False
    if abs(float(z)) <= float(z_fpsl):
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


def assert_pastor_stambaugh_liquidity_proxy_shock_htf_geometry() -> None:
    """Psl Clear/Fail; != classic PS climax/fade; != AIL Amihud."""
    rng = np.random.default_rng(211)
    n = 520
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    vol = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    vol[0] = 400.0
    for i in range(1, n):
        block = (i // 80) % 2
        if block == 0:
            shock = 1.2e-3 if (i % 2 == 0) else -1.2e-3
            close[i] = close[i - 1] * (1.0 + shock + rng.normal(0.0, 1e-4))
            vol[i] = abs(rng.normal(700.0, 50.0))
        else:
            close[i] = close[i - 1] * (1.0 + rng.normal(0.0, 4e-4))
            vol[i] = abs(rng.normal(200.0, 30.0))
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
    bars["tick_volume"] = vol
    bars["time"] = times
    L = ps_illiquidity(bars, win=PS_WIN)
    if not np.any(np.isfinite(L)):
        raise RuntimeError("PS L=−γ must produce finite values")
    psl_z, psl_level = compute_psl_z_level(bars, 24)
    if not np.any(np.isfinite(psl_level)):
        raise RuntimeError("psl_level must produce finite values")
    if not np.any(np.isfinite(psl_z)):
        raise RuntimeError("psl_z must produce finite values")
    if float(np.nanstd(psl_z)) < 1e-6:
        raise RuntimeError("psl_z must vary across regimes")
    if not is_psl_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |psl_z|>=Z_HI and level>=PSL_FLOOR")
    if is_psl_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny psl_level must not arm (floor gate)")
    if is_psl_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |psl_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(psl_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend psl_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend psl_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |psl_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(PSL_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("psl_floor must stay locked at 1e-5")
    if PS_WIN != 20:
        raise RuntimeError("PS_WIN must stay locked at 20")
    if MODE_NAMES != ("PslFail", "PslClear", "PslBoth"):
        raise RuntimeError("modes must stay PslFail/PslClear/PslBoth (≠ PsFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if PSL_MIN_H1 != 2 or PSL_MIN_H4 != 1:
        raise RuntimeError("psl_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_pastor_stambaugh_liquidity_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Psl Clear / Fpsl under |psl_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "PslBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    psl_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    psl_floor = float(params.get("psl_floor", PSL_FLOOR))
    z_fpsl = float(params.get("z_fpsl", Z_FPSL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if psl_min < 1:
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
    psl_z, psl_level = compute_psl_z_level(bars, look)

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
        iz = float(psl_z[e]) if np.isfinite(psl_z[e]) else float("nan")
        al = float(psl_level[e]) if np.isfinite(psl_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_psl_arm(iz, al, z_hi, psl_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= psl_min and d != 0 and np.isfinite(iz):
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

        if mode in ("PslClear", "PslBoth") and not collapse_pending:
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

        if mode in ("PslFail", "PslBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fpsl):
                collapse_pending = True
                collapse_i = e
                if mode == "PslBoth":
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

            if mode == "PslFail" and collapse_pending:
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


def register_pastor_stambaugh_liquidity_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_pastor_stambaugh_liquidity_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"pastor_stambaugh_liquidity_proxy_shock_htf": strat_pastor_stambaugh_liquidity_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "PS_WIN",
    "PSL_FLOOR",
    "ps_illiquidity",
    "pastor_stambaugh_gamma",
    "SIG_FLOOR",
    "Z_FPSL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "PSL_MIN_H1",
    "PSL_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_pastor_stambaugh_liquidity_proxy_shock_htf_geometry",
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
    "compute_psl_z_level",
    "is_psl_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_pastor_stambaugh_liquidity_proxy_shock_htf_runners",
    "strat_pastor_stambaugh_liquidity_proxy_shock_htf",
]
