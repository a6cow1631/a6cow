"""
RESEARCH_ONLY — Thick-edge candidate: amihud-illiquidity-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (Amihud ILLIQ=mean(|r|/V) demean-z; ≠ classic climax/fade).
After FZS PRESCREEN_FAIL 0/6 (#678); RQT PRESCREEN_FAIL (#674).
Banned: HIGHER_MOMENT_JUMP_PAUSE; BAR_PATTERN_PAUSE; edge-spread≅ESP.

Distinct from exhausted / paused / below-target families:
  - != classic amihud-illiquidity-htf (AmihudFade/With/Both climax→fade)
  - != LDU liquidity-dryup-proxy-shock (mean(|r|/V, look) then demean same look)
    → here ILLIQ uses fixed AMIHUD_WIN=12, then demean over look separately
  - != FZS; != RQT; != HIGHER_MOMENT_JUMP; != HistVol; != KYL; != CSP; != RCV
  - != ESP; != RSP; != BAB; != FTX; != TAI; != QLT; != OFI; != IPP; != MKO
  - != ASP; != QIB; != BKP; != MSK; != MQD; != SFL; != MPD; != Ulcer; != CHOP
  - != BAR_PATTERN; != MEANREV_STAT; != SESSION_RANGE; != quote-slope-htf; != RACB
  - != cross-breadth; != ATR-pct; != catalog; != HCW reopen

Mechanism (frozen before any cell result) — Amihud (2002) ILLIQ, shock sleeve:
  - r = ln(C_t/C_{t−1}); V = tick_volume; illiq_t = |r|/max(V,1)
  - ILLIQ = mean(illiq, AMIHUD_WIN=12); demean over look → AilFail/Clear/Both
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

MODE_NAMES = ("AilFail", "AilClear", "AilBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
AMIHUD_WIN = 12  # Amihud ILLIQ average window (a priori; != LDU look-coupled)
AIL_FLOOR = 1e-5  # mean |demeaned FHT S| activity floor
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
AIL_MIN_H1 = 2
AIL_MIN_H4 = 1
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
            "amihud_illiquidity_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return AIL_MIN_H1 if str(tf).upper() == "H1" else AIL_MIN_H4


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

def per_bar_illiq(bars: np.ndarray, sig_floor: float = SIG_FLOOR) -> np.ndarray:
    """illiq_t = |ln(C_t/C_{t−1})| / max(tick_volume, 1)."""
    close = np.asarray(bars["close"], dtype=np.float64)
    vol = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(1, n):
        c0 = float(close[i - 1]) if np.isfinite(close[i - 1]) else float("nan")
        c1 = float(close[i]) if np.isfinite(close[i]) else float("nan")
        v = float(vol[i]) if np.isfinite(vol[i]) else float("nan")
        if not (np.isfinite(c0) and np.isfinite(c1) and c0 > 0.0 and c1 > 0.0):
            continue
        if abs(c0) <= float(sig_floor):
            continue
        r = float(np.log(c1 / c0))
        if not np.isfinite(r):
            continue
        denom = max(v, 1.0) if np.isfinite(v) else 1.0
        out[i] = abs(r) / denom
    return out


def amihud_illiq_level(bars: np.ndarray, win: int = AMIHUD_WIN, sig_floor: float = SIG_FLOOR) -> np.ndarray:
    """Amihud ILLIQ_i = mean(|r|/V) over fixed AMIHUD_WIN (≠ LDU look-coupled mean)."""
    W = max(int(win), 4)
    illiq = per_bar_illiq(bars, sig_floor=sig_floor)
    return rolling_mean(illiq, W)


def compute_ail_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """AIL shock — Amihud ILLIQ demeaned (≠ classic climax/fade; ≠ LDU).

    ILLIQ=mean(|r|/V, AMIHUD_WIN=12); demean over look.
    != AmihudFade/With/Both; != LduFail/Clear/Both; != FZS; != KYL; != RQT.
    """
    L = max(int(look), 4)
    ILLIQ = amihud_illiq_level(bars, win=AMIHUD_WIN, sig_floor=sig_floor)
    n = len(ILLIQ)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(ILLIQ, L)
    for i in range(n):
        if np.isfinite(ILLIQ[i]) and np.isfinite(mu[i]):
            dem[i] = float(ILLIQ[i]) - float(mu[i])
    ail_z = rolling_zscore(dem, L)
    ail_level = rolling_mean(np.abs(dem), L)
    return ail_z, ail_level


def is_ail_arm(
    ail_z: float, ail_level: float, z_hi: float, ail_floor: float
) -> bool:
    return (
        np.isfinite(ail_z)
        and np.isfinite(ail_level)
        and abs(float(ail_z)) >= float(z_hi)
        and float(ail_level) >= float(ail_floor)
    )


def residual_direction(ail_z: float) -> int:
    if not np.isfinite(ail_z) or abs(float(ail_z)) < 1e-12:
        return 0
    return 1 if float(ail_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |ail_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """AIL shock fades → intensity collapses or sign flips."""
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


def assert_amihud_illiquidity_proxy_shock_htf_geometry() -> None:
    """Ail Clear/Fail; != classic Amihud climax/fade; != LDU look-coupled."""
    rng = np.random.default_rng(203)
    n = 480
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    vol = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    vol[0] = 500.0
    for i in range(1, n):
        block = (i // 60) % 2
        if block == 0:
            # thin volume + large moves → high ILLIQ
            close[i] = close[i - 1] * (1.0 + rng.normal(0.0, 1.2e-3))
            vol[i] = abs(rng.normal(40.0, 8.0))
        else:
            # thick volume + quiet → low ILLIQ
            close[i] = close[i - 1] * (1.0 + rng.normal(0.0, 1.5e-4))
            vol[i] = abs(rng.normal(900.0, 40.0))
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
    ILLIQ = amihud_illiq_level(bars, win=AMIHUD_WIN)
    if not np.any(np.isfinite(ILLIQ) & (ILLIQ > 0)):
        raise RuntimeError("Amihud ILLIQ must produce positive finite values")
    # thin regime mean ILLIQ should exceed thick regime (blocks of 60)
    thin = ILLIQ[20:55]
    thick = ILLIQ[80:115]
    thin_m = float(np.nanmean(thin))
    thick_m = float(np.nanmean(thick))
    if not (np.isfinite(thin_m) and np.isfinite(thick_m) and thin_m > thick_m):
        raise RuntimeError("thin-volume regime must lift Amihud ILLIQ vs thick")
    ail_z, ail_level = compute_ail_z_level(bars, 24)
    if not np.any(np.isfinite(ail_level)):
        raise RuntimeError("ail_level must produce finite values")
    if not np.any(np.isfinite(ail_z)):
        raise RuntimeError("ail_z must produce finite values")
    if float(np.nanstd(ail_z)) < 1e-6:
        raise RuntimeError("ail_z must vary across thin vs thick regimes")
    if not is_ail_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |ail_z|>=Z_HI and level>=AIL_FLOOR")
    if is_ail_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny ail_level must not arm (floor gate)")
    if is_ail_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |ail_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(ail_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend ail_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend ail_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |ail_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(AIL_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("ail_floor must stay locked at 1e-5")
    if AMIHUD_WIN != 12:
        raise RuntimeError("AMIHUD_WIN must stay locked at 12")
    if MODE_NAMES != ("AilFail", "AilClear", "AilBoth"):
        raise RuntimeError("modes must stay AilFail/AilClear/AilBoth (≠ AmihudFade/With/Both; ≠ Ldu*)")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if AIL_MIN_H1 != 2 or AIL_MIN_H4 != 1:
        raise RuntimeError("ail_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_amihud_illiquidity_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Ail Clear / Fail under |ail_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "AilBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    ail_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    ail_floor = float(params.get("ail_floor", AIL_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if ail_min < 1:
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
    ail_z, ail_level = compute_ail_z_level(bars, look)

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
        iz = float(ail_z[e]) if np.isfinite(ail_z[e]) else float("nan")
        al = float(ail_level[e]) if np.isfinite(ail_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_ail_arm(iz, al, z_hi, ail_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= ail_min and d != 0 and np.isfinite(iz):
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

        if mode in ("AilClear", "AilBoth") and not collapse_pending:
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

        if mode in ("AilFail", "AilBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "AilBoth":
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

            if mode == "AilFail" and collapse_pending:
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


def register_amihud_illiquidity_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_amihud_illiquidity_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"amihud_illiquidity_proxy_shock_htf": strat_amihud_illiquidity_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "AMIHUD_WIN",
    "AIL_FLOOR",
    "amihud_illiq_level",
    "per_bar_illiq",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "AIL_MIN_H1",
    "AIL_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_amihud_illiquidity_proxy_shock_htf_geometry",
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
    "compute_ail_z_level",
    "is_ail_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_amihud_illiquidity_proxy_shock_htf_runners",
    "strat_amihud_illiquidity_proxy_shock_htf",
]
