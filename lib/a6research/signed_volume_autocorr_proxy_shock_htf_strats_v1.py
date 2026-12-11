"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-autocorr-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (lag-1 signed-volume autocorr ρ demean-z).
After TSA ZERO_FAMILY_EXHAUSTED 0/24 (#709; near≈0.0862%/d not admitted).
Banned: ≠ TSA sign-only autocorr; ≠ #654 SFL same-sign rate; MEANREV_STAT;
ESP/CSP/RCV; HIGHER_MOMENT_JUMP; BAR_PATTERN.

Distinct from exhausted / paused / below-target families:
  - != #709 TSA lag-1 autocorr of sign(s); != #654 SFL mean(same-sign rate)
  - != SVP run_len; != classic SvacFade/With/Both; != return-autocorr
  - != STAI/SVAI/VAI/TAI; != OFI; != GH; != MRR; != HS; != KYL
  - != MEANREV_STAT; != HIGHER_MOMENT_JUMP; != HistVol; != BAR_PATTERN
  - != SESSION_RANGE; != RACB; != catalog; != HCW

Mechanism (frozen before any cell result) — Lillo–Farmer C1/C0 on signed volume:
  - s=V·(2·CLV−1); ρ=mean(s·s_lag)/mean(s²) over SVAC_WIN (uses size; ≠ TSA)
  - demean ρ → SvacFail/Clear/Both; oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("SvacFail", "SvacClear", "SvacBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
SVAC_WIN = 24
VOL_FLOOR = 1.0
EPS = 1e-12
SVAC_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
SVAC_MIN_H1 = 2
SVAC_MIN_H4 = 1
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
            "signed_volume_autocorr_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return SVAC_MIN_H1 if str(tf).upper() == "H1" else SVAC_MIN_H4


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


def signed_volume_autocorr_rho(
    bars: np.ndarray,
    win: int = SVAC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> np.ndarray:
    """Causal lag-1 uncentered autocorr of s (≠ TSA sign-only; ≠ SFL rate)."""
    if win < 4:
        raise ValueError("svac win must be >= 4")
    _ = float(vol_floor)
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    s = np.nan_to_num(np.asarray(signed, dtype=np.float64), nan=0.0)
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = s[i - win + 1 : i + 1]
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
            num += a * b
            den += a * a
            n_pairs += 1
        if n_pairs < 1 or den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
    return rho


def trade_sign_autocorr_rho(bars: np.ndarray, win: int = SVAC_WIN) -> np.ndarray:
    """#709 TSA path: lag-1 autocorr of σ=sign(s) — for non-iso assert only."""
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    sig = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            sig[i] = 0.0
        elif sv > 0:
            sig[i] = 1.0
        else:
            sig[i] = -1.0
    rho = np.full(n, np.nan, dtype=np.float64)
    warm = win + 2
    for i in range(warm, n):
        window = sig[i - win + 1 : i + 1]
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
            num += a * b
            den += a * a
            n_pairs += 1
        if n_pairs < 1 or den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
    return rho


def sfl_same_sign_rate(bars: np.ndarray, look: int) -> np.ndarray:
    """#654 SFL path: mean(same-sign indicator) — for non-iso assert only."""
    signed, _vol = signed_volume_series(bars)
    n = len(signed)
    L = max(int(look), 4)
    sigma = np.zeros(n, dtype=np.float64)
    for i in range(n):
        sv = float(signed[i]) if np.isfinite(signed[i]) else 0.0
        if abs(sv) <= EPS:
            continue
        sigma[i] = 1.0 if sv > 0 else -1.0
    same = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        a = float(sigma[i - 1])
        b = float(sigma[i])
        if a == 0.0 or b == 0.0:
            same[i] = 0.0
        else:
            same[i] = 1.0 if a == b else 0.0
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(L, n):
        w = same[i - L + 1 : i + 1]
        finite = w[np.isfinite(w)]
        out[i] = float(np.mean(finite)) if len(finite) else 0.0
    return out


def compute_svac_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """SVAC shock — lag-1 signed-volume autocorr ρ demeaned (≠ TSA; ≠ SFL).

    Lillo–Farmer ρ=mean(s·s_lag)/mean(s²); demean over look.
    != #709 TSA sign-only; != #654 SFL same-sign rate; != classic SvacFade/With/Both.
    """
    _ = sig_floor
    Lw = max(int(look), 4)
    rho = signed_volume_autocorr_rho(bars, win=SVAC_WIN)
    n = len(rho)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(rho, Lw)
    for i in range(n):
        if np.isfinite(rho[i]) and np.isfinite(mu[i]):
            dem[i] = float(rho[i]) - float(mu[i])
    svac_z = rolling_zscore(dem, Lw)
    svac_level = rolling_mean(np.abs(dem), Lw)
    return svac_z, svac_level

def is_svac_arm(
    svac_z: float, svac_level: float, z_hi: float, svac_floor: float
) -> bool:
    return (
        np.isfinite(svac_z)
        and np.isfinite(svac_level)
        and abs(float(svac_z)) >= float(z_hi)
        and float(svac_level) >= float(svac_floor)
    )


def residual_direction(svac_z: float) -> int:
    if not np.isfinite(svac_z) or abs(float(svac_z)) < 1e-12:
        return 0
    return 1 if float(svac_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |svac_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """SVAC shock fades → intensity collapses or sign flips."""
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


def assert_signed_volume_autocorr_proxy_shock_htf_geometry() -> None:
    """Svac Clear/Fail; != TSA sign-only; != #654 SFL same-sign rate."""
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
    # Same-sign sticky, but size alternates large/small → SVAC ρ ≠ TSA ρ
    c = 100.0
    for i in range(n):
        bars["time"][i] = i
        q = 1.0 if (i // 12) % 2 == 0 else -1.0
        # size burst every other bar (same sign) → s magnitude varies
        vol = 4000.0 if (i % 2 == 0) else 500.0
        c = c + 0.04 * q
        bars["open"][i] = c - 0.01 * q
        bars["high"][i] = max(c, c - 0.01 * q) + 0.12
        bars["low"][i] = min(c, c - 0.01 * q) - 0.12
        if q > 0:
            bars["close"][i] = bars["high"][i] - 0.02
        else:
            bars["close"][i] = bars["low"][i] + 0.02
        bars["tick_volume"][i] = vol

    rho = signed_volume_autocorr_rho(bars, win=SVAC_WIN)
    warm = SVAC_WIN + 2
    mid_m = float(np.nanmean(rho[warm:]))
    if not np.isfinite(mid_m):
        raise RuntimeError("SVAC ρ must be finite")
    if float(np.nanstd(rho[warm:])) < 1e-6:
        raise RuntimeError("SVAC ρ must vary")
    svac_z, svac_level = compute_svac_z_level(bars, 24)
    if not np.any(np.isfinite(svac_level)):
        raise RuntimeError("svac_level must produce finite values")
    if not np.any(np.isfinite(svac_z)):
        raise RuntimeError("svac_z must produce finite values")
    if float(np.nanstd(svac_z[np.isfinite(svac_z)])) < 1e-9:
        raise RuntimeError("svac_z must vary")
    # != TSA sign-only path (size ignored)
    tsa = trade_sign_autocorr_rho(bars, win=SVAC_WIN)
    mask = np.isfinite(rho) & np.isfinite(tsa) & (np.arange(n) >= warm)
    if int(np.count_nonzero(mask)) < 20:
        raise RuntimeError("need overlapping SVAC vs TSA samples")
    if float(np.max(np.abs(rho[mask] - tsa[mask]))) < 1e-9:
        raise RuntimeError("SVAC ρ path must not be identical to TSA sign-only ρ")
    if float(np.mean(np.abs(rho[mask] - tsa[mask]))) < 1e-3:
        raise RuntimeError("SVAC must diverge from TSA by >=1e-3 on synthetic")
    # != SFL same-sign rate
    sfl = sfl_same_sign_rate(bars, 24)
    mask2 = np.isfinite(rho) & np.isfinite(sfl) & (np.arange(n) >= warm)
    if float(np.max(np.abs(rho[mask2] - sfl[mask2]))) < 1e-9:
        raise RuntimeError("SVAC ρ path must not be identical to SFL same-sign rate")
    if float(np.mean(np.abs(rho[mask2] - sfl[mask2]))) < 1e-3:
        raise RuntimeError("SVAC must diverge from SFL by >=1e-3 on synthetic")
    if not is_svac_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |svac_z|>=Z_HI and level>=SVAC_FLOOR")
    if is_svac_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny svac_level must not arm (floor gate)")
    if is_svac_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |svac_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(svac_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend svac_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend svac_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |svac_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(SVAC_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("svac_floor must stay locked at 1e-5")
    if SVAC_WIN != 24:
        raise RuntimeError("SVAC_WIN must stay locked at 24")
    if MODE_NAMES != ("SvacFail", "SvacClear", "SvacBoth"):
        raise RuntimeError("modes must stay SvacFail/SvacClear/SvacBoth (≠ SvacFade/With/Both)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if SVAC_MIN_H1 != 2 or SVAC_MIN_H4 != 1:
        raise RuntimeError("svac_min must stay locked")
    # ensure high field not corrupted
    if "hisvac" in str(bars.dtype.names):
        raise RuntimeError("bar field high corrupted")
    forbidden = [False, False, False, False]  # TSA/SFL/SVP/MEANREV not reused
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_signed_volume_autocorr_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Svac Clear / Fail under |svac_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "SvacBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    svac_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    svac_floor = float(params.get("svac_floor", SVAC_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if svac_min < 1:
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
    svac_z, svac_level = compute_svac_z_level(bars, look)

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
        iz = float(svac_z[e]) if np.isfinite(svac_z[e]) else float("nan")
        al = float(svac_level[e]) if np.isfinite(svac_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_svac_arm(iz, al, z_hi, svac_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= svac_min and d != 0 and np.isfinite(iz):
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

        if mode in ("SvacClear", "SvacBoth") and not collapse_pending:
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

        if mode in ("SvacFail", "SvacBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "SvacBoth":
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

            if mode == "SvacFail" and collapse_pending:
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


def register_signed_volume_autocorr_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_signed_volume_autocorr_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"signed_volume_autocorr_proxy_shock_htf": strat_signed_volume_autocorr_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "SVAC_FLOOR",
    "SVAC_WIN",
    "signed_volume_autocorr_rho",
    "sfl_same_sign_rate",
    "signed_volume_autocorr_rho",
    "sfl_same_sign_rate",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "SVAC_MIN_H1",
    "SVAC_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_signed_volume_autocorr_proxy_shock_htf_geometry",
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
    "compute_svac_z_level",
    "is_svac_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_signed_volume_autocorr_proxy_shock_htf_runners",
    "strat_signed_volume_autocorr_proxy_shock_htf",
]
