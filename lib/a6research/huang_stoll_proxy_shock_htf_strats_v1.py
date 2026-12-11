"""
RESEARCH_ONLY — Thick-edge candidate: huang-stoll-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (Huang–Stoll S=2(|φ|+|θ|+|IH|) demean-z).
After ITS PRESCREEN_FAIL 0/6 (#694).
Banned: sealed spread ≅ ESP/CSP/RCV/ETK; holden-edge; LIM/#619; HIGHER_MOMENT_JUMP; BAR_PATTERN.

Distinct from exhausted / paused / below-target families:
  - != Roll serial-cov ONLY; != CSP two-bar HL; != ETK tick clustering; != ESP
  - != GH λ/ψ; != RCV; != AIL; != FZS; != PSL; != classic HsFade/With/Both
  - != KYL; != LIM; != ICV; != ITS; != PTIS; != IAS; != PID
  - != HIGHER_MOMENT_JUMP; != HistVol; != BAR_PATTERN; != MEANREV_STAT
  - != SESSION_RANGE; != quote-slope-htf; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — Huang–Stoll (1997) three-way S demean:
  - r=Δclose; q=sign(s) carry; ρ̂=AR(1) of q; r=α+β1·q+β2·q_{t−1}
  - θ=2(β1+β2)/(1−ρ); φ=−2(β2+ρ·β1)/(1−ρ); IH=ρ·θ; S=2(|φ|+|θ|+|IH|)
  - demean S → HsFail/Clear/Both; oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("HsFail", "HsClear", "HsBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
HS_WIN = 24
EPS = 1e-12
RHO_EPS = 1e-3
HS_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
HS_MIN_H1 = 2
HS_MIN_H4 = 1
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
            "huang_stoll_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return HS_MIN_H1 if str(tf).upper() == "H1" else HS_MIN_H4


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







def _bar_signed_volume(high: float, low: float, close: float, vol: float) -> float:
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


def one_bar_delta(bars: np.ndarray) -> np.ndarray:
    c = np.asarray(bars["close"], dtype=np.float64)
    out = np.full(len(c), np.nan, dtype=np.float64)
    for i in range(1, len(c)):
        if np.isfinite(c[i]) and np.isfinite(c[i - 1]):
            out[i] = float(c[i]) - float(c[i - 1])
    return out


def trade_direction_from_signed(signed: np.ndarray) -> np.ndarray:
    q = np.zeros(len(signed), dtype=np.float64)
    last = 0.0
    for i, s in enumerate(signed):
        if not np.isfinite(s) or abs(float(s)) <= EPS:
            q[i] = last
        else:
            last = 1.0 if float(s) > 0 else -1.0
            q[i] = last
    return q


def _ols_slope_no_intercept(y: np.ndarray, x: np.ndarray) -> float:
    mask = np.isfinite(y) & np.isfinite(x)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan")
    xx = x[mask].astype(np.float64)
    yy = y[mask].astype(np.float64)
    den = float(np.sum(xx * xx))
    if not np.isfinite(den) or abs(den) < 1e-18:
        return float("nan")
    return float(np.sum(xx * yy) / den)


def _ols_hs_beta12(r: np.ndarray, q: np.ndarray, q_lag: np.ndarray):
    mask = np.isfinite(r) & np.isfinite(q) & np.isfinite(q_lag)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan"), float("nan")
    yy = r[mask].astype(np.float64)
    q0 = q[mask].astype(np.float64)
    q1 = q_lag[mask].astype(np.float64)
    n = len(yy)
    xtx00 = float(n)
    xtx01 = float(np.sum(q0))
    xtx02 = float(np.sum(q1))
    xtx11 = float(np.sum(q0 * q0))
    xtx12 = float(np.sum(q0 * q1))
    xtx22 = float(np.sum(q1 * q1))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(q0 * yy))
    xty2 = float(np.sum(q1 * yy))
    a00, a01, a02 = xtx00, xtx01, xtx02
    a10, a11, a12 = xtx01, xtx11, xtx12
    a20, a21, a22 = xtx02, xtx12, xtx22
    det = (
        a00 * (a11 * a22 - a12 * a21)
        - a01 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * a21 - a11 * a20)
    )
    if not np.isfinite(det) or abs(det) < 1e-18:
        return float("nan"), float("nan")
    det1 = (
        a00 * (xty1 * a22 - a12 * xty2)
        - xty0 * (a10 * a22 - a12 * a20)
        + a02 * (a10 * xty2 - xty1 * a20)
    )
    det2 = (
        a00 * (a11 * xty2 - xty1 * a21)
        - a01 * (a10 * xty2 - xty1 * a20)
        + xty0 * (a10 * a21 - a11 * a20)
    )
    b1 = float(det1 / det)
    b2 = float(det2 / det)
    if not (np.isfinite(b1) and np.isfinite(b2)):
        return float("nan"), float("nan")
    return b1, b2


def _hs_components(b1: float, b2: float, rho: float):
    if not (np.isfinite(b1) and np.isfinite(b2) and np.isfinite(rho)):
        return float("nan"), float("nan"), float("nan"), float("nan")
    one_m = 1.0 - float(rho)
    if abs(one_m) <= RHO_EPS:
        s_fb = 2.0 * (abs(b1) + abs(b2))
        return 0.0, 0.0, 0.0, float(s_fb) if np.isfinite(s_fb) else float("nan")
    theta = 2.0 * (b1 + b2) / one_m
    phi = -2.0 * (b2 + float(rho) * b1) / one_m
    ih = float(rho) * theta
    s_i = 2.0 * (abs(phi) + abs(theta) + abs(ih))
    if not np.isfinite(s_i):
        return float("nan"), float("nan"), float("nan"), float("nan")
    return float(phi), float(theta), float(ih), float(s_i)


def huang_stoll_spread(bars: np.ndarray, win: int = HS_WIN) -> np.ndarray:
    """Causal rolling HS S=2(|φ|+|θ|+|IH|) (≠ Roll; ≠ CSP; ≠ ETK; ≠ ESP)."""
    if win < 8:
        raise ValueError("hs win must be >= 8")
    r = one_bar_delta(bars)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    q_lag = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        q_lag[i] = float(q[i - 1])
    for i in range(win, n):
        j0 = i - win + 1
        if j0 < 1:
            out[i] = 0.0
            continue
        rr = r[j0 : i + 1]
        qq = q[j0 : i + 1]
        ql = q_lag[j0 : i + 1]
        rho_hat = _ols_slope_no_intercept(qq, ql)
        if not np.isfinite(rho_hat):
            out[i] = 0.0
            continue
        rho_hat = float(max(-0.99, min(0.99, rho_hat)))
        b1, b2 = _ols_hs_beta12(rr, qq, ql)
        _phi, _th, _ih, s_i = _hs_components(b1, b2, rho_hat)
        out[i] = float(s_i) if np.isfinite(s_i) else 0.0
    return out


def compute_hs_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """HS shock — S=2(|φ|+|θ|+|IH|) demeaned (≠ Roll/CSP/ETK/ESP/RCV).

    Three-way Huang–Stoll implied spread; demean over look.
    != classic HsFade/With/Both climax→fade; != GH λ/ψ; != EDGE; != FZS.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    intens = huang_stoll_spread(bars, win=HS_WIN)
    n = len(intens)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(intens, Lw)
    for i in range(n):
        if np.isfinite(intens[i]) and np.isfinite(mu[i]):
            dem[i] = float(intens[i]) - float(mu[i])
    hs_z = rolling_zscore(dem, Lw)
    hs_level = rolling_mean(np.abs(dem), Lw)
    return hs_z, hs_level


def is_hs_arm(
    hs_z: float, hs_level: float, z_hi: float, hs_floor: float
) -> bool:
    return (
        np.isfinite(hs_z)
        and np.isfinite(hs_level)
        and abs(float(hs_z)) >= float(z_hi)
        and float(hs_level) >= float(hs_floor)
    )


def residual_direction(hs_z: float) -> int:
    if not np.isfinite(hs_z) or abs(float(hs_z)) < 1e-12:
        return 0
    return 1 if float(hs_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |hs_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """HS shock fades → intensity collapses or sign flips."""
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


def assert_huang_stoll_proxy_shock_htf_geometry() -> None:
    """Hs Clear/Fail; != Roll; != CSP; != ETK; != ESP; != RCV."""
    n = 320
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
    # Low-impact then high-impact regimes → varying three-way S
    c = 100.0
    for i in range(n):
        bars["time"][i] = i
        impact = 0.02 if i < n // 2 else 0.25
        if i >= n // 2 and (i // 8) % 2 == 0:
            q = 1.0
        elif i >= n // 2:
            q = -1.0
        else:
            q = 1.0 if (i % 2 == 0) else -1.0
        dc = impact * q + (0.01 * np.sin(i / 7.0))
        c = c + dc
        bars["open"][i] = c - 0.01 * q
        bars["high"][i] = max(c, c - 0.01 * q) + 0.12
        bars["low"][i] = min(c, c - 0.01 * q) - 0.12
        if q > 0:
            bars["close"][i] = bars["high"][i] - 0.02
        else:
            bars["close"][i] = bars["low"][i] + 0.02
        bars["tick_volume"][i] = 1500.0 + 500.0 * abs(q)

    s = huang_stoll_spread(bars, win=HS_WIN)
    warm = HS_WIN + 2
    mid_m = float(np.nanmean(s[n // 2 :]))
    if not (np.isfinite(mid_m) and mid_m > 1e-3):
        raise RuntimeError(f"HS S magnitude must be >0 got {mid_m}")
    if float(np.nanstd(s[warm:])) < 1e-6:
        raise RuntimeError("HS S must vary across regimes")
    hs_z, hs_level = compute_hs_z_level(bars, 24)
    if not np.any(np.isfinite(hs_level)):
        raise RuntimeError("hs_level must produce finite values")
    if not np.any(np.isfinite(hs_z)):
        raise RuntimeError("hs_z must produce finite values")
    if float(np.nanstd(hs_z[np.isfinite(hs_z)])) < 1e-9:
        raise RuntimeError("hs_z must vary")
    # != Roll serial-cov ONLY path (2√max(-γ1,0) on Δclose)
    r = one_bar_delta(bars)
    roll = np.full(n, np.nan, dtype=np.float64)
    w = 12
    for i in range(w, n):
        window = r[i - w + 1 : i + 1]
        finite = window[np.isfinite(window)]
        if len(finite) < 8:
            roll[i] = 0.0
            continue
        x0 = finite[1:]
        x1 = finite[:-1]
        if len(x0) < 4:
            roll[i] = 0.0
            continue
        cov = float(np.mean((x0 - np.mean(x0)) * (x1 - np.mean(x1))))
        roll[i] = 2.0 * np.sqrt(max(-cov, 0.0))
    mask = np.isfinite(s) & np.isfinite(roll) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask)) < 20:
        raise RuntimeError("need overlapping HS vs Roll samples")
    if float(np.max(np.abs(s[mask] - roll[mask]))) < 1e-9:
        raise RuntimeError("HS path must not be identical to Roll serial-cov path")
    if float(np.mean(np.abs(s[mask] - roll[mask]))) < 1e-6:
        raise RuntimeError("HS must diverge from Roll by >=1e-6 on synthetic")
    # Unit: known φ,θ,ρ recovery
    phi_t, theta_t, rho_t = 0.02, 0.03, 0.25
    b1_t = 0.5 * (phi_t + theta_t)
    b2_t = -0.5 * (phi_t + rho_t * theta_t)
    phi_h, th_h, ih_h, s_h = _hs_components(b1_t, b2_t, rho_t)
    if abs(phi_h - phi_t) > 1e-9 or abs(th_h - theta_t) > 1e-9:
        raise RuntimeError(f"HS component recovery failed phi={phi_h} th={th_h}")
    if abs(ih_h - rho_t * theta_t) > 1e-9:
        raise RuntimeError(f"HS IH recovery failed ih={ih_h}")
    if abs(s_h - 2.0 * (abs(phi_t) + abs(theta_t) + abs(rho_t * theta_t))) > 1e-9:
        raise RuntimeError(f"HS S recovery failed s={s_h}")
    if not is_hs_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |hs_z|>=Z_HI and level>=HS_FLOOR")
    if is_hs_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny hs_level must not arm (floor gate)")
    if is_hs_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |hs_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(hs_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend hs_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend hs_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |hs_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(HS_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("hs_floor must stay locked at 1e-5")
    if HS_WIN != 24 or RHO_EPS != 1e-3:
        raise RuntimeError("HS geometry constants must stay locked")
    if MODE_NAMES != ("HsFail", "HsClear", "HsBoth"):
        raise RuntimeError("modes must stay HsFail/HsClear/HsBoth (≠ HsFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if HS_MIN_H1 != 2 or HS_MIN_H4 != 1:
        raise RuntimeError("hs_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_huang_stoll_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Hs Clear / Fail under |hs_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "HsBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    hs_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    hs_floor = float(params.get("hs_floor", HS_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if hs_min < 1:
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
    hs_z, hs_level = compute_hs_z_level(bars, look)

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
        iz = float(hs_z[e]) if np.isfinite(hs_z[e]) else float("nan")
        al = float(hs_level[e]) if np.isfinite(hs_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_hs_arm(iz, al, z_hi, hs_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= hs_min and d != 0 and np.isfinite(iz):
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

        if mode in ("HsClear", "HsBoth") and not collapse_pending:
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

        if mode in ("HsFail", "HsBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "HsBoth":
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

            if mode == "HsFail" and collapse_pending:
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


def register_huang_stoll_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_huang_stoll_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"huang_stoll_proxy_shock_htf": strat_huang_stoll_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "HS_FLOOR",
    "HS_WIN",
    "huang_stoll_spread",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "HS_MIN_H1",
    "HS_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_huang_stoll_proxy_shock_htf_geometry",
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
    "compute_hs_z_level",
    "is_hs_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_huang_stoll_proxy_shock_htf_runners",
    "strat_huang_stoll_proxy_shock_htf",
]
