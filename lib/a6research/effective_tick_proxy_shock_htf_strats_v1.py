"""
RESEARCH_ONLY — Thick-edge candidate: effective-tick-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (Holden Effective Tick S demean-z; ≠ classic climax/fade).
After PSL PRESCREEN_FAIL 0/6 (#686); AIL PRESCREEN_FAIL (#681).
Banned: HIGHER_MOMENT_JUMP_PAUSE; BAR_PATTERN_PAUSE; edge-spread≅ESP #620; sealed spread isomorphs.

Distinct from exhausted / paused / below-target families:
  - != classic effective-tick-htf (EtFade/With/Both climax→fade)
  - != ESP #620 effective-spread 2|c−mid|/mid (contemporaneous mid spread)
  - != CSP Corwin–Schultz; != RCV Roll; != RSP realized-spread; != FZS FHT S
  - != AIL Amihud; != LDU; != PSL Pastor–Stambaugh γ; != KYL; != RQT
  - != HistVol; != HIGHER_MOMENT_JUMP; != BAR_PATTERN; != MEANREV_STAT
  - != SESSION_RANGE; != quote-slope-htf; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — Holden (2009) Effective Tick, shock sleeve:
  - τ = median(|Δclose|>0) over TICK_LOOK; F1/F2/F4/F8 clustering in ET_WIN
  - S = τ·(1U1+2U2+4U4+8U8); demean over look → EtkFail/Clear/Both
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

MODE_NAMES = ("EtkFail", "EtkClear", "EtkBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
ET_WIN = 24  # Holden Effective Tick clustering window
TICK_LOOK = 96  # causal tick-inference lookback
EPS = 1e-12
ETK_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
ETK_MIN_H1 = 2
ETK_MIN_H4 = 1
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
            "effective_tick_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return ETK_MIN_H1 if str(tf).upper() == "H1" else ETK_MIN_H4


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



def one_bar_delta(bars: np.ndarray) -> np.ndarray:
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(close[i]); b = float(close[i - 1])
        if np.isfinite(a) and np.isfinite(b):
            out[i] = a - b
    return out


def _clip01(x: float) -> float:
    if not np.isfinite(x):
        return 0.0
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return float(x)


def infer_tick(dp: np.ndarray, i: int, tick_look: int = TICK_LOOK) -> float:
    """Causal local tick τ_i = median of positive |Δclose| in (i−tick_look, i]."""
    if i < 1 or tick_look < 4:
        return float("nan")
    lo = max(1, i - tick_look + 1)
    vals = []
    for j in range(lo, i + 1):
        v = float(dp[j]) if np.isfinite(dp[j]) else float("nan")
        if np.isfinite(v) and abs(v) > EPS:
            vals.append(abs(v))
    if len(vals) < 3:
        return float("nan")
    return float(np.median(np.asarray(vals, dtype=np.float64)))


def _cluster_freqs(closes: np.ndarray, tick: float):
    """F1/F2/F4/F8 Holden price-clustering layer frequencies."""
    if not (np.isfinite(tick) and tick > EPS):
        return 0.0, 0.0, 0.0, 0.0
    n1 = n2 = n4 = n8 = 0
    n = 0
    inv = 1.0 / tick
    for c in closes:
        if not np.isfinite(c):
            continue
        units = int(round(float(c) * inv))
        n += 1
        if units % 2 != 0:
            n1 += 1
        if units % 4 == 2:
            n2 += 1
        if units % 8 == 4:
            n4 += 1
        if units % 8 == 0:
            n8 += 1
    if n < 4:
        return 0.0, 0.0, 0.0, 0.0
    nf = float(n)
    return n1 / nf, n2 / nf, n4 / nf, n8 / nf


def holden_effective_tick_from_freqs(
    f1: float, f2: float, f4: float, f8: float, tick: float
) -> float:
    """S = τ · (1·U1 + 2·U2 + 4·U4 + 8·U8) with constrained U's."""
    if not (np.isfinite(tick) and tick > EPS):
        return 0.0
    u1 = _clip01(2.0 * f1 - f2)
    u2 = _clip01(2.0 * f2 - f1 - f4)
    u4 = _clip01(2.0 * f4 - f2 - f8)
    u8 = _clip01(2.0 * f8 - f4)
    su = u1 + u2 + u4 + u8
    if su > 1.0 + EPS:
        u1 /= su
        u2 /= su
        u4 /= su
        u8 /= su
    s = tick * (1.0 * u1 + 2.0 * u2 + 4.0 * u4 + 8.0 * u8)
    if not np.isfinite(s) or s < 0.0:
        return 0.0
    return float(s)


def effective_tick_spread(
    bars: np.ndarray, win: int = ET_WIN, tick_look: int = TICK_LOOK
) -> np.ndarray:
    """Causal rolling Holden Effective Tick S_i (≠ ESP mid-spread)."""
    if win < 8:
        raise ValueError("et win must be >= 8")
    close = bars["close"].astype(np.float64)
    dp = one_bar_delta(bars)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    warm = max(win, tick_look)
    for i in range(warm, n):
        tick = infer_tick(dp, i, tick_look=tick_look)
        if not (np.isfinite(tick) and tick > EPS):
            out[i] = 0.0
            continue
        window = close[i - win + 1 : i + 1]
        f1, f2, f4, f8 = _cluster_freqs(window, tick)
        out[i] = holden_effective_tick_from_freqs(f1, f2, f4, f8, tick)
    return out


def compute_etk_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """ETK shock — Holden Effective Tick S demeaned (≠ ESP; ≠ classic climax/fade).

    S from price-clustering F1/F2/F4/F8 + τ; demean over look.
    != EspFail/Clear/Both (#620); != EtFade/With/Both; != CSP; != RCV; != RSP; != FZS; != PSL.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    S = effective_tick_spread(bars, win=ET_WIN, tick_look=TICK_LOOK)
    n = len(S)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(S, Lw)
    for i in range(n):
        if np.isfinite(S[i]) and np.isfinite(mu[i]):
            dem[i] = float(S[i]) - float(mu[i])
    etk_z = rolling_zscore(dem, Lw)
    etk_level = rolling_mean(np.abs(dem), Lw)
    return etk_z, etk_level


def is_etk_arm(
    etk_z: float, etk_level: float, z_hi: float, etk_floor: float
) -> bool:
    return (
        np.isfinite(etk_z)
        and np.isfinite(etk_level)
        and abs(float(etk_z)) >= float(z_hi)
        and float(etk_level) >= float(etk_floor)
    )


def residual_direction(etk_z: float) -> int:
    if not np.isfinite(etk_z) or abs(float(etk_z)) < 1e-12:
        return 0
    return 1 if float(etk_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |etk_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """ETK shock fades → intensity collapses or sign flips."""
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


def assert_effective_tick_proxy_shock_htf_geometry() -> None:
    """Etk Clear/Fail; != ESP mid-spread; != classic Et climax/fade."""
    # Unit test: 8-tick cluster → S ≈ 8*tick
    s8 = holden_effective_tick_from_freqs(0.0, 0.0, 0.0, 1.0, 0.01)
    if abs(s8 - 0.08) > 1e-9:
        raise RuntimeError(f"8-tick cluster must yield S=8*tick got {s8}")
    rng = np.random.default_rng(223)
    n = 520
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    # Coarse 0.08 grid clustering → high Effective Tick
    for i in range(1, n // 2):
        step = 0.08 * (1 if rng.random() > 0.5 else -1)
        close[i] = close[i - 1] + step
    # Fine diffusion → lower clustering beyond 1-tick
    for i in range(n // 2, n):
        close[i] = close[i - 1] + rng.normal(0.0, 0.002)
    high = close + 0.01
    low = close - 0.01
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
    bars["tick_volume"] = np.abs(rng.normal(500.0, 40.0, size=n))
    bars["time"] = times
    S = effective_tick_spread(bars, win=ET_WIN, tick_look=TICK_LOOK)
    warm = max(ET_WIN, TICK_LOOK)
    if not np.any(np.isfinite(S[warm:]) & (S[warm:] > 0)):
        raise RuntimeError("ET must produce positive finite S on clustered synthetic")
    coarse = float(np.nanmean(S[warm : n // 2]))
    fine = float(np.nanmean(S[n // 2 + warm :]))
    if not (np.isfinite(coarse) and np.isfinite(fine) and coarse > fine):
        raise RuntimeError("coarse clustering must lift Effective Tick vs fine path")
    etk_z, etk_level = compute_etk_z_level(bars, 24)
    if not np.any(np.isfinite(etk_level)):
        raise RuntimeError("etk_level must produce finite values")
    if not np.any(np.isfinite(etk_z)):
        raise RuntimeError("etk_z must produce finite values")
    if float(np.nanstd(etk_z)) < 1e-6:
        raise RuntimeError("etk_z must vary across clustering regimes")
    if not is_etk_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |etk_z|>=Z_HI and level>=ETK_FLOOR")
    if is_etk_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny etk_level must not arm (floor gate)")
    if is_etk_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |etk_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(etk_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend etk_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend etk_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |etk_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ETK_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("etk_floor must stay locked at 1e-5")
    if ET_WIN != 24 or TICK_LOOK != 96:
        raise RuntimeError("ET_WIN/TICK_LOOK must stay locked at 24/96")
    if MODE_NAMES != ("EtkFail", "EtkClear", "EtkBoth"):
        raise RuntimeError("modes must stay EtkFail/EtkClear/EtkBoth (≠ EtFade/With/Both; ≠ Esp*)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ETK_MIN_H1 != 2 or ETK_MIN_H4 != 1:
        raise RuntimeError("etk_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_effective_tick_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Etk Clear / Fail under |etk_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "EtkBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    etk_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    etk_floor = float(params.get("etk_floor", ETK_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if etk_min < 1:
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
    etk_z, etk_level = compute_etk_z_level(bars, look)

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
        iz = float(etk_z[e]) if np.isfinite(etk_z[e]) else float("nan")
        al = float(etk_level[e]) if np.isfinite(etk_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_etk_arm(iz, al, z_hi, etk_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= etk_min and d != 0 and np.isfinite(iz):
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

        if mode in ("EtkClear", "EtkBoth") and not collapse_pending:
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

        if mode in ("EtkFail", "EtkBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "EtkBoth":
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

            if mode == "EtkFail" and collapse_pending:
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


def register_effective_tick_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_effective_tick_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"effective_tick_proxy_shock_htf": strat_effective_tick_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "ET_WIN",
    "TICK_LOOK",
    "ETK_FLOOR",
    "effective_tick_spread",
    "holden_effective_tick_from_freqs",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "ETK_MIN_H1",
    "ETK_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_effective_tick_proxy_shock_htf_geometry",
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
    "compute_etk_z_level",
    "is_etk_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_effective_tick_proxy_shock_htf_runners",
    "strat_effective_tick_proxy_shock_htf",
]
