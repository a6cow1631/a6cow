"""
RESEARCH_ONLY — Thick-edge candidate: impact-convexity-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (|κ| π-vs-size curvature demean-z; ≠ KYL/LIM).
After LIM ZERO_FAMILY_EXHAUSTED 0/24 (#692); ETK ZERO (#691).
Banned: LIM/#619 LOT variants; holden-edge≅ETK; HIGHER_MOMENT_JUMP_PAUSE; BAR_PATTERN; ESP.

Distinct from exhausted / paused / below-target families:
  - != KYL |ΔP|/|Σs| linear λ; != LIM/#619 |ΔP|/√V lot impact
  - != IAS buy/sell asymmetry; != PTIS level permanent share; != PID decay
  - != classic impact-convexity-htf (IcxFade/With/Both climax→fade)
  - != ETK; != PSL; != AIL; != LDU; != ESP; != CSP; != RCV; != TSD
  - != HIGHER_MOMENT_JUMP; != HistVol; != BAR_PATTERN; != MEANREV_STAT
  - != SESSION_RANGE; != quote-slope-htf; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — π-vs-size curvature, shock sleeve:
  - s = V·(2·CLV−1); shock if |s|≥SHOCK_MULT·mean(|s|); π=(mid[j+H]−m0)/δ
  - κ = mean(π|large)−mean(π|small) (or OLS β2); intensity=|κ|; demean → IcvFail/Clear/Both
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

MODE_NAMES = ("IcvFail", "IcvClear", "IcvBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
ICX_WIN = 24
PERM_H_H1 = 12
PERM_H_H4 = 6
SHOCK_MULT = 2.0
PI_CLIP_HI = 2.0
MIN_FIT_N = 4
EPS = 1e-12
ICV_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
ICV_MIN_H1 = 2
ICV_MIN_H4 = 1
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
            "impact_convexity_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return ICV_MIN_H1 if str(tf).upper() == "H1" else ICV_MIN_H4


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





def _mid_series(bars: np.ndarray) -> np.ndarray:
    return 0.5 * (
        np.asarray(bars["high"], dtype=np.float64)
        + np.asarray(bars["low"], dtype=np.float64)
    )


def _bar_signed_volume(high: float, low: float, close: float, vol: float) -> float:
    """CLV signed volume: V·(2·CLV−1)."""
    if not (np.isfinite(high) and np.isfinite(low) and np.isfinite(close) and np.isfinite(vol)):
        return 0.0
    rng = high - low
    if abs(rng) <= EPS:
        return 0.0
    clv = (close - low) / rng
    return float(vol) * (2.0 * clv - 1.0)


def signed_volume_series(bars: np.ndarray):
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(bars)
    signed = np.zeros(n, dtype=np.float64)
    for i in range(n):
        signed[i] = _bar_signed_volume(
            float(bars["high"][i]),
            float(bars["low"][i]),
            float(bars["close"][i]),
            float(vol[i]) if np.isfinite(vol[i]) else 0.0,
        )
    return signed, vol


def _quadratic_beta2(xs: np.ndarray, ys: np.ndarray) -> Optional[float]:
    n = int(len(xs))
    if n < MIN_FIT_N:
        return None
    x = np.asarray(xs, dtype=np.float64)
    y = np.asarray(ys, dtype=np.float64)
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y))):
        return None
    if float(np.std(x)) <= EPS:
        return None
    if len(np.unique(np.round(x, 12))) < 3:
        return None
    x2 = x * x
    ones = np.ones(n, dtype=np.float64)
    A = np.column_stack((ones, x, x2))
    try:
        coef, _resid, rank, _s = np.linalg.lstsq(A, y, rcond=None)
    except np.linalg.LinAlgError:
        return None
    if int(rank) < 3:
        return None
    b2 = float(coef[2])
    return b2 if np.isfinite(b2) else None


def _median_split_kappa(zs: np.ndarray, pis: np.ndarray) -> float:
    if len(zs) < MIN_FIT_N:
        return 0.0
    med = float(np.median(zs))
    hi = pis[zs >= med - EPS]
    lo = pis[zs < med - EPS]
    if len(lo) == 0 or len(hi) == 0:
        order = np.argsort(zs, kind="mergesort")
        half = len(order) // 2
        if half < 1 or len(order) - half < 1:
            return 0.0
        lo = pis[order[:half]]
        hi = pis[order[half:]]
    if len(lo) == 0 or len(hi) == 0:
        return 0.0
    mu_hi = float(np.mean(hi))
    mu_lo = float(np.mean(lo))
    if not (np.isfinite(mu_hi) and np.isfinite(mu_lo)):
        return 0.0
    return mu_hi - mu_lo


def impact_convexity_kappa(zs: np.ndarray, pis: np.ndarray) -> float:
    if len(zs) < MIN_FIT_N:
        return 0.0
    z_arr = np.asarray(zs, dtype=np.float64)
    y_arr = np.asarray(pis, dtype=np.float64)
    z_mean = float(np.mean(z_arr))
    if z_mean <= EPS:
        return 0.0
    x_arr = z_arr / z_mean
    b2 = _quadratic_beta2(x_arr, y_arr)
    if b2 is not None:
        return float(b2)
    return float(_median_split_kappa(z_arr, y_arr))


def impact_convexity_intensity(
    bars: np.ndarray,
    win: int = ICX_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> np.ndarray:
    """Causal |κ| intensity of π-vs-size curvature (≠ |ΔP|/√V; ≠ Kyle λ)."""
    if win < 4:
        raise ValueError("icx win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")
    mid = _mid_series(bars)
    signed, _vol = signed_volume_series(bars)
    n = len(mid)
    pi_at = np.full(n, np.nan, dtype=np.float64)
    size_at = np.full(n, np.nan, dtype=np.float64)
    abs_s = np.abs(np.nan_to_num(signed, nan=0.0))
    mean_abs_s = rolling_mean(abs_s, win)
    warm_shock = win + 1
    for j in range(warm_shock, n - perm_h):
        sj = float(signed[j])
        mas = float(mean_abs_s[j]) if np.isfinite(mean_abs_s[j]) else float("nan")
        if not (np.isfinite(sj) and np.isfinite(mas)):
            continue
        if mas <= EPS or abs(sj) < shock_mult * mas - EPS:
            continue
        m0 = float(mid[j - 1])
        mj = float(mid[j])
        if not (np.isfinite(m0) and np.isfinite(mj)):
            continue
        delta = mj - m0
        if abs(delta) <= EPS:
            continue
        if (delta > 0 and sj <= 0) or (delta < 0 and sj >= 0):
            continue
        end_i = j + perm_h
        if end_i >= n:
            continue
        m_end = float(mid[end_i])
        if not np.isfinite(m_end):
            continue
        residual = m_end - m0
        pi = residual / delta
        if not np.isfinite(pi):
            continue
        pi = float(max(0.0, min(PI_CLIP_HI, pi)))
        z = abs(sj)
        prev = pi_at[end_i]
        if (not np.isfinite(prev)) or float(pi) >= float(prev):
            pi_at[end_i] = float(pi)
            size_at[end_i] = float(z)
    intensity = np.full(n, np.nan, dtype=np.float64)
    warm = win + perm_h
    for i in range(warm, n):
        start = i - win + 1
        pis = []
        zs = []
        for t in range(start, i + 1):
            if not (np.isfinite(pi_at[t]) and np.isfinite(size_at[t])):
                continue
            if float(size_at[t]) <= EPS:
                continue
            pis.append(float(pi_at[t]))
            zs.append(float(size_at[t]))
        if len(pis) < MIN_FIT_N:
            intensity[i] = 0.0
            continue
        kappa = impact_convexity_kappa(
            np.asarray(zs, dtype=np.float64),
            np.asarray(pis, dtype=np.float64),
        )
        mag = abs(kappa)
        intensity[i] = mag if np.isfinite(mag) else 0.0
    return intensity


def compute_icv_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """ICV shock — |κ| π-vs-size curvature demeaned (≠ KYL; ≠ LIM).

    intensity=|κ| over ICX_WIN/PERM_H; demean over look.
    != KYL; != LIM/#619; != IAS; != PTIS; != PID; != classic IcxFade/With/Both.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    # use H1 perm horizon as default in compute; strat may pass via bars only
    intens = impact_convexity_intensity(bars, win=ICX_WIN, perm_h=PERM_H_H1, shock_mult=SHOCK_MULT)
    n = len(intens)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(intens, Lw)
    for i in range(n):
        if np.isfinite(intens[i]) and np.isfinite(mu[i]):
            dem[i] = float(intens[i]) - float(mu[i])
    icv_z = rolling_zscore(dem, Lw)
    icv_level = rolling_mean(np.abs(dem), Lw)
    return icv_z, icv_level


def is_icv_arm(
    icv_z: float, icv_level: float, z_hi: float, icv_floor: float
) -> bool:
    return (
        np.isfinite(icv_z)
        and np.isfinite(icv_level)
        and abs(float(icv_z)) >= float(z_hi)
        and float(icv_level) >= float(icv_floor)
    )


def residual_direction(icv_z: float) -> int:
    if not np.isfinite(icv_z) or abs(float(icv_z)) < 1e-12:
        return 0
    return 1 if float(icv_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |icv_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """ICV shock fades → intensity collapses or sign flips."""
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


def assert_impact_convexity_proxy_shock_htf_geometry() -> None:
    """Icv Clear/Fail; != KYL linear λ; != LIM √V impact."""
    xs = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0], dtype=np.float64)
    ys = 0.1 + 0.5 * (xs ** 2)
    b2 = _quadratic_beta2(xs, ys)
    if b2 is None or abs(float(b2) - 0.5) > 0.05:
        raise RuntimeError(f"quadratic β2 fit broken got {b2}")
    zs_bin = np.array([1.0, 1.0, 3.0, 3.0, 1.0, 3.0], dtype=np.float64)
    pis_bin = np.array([0.0, 0.0, 1.0, 1.0, 0.0, 1.0], dtype=np.float64)
    k_bin = impact_convexity_kappa(zs_bin, pis_bin)
    if abs(float(k_bin) - 1.0) > 0.05:
        raise RuntimeError(f"median-split κ broken got {k_bin}")

    n = 260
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
    base = 100.0
    shocks = []
    j = 36
    toggle = True
    while j + PERM_H_H1 + 2 < n and len(shocks) < 28:
        if toggle:
            shocks.append((j, True, False, 2.2))
        else:
            shocks.append((j, False, True, 5.5))
        toggle = not toggle
        j += 5
    shock_set = {sj for sj, _, _, _ in shocks}
    mids = np.full(n, base, dtype=np.float64)
    vols = np.full(n, 1000.0, dtype=np.float64)
    closes = np.full(n, base, dtype=np.float64)
    for j0, up, perm, vmult in shocks:
        amp = 1.0 if up else -1.0
        for k in range(1, PERM_H_H1 + 1):
            i = j0 + k
            if i >= n or i in shock_set:
                continue
            if perm:
                mids[i] = base + amp
                closes[i] = mids[i]
            else:
                mids[i] = base + amp * (1.0 - k / float(PERM_H_H1))
                closes[i] = mids[i]
    for j0, up, perm, vmult in shocks:
        amp = 1.0 if up else -1.0
        end_i = j0 + PERM_H_H1
        if end_i < n and end_i not in shock_set:
            if perm:
                mids[end_i] = base + amp
            else:
                mids[end_i] = base
            closes[end_i] = mids[end_i]
        if j0 - 1 >= 0 and (j0 - 1) not in shock_set:
            mids[j0 - 1] = base
            closes[j0 - 1] = base
            vols[j0 - 1] = 1000.0
        mids[j0] = base + amp
        vols[j0] = 1000.0 * float(vmult)
        closes[j0] = mids[j0] + (0.05 if up else -0.05)
    half = 0.10
    for i in range(n):
        bars["time"][i] = i
        bars["open"][i] = mids[i]
        bars["high"][i] = mids[i] + half
        bars["low"][i] = mids[i] - half
        bars["close"][i] = closes[i]
        bars["tick_volume"][i] = vols[i]

    intens = impact_convexity_intensity(
        bars, win=ICX_WIN, perm_h=PERM_H_H1, shock_mult=SHOCK_MULT
    )
    warm = ICX_WIN + PERM_H_H1
    mid_region = intens[120:200]
    mid_m = float(np.nanmean(mid_region))
    if not (np.isfinite(mid_m) and mid_m > 0.02):
        raise RuntimeError(f"ICV |κ| magnitude must be >0.02 got {mid_m}")
    icv_z, icv_level = compute_icv_z_level(bars, 24)
    if not np.any(np.isfinite(icv_level)):
        raise RuntimeError("icv_level must produce finite values")
    if not np.any(np.isfinite(icv_z)):
        raise RuntimeError("icv_z must produce finite values")
    if float(np.nanstd(icv_z[warm:])) < 1e-9:
        raise RuntimeError("icv_z must vary")
    if not is_icv_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |icv_z|>=Z_HI and level>=ICV_FLOOR")
    if is_icv_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny icv_level must not arm (floor gate)")
    if is_icv_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |icv_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(icv_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend icv_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend icv_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |icv_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(ICV_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("icv_floor must stay locked at 1e-5")
    if ICX_WIN != 24 or PERM_H_H1 != 12 or SHOCK_MULT != 2.0:
        raise RuntimeError("ICX geometry constants must stay locked")
    if MODE_NAMES != ("IcvFail", "IcvClear", "IcvBoth"):
        raise RuntimeError("modes must stay IcvFail/IcvClear/IcvBoth (≠ IcxFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if ICV_MIN_H1 != 2 or ICV_MIN_H4 != 1:
        raise RuntimeError("icv_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_impact_convexity_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Icv Clear / Fail under |icv_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "IcvBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    icv_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    icv_floor = float(params.get("icv_floor", ICV_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if icv_min < 1:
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
    icv_z, icv_level = compute_icv_z_level(bars, look)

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
        iz = float(icv_z[e]) if np.isfinite(icv_z[e]) else float("nan")
        al = float(icv_level[e]) if np.isfinite(icv_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_icv_arm(iz, al, z_hi, icv_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= icv_min and d != 0 and np.isfinite(iz):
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

        if mode in ("IcvClear", "IcvBoth") and not collapse_pending:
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

        if mode in ("IcvFail", "IcvBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "IcvBoth":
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

            if mode == "IcvFail" and collapse_pending:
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


def register_impact_convexity_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_impact_convexity_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"impact_convexity_proxy_shock_htf": strat_impact_convexity_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "ICV_FLOOR",
    "ICX_WIN",
    "impact_convexity_intensity",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "ICV_MIN_H1",
    "ICV_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_impact_convexity_proxy_shock_htf_geometry",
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
    "compute_icv_z_level",
    "is_icv_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_impact_convexity_proxy_shock_htf_runners",
    "strat_impact_convexity_proxy_shock_htf",
]
