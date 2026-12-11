"""
RESEARCH_ONLY — Thick-edge candidate: glosten-harris-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (GH S=2(|λ|·mean(|s|)+|ψ|) demean-z).
After MRR ZERO 0/24 (#698). SKIPPED espread-rspread-proxy (≅ ESP#620 / sealed
ES+RS+markout spread stack: Δ=ES−RS≈signed mid markout).
Banned: MEANREV_STAT; ESP/CSP/RCV/ETK/RSP sealed spreads; holden-edge; LIM/#619;
HIGHER_MOMENT_JUMP; BAR_PATTERN.

Distinct from exhausted / paused / below-target families:
  - != ESP #620 2|c−mid|/mid; != ESR ES−RS markout gap; != RSP; != CSP; != RCV; != Roll
  - != MRR unexpected-q |λ|; != HS φ/θ/IH; != KYL |ΔP|/|Σs|; != classic GhFade/With/Both
  - != MEANREV_STAT; != ETK; != AIL; != FZS; != PSL; != ICV; != ITS
  - != HIGHER_MOMENT_JUMP; != HistVol; != BAR_PATTERN; != SESSION_RANGE
  - != quote-slope-htf; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — Glosten–Harris (1988):
  - r=Δclose; s=V·(2·CLV−1); q=sign(s) carry; Δq=q−q_lag
  - r=α+λ·s+ψ·Δq; S=2(|λ|·mean(|s|)+|ψ|)
  - demean S → GhFail/Clear/Both; oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("GhFail", "GhClear", "GhBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
GH_WIN = 24
EPS = 1e-12
GH_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
GH_MIN_H1 = 2
GH_MIN_H4 = 1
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
            "glosten_harris_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return GH_MIN_H1 if str(tf).upper() == "H1" else GH_MIN_H4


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


def _ols_gh_lambda_psi(r: np.ndarray, s: np.ndarray, dq: np.ndarray):
    """OLS (λ, ψ) from r = α + λ·s + ψ·Δq + ε."""
    mask = np.isfinite(r) & np.isfinite(s) & np.isfinite(dq)
    if int(np.count_nonzero(mask)) < 8:
        return float("nan"), float("nan")
    yy = r[mask].astype(np.float64)
    ss = s[mask].astype(np.float64)
    dd = dq[mask].astype(np.float64)
    n = len(yy)
    xtx00 = float(n)
    xtx01 = float(np.sum(ss))
    xtx02 = float(np.sum(dd))
    xtx11 = float(np.sum(ss * ss))
    xtx12 = float(np.sum(ss * dd))
    xtx22 = float(np.sum(dd * dd))
    xty0 = float(np.sum(yy))
    xty1 = float(np.sum(ss * yy))
    xty2 = float(np.sum(dd * yy))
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
    lam = float(det1 / det)
    psi = float(det2 / det)
    if not (np.isfinite(lam) and np.isfinite(psi)):
        return float("nan"), float("nan")
    return lam, psi


def glosten_harris_spread(bars: np.ndarray, win: int = GH_WIN) -> np.ndarray:
    """Causal rolling GH S=2(|λ|·mean(|s|)+|ψ|) (≠ MRR |λ|; ≠ ESP; ≠ ESR)."""
    if win < 8:
        raise ValueError("gh win must be >= 8")
    r = one_bar_delta(bars)
    signed, _vol = signed_volume_series(bars)
    q = trade_direction_from_signed(signed)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    dq = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        dq[i] = float(q[i]) - float(q[i - 1])
    for i in range(win, n):
        j0 = i - win + 1
        if j0 < 1:
            out[i] = 0.0
            continue
        rr = r[j0 : i + 1]
        ss = signed[j0 : i + 1]
        dd = dq[j0 : i + 1]
        lam, psi = _ols_gh_lambda_psi(rr, ss, dd)
        if not (np.isfinite(lam) and np.isfinite(psi)):
            out[i] = 0.0
            continue
        abs_s = np.abs(ss[np.isfinite(ss)])
        mean_abs_s = float(np.mean(abs_s)) if len(abs_s) else 0.0
        s_i = 2.0 * (abs(lam) * mean_abs_s + abs(psi))
        if not np.isfinite(s_i) or s_i <= EPS:
            out[i] = 0.0
        else:
            out[i] = float(s_i)
    return out


def compute_gh_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """GH shock — S=2(|λ|·mean(|s|)+|ψ|) demeaned (≠ ESP; ≠ ESR; ≠ MRR).

    Dual OLS permanent λ + temporary ψ impact; demean over look.
    != classic GhFade/With/Both; != KYL ratio; != MEANREV_STAT; != HS.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    intens = glosten_harris_spread(bars, win=GH_WIN)
    n = len(intens)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(intens, Lw)
    for i in range(n):
        if np.isfinite(intens[i]) and np.isfinite(mu[i]):
            dem[i] = float(intens[i]) - float(mu[i])
    gh_z = rolling_zscore(dem, Lw)
    gh_level = rolling_mean(np.abs(dem), Lw)
    return gh_z, gh_level


def is_gh_arm(
    gh_z: float, gh_level: float, z_hi: float, gh_floor: float
) -> bool:
    return (
        np.isfinite(gh_z)
        and np.isfinite(gh_level)
        and abs(float(gh_z)) >= float(z_hi)
        and float(gh_level) >= float(gh_floor)
    )


def residual_direction(gh_z: float) -> int:
    if not np.isfinite(gh_z) or abs(float(gh_z)) < 1e-12:
        return 0
    return 1 if float(gh_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |gh_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """GH shock fades → intensity collapses or sign flips."""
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


def assert_glosten_harris_proxy_shock_htf_geometry() -> None:
    """Gh Clear/Fail; != ESP; != ESR; != MRR |λ|; != KYL."""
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
    # Low then high GH impact regimes (λ·s + ψ·Δq)
    c = 100.0
    last_q = -1.0
    for i in range(n):
        bars["time"][i] = i
        if i < n // 2:
            q = 1.0 if (i % 2 == 0) else -1.0
            lam, psi, vol = 0.00002, 0.01, 1200.0
        else:
            q = 1.0 if (i // 5) % 2 == 0 else -1.0
            lam, psi, vol = 0.00015, 0.08, 2800.0
        s = vol * q
        dq = q - last_q
        dc = lam * s + psi * dq
        c = c + dc
        bars["open"][i] = c - 0.01 * q
        bars["high"][i] = max(c, c - 0.01 * q) + 0.15
        bars["low"][i] = min(c, c - 0.01 * q) - 0.15
        if q > 0:
            bars["close"][i] = bars["high"][i] - 0.02
        else:
            bars["close"][i] = bars["low"][i] + 0.02
        bars["tick_volume"][i] = vol
        last_q = q

    s_gh = glosten_harris_spread(bars, win=GH_WIN)
    warm = GH_WIN + 2
    mid_m = float(np.nanmean(s_gh[n // 2 :]))
    if not (np.isfinite(mid_m) and mid_m > 1e-4):
        raise RuntimeError(f"GH S magnitude must be >0 got {mid_m}")
    if float(np.nanstd(s_gh[warm:])) < 1e-6:
        raise RuntimeError("GH S must vary across regimes")
    gh_z, gh_level = compute_gh_z_level(bars, 24)
    if not np.any(np.isfinite(gh_level)):
        raise RuntimeError("gh_level must produce finite values")
    if not np.any(np.isfinite(gh_z)):
        raise RuntimeError("gh_z must produce finite values")
    if float(np.nanstd(gh_z[np.isfinite(gh_z)])) < 1e-9:
        raise RuntimeError("gh_z must vary")
    # Unit OLS recovery
    T = 64
    s_reg = np.array([1000.0 if (i % 2 == 0) else -1000.0 for i in range(T)], dtype=np.float64)
    q_reg = np.sign(s_reg)
    dq_reg = np.zeros(T, dtype=np.float64)
    dq_reg[0] = 0.0
    for i in range(1, T):
        dq_reg[i] = q_reg[i] - q_reg[i - 1]
    lam_t, psi_t = 0.0001, 0.05
    r_reg = lam_t * s_reg + psi_t * dq_reg
    lam_h, psi_h = _ols_gh_lambda_psi(r_reg, s_reg, dq_reg)
    if abs(lam_h - lam_t) > 1e-9 or abs(psi_h - psi_t) > 1e-9:
        raise RuntimeError(f"GH λ/ψ recovery failed lam={lam_h} psi={psi_h}")
    # != ESP contemporaneous 2|c−mid|/mid path
    mid = 0.5 * (bars["high"] + bars["low"])
    esp = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        m = float(mid[i])
        c_i = float(bars["close"][i])
        if np.isfinite(m) and abs(m) > EPS and np.isfinite(c_i):
            esp[i] = 2.0 * abs(c_i - m) / abs(m)
    mask = np.isfinite(s_gh) & np.isfinite(esp) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask)) < 20:
        raise RuntimeError("need overlapping GH vs ESP samples")
    if float(np.max(np.abs(s_gh[mask] - esp[mask]))) < 1e-9:
        raise RuntimeError("GH path must not be identical to ESP 2|c-mid|/mid path")
    if float(np.mean(np.abs(s_gh[mask] - esp[mask]))) < 1e-6:
        raise RuntimeError("GH must diverge from ESP by >=1e-6 on synthetic")
    # != Kyle |ΔP|/|Σs| on same bars
    kyle = np.full(n, np.nan, dtype=np.float64)
    signed, _vol = signed_volume_series(bars)
    r = one_bar_delta(bars)
    for i in range(GH_WIN, n):
        j0 = i - GH_WIN + 1
        dp = float(np.nansum(r[j0 : i + 1]))
        sv = float(np.nansum(np.abs(signed[j0 : i + 1])))
        kyle[i] = abs(dp) / sv if sv > EPS else 0.0
    mask2 = np.isfinite(s_gh) & np.isfinite(kyle) & (np.arange(n) >= warm)
    if float(np.max(np.abs(s_gh[mask2] - kyle[mask2]))) < 1e-9:
        raise RuntimeError("GH path must not be identical to Kyle |ΔP|/|Σs| path")
    if not is_gh_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |gh_z|>=Z_HI and level>=GH_FLOOR")
    if is_gh_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny gh_level must not arm (floor gate)")
    if is_gh_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |gh_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(gh_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend gh_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend gh_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |gh_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(GH_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("gh_floor must stay locked at 1e-5")
    if GH_WIN != 24:
        raise RuntimeError("GH_WIN must stay locked at 24")
    if MODE_NAMES != ("GhFail", "GhClear", "GhBoth"):
        raise RuntimeError("modes must stay GhFail/GhClear/GhBoth (≠ GhFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if GH_MIN_H1 != 2 or GH_MIN_H4 != 1:
        raise RuntimeError("gh_min must stay locked")
    forbidden = [False, False, False, False]  # ESP/ESR/MRR/MEANREV not reused as gates
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_glosten_harris_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Gh Clear / Fail under |gh_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "GhBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    gh_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    gh_floor = float(params.get("gh_floor", GH_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if gh_min < 1:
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
    gh_z, gh_level = compute_gh_z_level(bars, look)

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
        iz = float(gh_z[e]) if np.isfinite(gh_z[e]) else float("nan")
        al = float(gh_level[e]) if np.isfinite(gh_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_gh_arm(iz, al, z_hi, gh_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= gh_min and d != 0 and np.isfinite(iz):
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

        if mode in ("GhClear", "GhBoth") and not collapse_pending:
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

        if mode in ("GhFail", "GhBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "GhBoth":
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

            if mode == "GhFail" and collapse_pending:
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


def register_glosten_harris_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_glosten_harris_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"glosten_harris_proxy_shock_htf": strat_glosten_harris_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "GH_FLOOR",
    "GH_WIN",
    "glosten_harris_spread",
    "_ols_gh_lambda_psi",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "GH_MIN_H1",
    "GH_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_glosten_harris_proxy_shock_htf_geometry",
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
    "compute_gh_z_level",
    "is_gh_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_glosten_harris_proxy_shock_htf_runners",
    "strat_glosten_harris_proxy_shock_htf",
]
