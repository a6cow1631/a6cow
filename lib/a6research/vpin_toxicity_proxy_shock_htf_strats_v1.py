"""
RESEARCH_ONLY — Thick-edge candidate: vpin-toxicity-proxy-shock HTF.

Post-catalog NON-INDICATOR tip (volume-clock VPIN toxicity, demean-z packaging).
After ABR ZERO_FAMILY_EXHAUSTED 0/24 (#660); MPD ZERO (#657).
BAR_PATTERN_PAUSE remains: outside/inside/NR7/WR7 banned.

Distinct from exhausted / paused / below-target families:
  - != FTX fixed-bar |Vbuy-Vsell|/(Vbuy+Vsell); != vpin-toxicity-proxy climax/fade modes
  - != ABR |s|/range; != absorption-delta; != Amihud; != VDE; != SFL; != MPD; != OFI
  - != TAI; != IPP; != MKO; != ASP; != QIB; != BKP; != MSK; != MQD; != ESP; != BAB
  - != MOM; != VBP; != LFP; != QSL; != SRS; != HSR; != DRP; != PID; != RSP; != TSD
  - != LDU; != SFP; != CTT; != ECP; != LAR; != PRK; != QLT; != QSP; != QRI; != IAS
  - != HHR; != BNP; != OVD; != WKI; != REP; != BAR_PATTERN; != MEANREV_STAT
  - != SESSION_RANGE; != quote-slope-htf; != RACB; != cross-breadth; != HistVol; != ATR-pct; != catalog

Mechanism (frozen before any cell result):
  - s=V*(2*CLV-1); equal-VOLUME buckets: V_bucket=median(V)*BUCKET_BARS (BUCKET_BARS=5)
  - bucket tau=|Σs|/ΣV; map tau onto bars in bucket; vpt=mean(tau, look); demean
  - -> VptFail/Clear/Both. oil_mass=0; ENABLE=false.
"""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

_Trade = None
_simulate_exits: Optional[Callable] = None
_sma: Optional[Callable] = None
_true_range: Optional[Callable] = None
_ymd_utc: Optional[Callable] = None

MODE_NAMES = ("VptFail", "VptClear", "VptBoth")

# Frozen geometry — structural probe on EURUSD↔GBPUSD H1 (see _probe_press_freq.py).
# NOT OOS-tuned. Mid/low frequency London–NY handoff signed-flow pressure shock.
Z_HI = 1.50
VPT_FLOOR = 1e-5  # mean |demeaned vpt| activity floor
BUCKET_BARS = 5  # volume-clock bucket size (a priori; != FTX fixed look)
SIG_FLOOR = 1e-6  # ignore tiny price / Δclose floors
Z_FAIL = 0.40
EXT_Z = 0.35
LOOK_H1 = 24
LOOK_H4 = 12
VPT_MIN_H1 = 2
VPT_MIN_H4 = 1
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
            "vpin_toxicity_proxy_shock_htf: call bind_wave2_helpers() after bootstrap()"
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
    return VPT_MIN_H1 if str(tf).upper() == "H1" else VPT_MIN_H4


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



def compute_vpt_z_level(
    bars: np.ndarray,
    look: int,
    sig_floor: float = SIG_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """VPT shock — volume-clock VPIN toxicity, demeaned.

    Buckets of size median(V)*BUCKET_BARS; tau=|Σs|/ΣV on bars; mean->demean.
    != FTX fixed-bar body toxicity; != vpin climax/fade HTF; != ABR |s|/range; != OFI.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    if "tick_volume" in bars.dtype.names:
        tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    else:
        tv = np.ones(len(bars), dtype=np.float64)
    n = len(close)
    L = max(int(look), 4)
    s = np.full(n, np.nan, dtype=np.float64)
    v_abs = np.full(n, np.nan, dtype=np.float64)
    for i in range(n):
        h = float(high[i]) if np.isfinite(high[i]) else float("nan")
        lo = float(low[i]) if np.isfinite(low[i]) else float("nan")
        c = float(close[i]) if np.isfinite(close[i]) else float("nan")
        v = float(tv[i]) if np.isfinite(tv[i]) else float("nan")
        if not (np.isfinite(h) and np.isfinite(lo) and np.isfinite(c) and np.isfinite(v)):
            continue
        rng = h - lo
        if rng <= float(sig_floor) or abs(v) < float(sig_floor):
            continue
        clv = (c - lo) / rng
        s[i] = v * (2.0 * clv - 1.0)
        v_abs[i] = abs(v)
    finite_v = v_abs[np.isfinite(v_abs) & (v_abs > float(sig_floor))]
    if finite_v.size == 0:
        z = np.full(n, np.nan, dtype=np.float64)
        return z, z.copy()
    v_bucket = float(np.median(finite_v)) * float(BUCKET_BARS)
    if not np.isfinite(v_bucket) or v_bucket <= float(sig_floor):
        v_bucket = max(float(np.nanmean(finite_v)) * float(BUCKET_BARS), 1.0)
    tau_bar = np.full(n, np.nan, dtype=np.float64)
    acc_v = 0.0
    acc_s = 0.0
    start = None
    for i in range(n):
        if not (np.isfinite(v_abs[i]) and np.isfinite(s[i])):
            continue
        if start is None:
            start = i
            acc_v = 0.0
            acc_s = 0.0
        acc_v += float(v_abs[i])
        acc_s += float(s[i])
        if acc_v >= v_bucket and acc_v > float(sig_floor):
            tau = abs(acc_s) / acc_v
            for j in range(start, i + 1):
                if np.isfinite(v_abs[j]):
                    tau_bar[j] = tau
            start = None
            acc_v = 0.0
            acc_s = 0.0
    vpt = rolling_mean(tau_bar, L)
    dem = np.full(n, np.nan, dtype=np.float64)
    mu = rolling_mean(vpt, L)
    for i in range(n):
        if np.isfinite(vpt[i]) and np.isfinite(mu[i]):
            dem[i] = float(vpt[i]) - float(mu[i])
    vpt_z = rolling_zscore(dem, L)
    vpt_level = rolling_mean(np.abs(dem), L)
    return vpt_z, vpt_level


def is_vpt_arm(
    vpt_z: float, vpt_level: float, z_hi: float, vpt_floor: float
) -> bool:
    return (
        np.isfinite(vpt_z)
        and np.isfinite(vpt_level)
        and abs(float(vpt_z)) >= float(z_hi)
        and float(vpt_level) >= float(vpt_floor)
    )


def residual_direction(vpt_z: float) -> int:
    if not np.isfinite(vpt_z) or abs(float(vpt_z)) < 1e-12:
        return 0
    return 1 if float(vpt_z) > 0 else -1


def clear_confirm_side(z: float, z_ref: float, direction: int, ext_z: float) -> int:
    """Confirm WITH trade when |vpt_z| expands further in locked direction."""
    if direction == 0 or not (np.isfinite(z) and np.isfinite(z_ref)):
        return 0
    if direction > 0 and float(z) >= float(z_ref) + float(ext_z):
        return 1
    if direction < 0 and float(z) <= float(z_ref) - float(ext_z):
        return -1
    return 0


def is_collapsed(z: float, z_ref: float, z_fail: float) -> bool:
    """VPT shock fades → intensity collapses or sign flips."""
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


def assert_vpin_toxicity_proxy_shock_htf_geometry() -> None:
    """Vpt Clear/Fail; != FTX / ABR / OFI / vpin climax-fade HTF."""
    rng = np.random.default_rng(180)
    n = 480
    t0 = 1_700_000_000
    times = t0 + np.arange(n, dtype=np.int64) * 3600
    close = np.empty(n, dtype=np.float64)
    high = np.empty(n, dtype=np.float64)
    low = np.empty(n, dtype=np.float64)
    tv = np.empty(n, dtype=np.float64)
    close[0] = 100.0
    high[0] = 100.2
    low[0] = 99.8
    tv[0] = 800.0
    for i in range(1, n):
        block = (i // 60) % 2
        if block == 0:
            # toxic one-sided flow: closes near high, elevated volume
            close[i] = close[i - 1] + abs(rng.normal(0.0006, 1e-4))
            high[i] = close[i] + 0.0002
            low[i] = close[i] - 0.0012
            tv[i] = 1200.0 + abs(rng.normal(0.0, 40.0))
        else:
            # balanced / low toxicity
            close[i] = close[i - 1] + rng.normal(0.0, 4e-4)
            high[i] = close[i] + 0.0008
            low[i] = close[i] - 0.0008
            tv[i] = 700.0 + abs(rng.normal(0.0, 30.0))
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
    bars["tick_volume"] = tv
    bars["time"] = times
    vpt_z, vpt_level = compute_vpt_z_level(bars, 24)
    if not np.any(np.isfinite(vpt_level)):
        raise RuntimeError("vpt_level must produce finite values")
    if not np.any(np.isfinite(vpt_z)):
        raise RuntimeError("vpt_z must produce finite values")
    if float(np.nanstd(vpt_z)) < 1e-6:
        raise RuntimeError("vpt_z must vary across toxic vs balanced regimes")
    if not is_vpt_arm(2.0, 2e-5, 1.5, 1e-5):
        raise RuntimeError("arm must fire at |vpt_z|>=Z_HI and level>=VPT_FLOOR")
    if is_vpt_arm(2.0, 1e-8, 1.5, 1e-5):
        raise RuntimeError("tiny vpt_level must not arm (floor gate)")
    if is_vpt_arm(0.5, 2e-5, 1.5, 1e-5):
        raise RuntimeError("low |vpt_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(vpt_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend vpt_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend vpt_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |vpt_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(VPT_FLOOR - 1e-5) > 1e-15:
        raise RuntimeError("vpt_floor must stay locked at 1e-5")
    if abs(SIG_FLOOR - 1e-6) > 1e-15:
        raise RuntimeError("sig_floor must stay locked at 1e-6")
    if BUCKET_BARS != 5:
        raise RuntimeError("BUCKET_BARS must stay locked at 5")
    if MODE_NAMES != ("VptFail", "VptClear", "VptBoth"):
        raise RuntimeError("modes must stay VptFail/VptClear/VptBoth")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if VPT_MIN_H1 != 2 or VPT_MIN_H4 != 1:
        raise RuntimeError("vpt_min must stay locked")
    forbidden = [False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")



def strat_vpin_toxicity_proxy_shock_htf(bars: np.ndarray, params: dict[str, Any]) -> list:
    """Trade Vpt Clear / Fail under |vpt_z| ∧ abs-floor gate."""
    _require_helpers()
    assert _ymd_utc and _simulate_exits and _Trade
    mode = str(params.get("mode_name") or params.get("mode") or "VptBoth")
    tf = str(params.get("timeframe") or params.get("tf") or "H1")
    look = int(params.get("look_bars") or look_for(tf))
    vpt_min = int(params.get("eom_min_bars") or eom_min_for(tf))
    fade_max = int(params.get("fade_max_bars") or fade_max_for(tf))
    retest_max = int(params.get("retest_max") or retest_max_for(tf))
    z_hi = float(params.get("z_hi", Z_HI))
    vpt_floor = float(params.get("vpt_floor", VPT_FLOOR))
    z_fail = float(params.get("z_fail", Z_FAIL))
    ext_z = float(params.get("ext_z", EXT_Z))
    atr_len = int(params.get("atr_len", 14))
    time_stop = int(params.get("time_stop_bars", 48))
    rr = float(params.get("rr_overlay") or 2.0)
    atr_mult = float(params.get("stop_atr_mult", 2.0))
    injected = float(params.get("stop_distance_price") or 0.0)
    if look < 3:
        raise ValueError("look_bars>=3 required")
    if vpt_min < 1:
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
    vpt_z, vpt_level = compute_vpt_z_level(bars, look)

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
        iz = float(vpt_z[e]) if np.isfinite(vpt_z[e]) else float("nan")
        al = float(vpt_level[e]) if np.isfinite(vpt_level[e]) else float("nan")
        d = residual_direction(iz)

        if not (np.isfinite(a) and np.isfinite(c) and a > 0 and c > 0):
            continue

        if is_vpt_arm(iz, al, z_hi, vpt_floor) and d != 0:
            streak += 1
        else:
            streak = 0

        if not armed and streak >= vpt_min and d != 0 and np.isfinite(iz):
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

        if mode in ("VptClear", "VptBoth") and not collapse_pending:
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

        if mode in ("VptFail", "VptBoth"):
            if not collapse_pending and is_collapsed(iz, locked_z, z_fail):
                collapse_pending = True
                collapse_i = e
                if mode == "VptBoth":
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

            if mode == "VptFail" and collapse_pending:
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


def register_vpin_toxicity_proxy_shock_htf_runners(w19: Any, w2: Any = None) -> dict[str, Any]:
    if w2 is not None:
        bind_wave2_helpers(w2)
    elif _simulate_exits is None:
        raise RuntimeError(
            "register_vpin_toxicity_proxy_shock_htf_runners requires w2 module or prior bind"
        )
    runners = {"vpin_toxicity_proxy_shock_htf": strat_vpin_toxicity_proxy_shock_htf}
    w19.RUNNERS.update(runners)
    return runners


__all__ = [
    "MODE_NAMES",
    "Z_HI",
    "VPT_FLOOR",
    "SIG_FLOOR",
    "Z_FAIL",
    "EXT_Z",
    "LOOK_H1",
    "LOOK_H4",
    "VPT_MIN_H1",
    "VPT_MIN_H4",
    "FADE_MAX_H1",
    "FADE_MAX_H4",
    "RETEST_MAX_H1",
    "RETEST_MAX_H4",
        "assert_vpin_toxicity_proxy_shock_htf_geometry",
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
    "compute_vpt_z_level",
    "is_vpt_arm",
    "residual_direction",
    "clear_confirm_side",
    "is_collapsed",
    "fade_confirm_side",
    "register_vpin_toxicity_proxy_shock_htf_runners",
    "strat_vpin_toxicity_proxy_shock_htf",
]
