"""One-shot: signed_volume_arrival_intensity_htf_* -> signed_trade_arrival_intensity_htf_*
(sum(sign(s))/W signed count rate; ≠ SVAI sum(s)/W).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "signed_volume_arrival_intensity_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "signed_volume_arrival_intensity_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_trade_arrival_intensity_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_trade_arrival_intensity_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_signed_trade_arrival_intensity_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-trade-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ signed-volume-arrival-intensity-htf — *signed volume* throughput
    sum(s)/W (here = *signed count* rate sum(sign(s))/W; climax on |STAI|).
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W.
  - ≠ trade-arrival-intensity-htf — pure *unsigned count* arrival rate
    sum(trade_flag)/W.
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI — signed imbalance *ratio* sum(s)/sum(V) (bounded [-1,1]);
    here = signed *count* rate sum(sign(s))/W (also bounded ≈[-1,1]
    but denominator is W clocks, not sum(V); ignores size).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY / VOLUME_ARRIVAL_INTENSITY /
    SIGNED_VOLUME_ARRIVAL_INTENSITY — exhausted;
    this is *signed count* arrival intensity layer.

Mechanism (frozen before any cell result) — signed *count* arrival rate
(≠ SVAI signed volume; ≠ VAI unsigned; ≠ TAI unsigned count; ≠ OFI ratio):
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Per-bar trade sign σ = sign(s) ∈ {−1, 0, +1} (0 if |s|≈0 / no event).
  - Rolling signed count over STAI_WIN (a priori = 24):
      STAI_i = sum(σ[i−W+1 … i]) / W
    = signed trade-count per bar (clock-normalized). Warm → NaN.
    Includes all bars in denominator (zeros contribute 0 to sum);
    *ignores size* (≠ SVAI sum(s)/W); ≠ TAI unsigned count;
    ≠ OFI ratio sum(s)/sum(V); no size moments; no large-share filter.
  - Direction d = sign(STAI) at climax (0 if |STAI|≈0).
  - Climax when |STAI|[j] ≥ CLIMAX_MULT · mean(|STAI|[j−LOOK+1 … j])
    and |STAI|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |STAI|[i] ≤ FADE_FRAC · |climax_STAI|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - StaiFade → −d; StaiWith → +d; StaiBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-trade-arrival-intensity-htf

Upstream: signed-volume-arrival-intensity (SVAI sum(s)/W) 0/24
FAMILY_EXHAUSTED; trade-arrival-intensity + quote-timing + trade-wait +
size-mean + large-trade-share family + size-moments + volume-throughput +
signed-volume-throughput exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure. ENABLE=false; no gate relax.

Mechanism: signed *count* arrival rate STAI=sum(sign(s))/W
on CLV-signed tick_volume bars; climax on |STAI| then fade ->
StaiFade/With/Both.
Not SVAI sum(s)/W; not VAI unsigned sum(V)/W; not TAI sum(trade_flag)/W;
not TSK/TSS/TSD/TS; not LTS/SLTS/LTCS/SLTCS; not TD wait; not QD/QAR/TQR/QRI;
not RVOL; not OFI ratio sum(s)/sum(V); not ITS/ICX/IAS/PTIS/TID; not Kyle;
not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-trade-"
    "arrival-intensity (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate + volume-throughput + signed-volume-"
    "throughput + signed-count-rate done): "
    "trade-sign-autocorr-htf — "
    "lag-1 autocorr of sign(s) "
    "(!= STAI signed count sum(sign(s))/W; != SVAI signed volume sum(s)/W; "
    "!= VAI unsigned sum(V)/W; != TAI unsigned count; "
    "!= TSK/TSS/TSD/TS; != LTS/SLTS/LTCS/SLTCS; "
    "!= TD; != QD/QAR/TQR/QRI; != RVOL; != OFI ratio; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN)"
)'''

MECH = '''"mechanism": (
            "signed-trade-arrival-intensity "
            "(STAI=sum(sign(s))/W signed count rate on CLV-signed tick_volume; "
            "|STAI|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> StaiFade/With/Both); "
            "!= SVAI signed volume sum(s)/W; "
            "!= VAI unsigned sum(V)/W; "
            "!= TAI sum(trade_flag)/W count rate; "
            "!= TSK excess kurtosis(V|event); "
            "!= TSS |skew|=|m3/s^3|; "
            "!= TSD CV=std/mean; "
            "!= TS conditional mean V|event; "
            "!= LTS unsigned volume share; != SLTS signed volume net; "
            "!= LTCS unsigned count share; != SLTCS signed count net; "
            "!= TD mean inter-trade wait; "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W quote count; "
            "!= TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; "
            "!= RVOL V/prior-mean thrust; "
            "!= OFI sum(s)/sum(V) bounded ratio; "
            "!= ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; "
            "!= depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OU half-life-zscore; "
            "!= HIGHER_MOMENT_JUMP return skew/kurt; "
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_trade_arrival_intensity_series(
    bars: np.ndarray,
    win: int = STAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal *signed* trade *count* arrival rate.

    Returns
    -------
    rate : sum(sign(s)) / W rolling; warm → NaN
    shock_signs : sign(rate) at i (0 if |rate|≈0)
    """
    if win < 4:
        raise ValueError("stai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; STAI sums sign(s) over all bars
    # (zeros / |s|≈0 contribute 0). Ignores size (≠ SVAI).
    _ = float(vol_floor)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        window = signed[start : i + 1]
        # sign(s) ∈ {-1, 0, +1}; |s|≈0 → 0
        sig = np.zeros(len(window), dtype=np.float64)
        for k, sv in enumerate(window):
            if not np.isfinite(sv) or abs(float(sv)) <= EPS:
                sig[k] = 0.0
            elif float(sv) > 0:
                sig[k] = 1.0
            else:
                sig[k] = -1.0
        mu = float(np.nansum(sig)) / float(win)
        if not np.isfinite(mu):
            rate[i] = 0.0
            shock_signs[i] = 0
            continue
        rate[i] = mu
        if abs(mu) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if mu > 0 else -1
    return rate, shock_signs
'''

CLIMAX_FADE_BLOCK = '''
def is_stai_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |STAI| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_stai_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_stai_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_stai_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def stai_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "StaiWith":
        return d
    if mode == "StaiFade":
        return -d
    return -d
'''


def _replace_pairs(text: str, pairs: list[tuple[str, str]]) -> str:
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def gen_strats() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("strats: no future import")
    text = STRATS_HEADER + raw[idx:]

    pairs = [
        ('MODE_NAMES = ("SvaiFade", "SvaiWith", "SvaiBoth")',
         'MODE_NAMES = ("StaiFade", "StaiWith", "StaiBoth")'),
        ("# Signed volume throughput arrival-rate window / volume event floor.",
         "# Signed trade-count arrival-rate window / volume event floor."),
        ("signed_volume_arrival_intensity_htf", "signed_trade_arrival_intensity_htf"),
        ("signed_volume_arrival_intensity_series", "signed_trade_arrival_intensity_series"),
        ("assert_signed_volume_arrival_intensity_htf_geometry",
         "assert_signed_trade_arrival_intensity_htf_geometry"),
        ("register_signed_volume_arrival_intensity_htf_runners",
         "register_signed_trade_arrival_intensity_htf_runners"),
        ("strat_signed_volume_arrival_intensity_htf",
         "strat_signed_trade_arrival_intensity_htf"),
        ("is_svai_climax", "is_stai_climax"),
        ("find_svai_fade", "find_stai_fade"),
        ("svai_side", "stai_side"),
        ('"SvaiWith"', '"StaiWith"'),
        ('"SvaiFade"', '"StaiFade"'),
        ('"SvaiBoth"', '"StaiBoth"'),
        ("SvaiFade", "StaiFade"),
        ("SvaiWith", "StaiWith"),
        ("SvaiBoth", "StaiBoth"),
        ("svai win", "stai win"),
        ("svai_win", "stai_win"),
        ('"SIGNED_VOLUME_ARRIVAL_INTENSITY_HTF"',
         '"SIGNED_TRADE_ARRIVAL_INTENSITY_HTF"'),
        ('"signed_volume_arrival_intensity_htf"',
         '"signed_trade_arrival_intensity_htf"'),
        ("expected svai fade", "expected stai fade"),
        ("svai climax", "stai climax"),
        ("svai fade", "stai fade"),
        ("high signed-volume-throughput regime",
         "high signed-count-rate regime"),
        ('reason="SIGNED_VOLUME_ARRIVAL_INTENSITY_HTF"',
         'reason="SIGNED_TRADE_ARRIVAL_INTENSITY_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    # Lookbehind-safe: do not turn header STAI_WIN into SSTAI_WIN.
    text = re.sub(r"(?<!S)SVAI_WIN", "STAI_WIN", text)
    text = re.sub(r"(?<![A-Za-z])SVAI(?![A-Za-z_])", "STAI", text)

    # Replace series body.
    start = text.find("def signed_trade_arrival_intensity_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Replace climax/fade/side with abs-magnitude versions.
    c0 = text.find("def is_stai_climax(")
    if c0 < 0:
        raise SystemExit("is_stai_climax missing")
    c1 = text.find("\ndef assert_signed_trade_arrival_intensity_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Signed count intensity toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_stai_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected stai fade at j=4 sign=+1 got side={side} j={j}")
    if stai_side(1, "StaiFade") != -1:
        raise RuntimeError("StaiFade must fade high signed-count-rate regime")
    if stai_side(1, "StaiWith") != 1:
        raise RuntimeError("StaiWith must follow high signed-count-rate regime")
    if stai_side(1, "StaiBoth") != -1:
        raise RuntimeError("StaiBoth prefers fade")
    # Negative climax also fires.
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_stai_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg stai fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_stai_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+stai climax must fire")
    if not is_stai_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-stai climax must fire on |rate|")

    n = 200
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    # Persistent buy pressure: close near high → σ≈+1; STAI≈+1.
    bars_hi = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + half * 0.9  # near high → +signed
        # Vary size: STAI ignores size so rate stays ~+1; SVAI would scale.
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0

    rate_hi, signs_hi = signed_trade_arrival_intensity_series(
        bars_hi, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = STAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("STAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.7):
        raise RuntimeError(f"buy-pressure STAI must be near +1 got {hi_m}")
    if float(np.nanmean(signs_hi[warm:].astype(np.float64))) < 0.5:
        raise RuntimeError("buy-pressure shock_signs must be mostly +1")

    # Persistent sell pressure: close near low → σ≈−1; STAI≈−1.
    bars_sell = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_sell["time"][i] = i
        bars_sell["open"][i] = m + 0.01
        bars_sell["high"][i] = m + half
        bars_sell["low"][i] = m - half
        bars_sell["close"][i] = m - half * 0.9
        bars_sell["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 200.0
    rate_sell, signs_sell = signed_trade_arrival_intensity_series(
        bars_sell, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    sell_m = float(np.nanmean(rate_sell[warm:]))
    if not (np.isfinite(sell_m) and sell_m < -0.7):
        raise RuntimeError(f"sell-pressure STAI must be near -1 got {sell_m}")

    # Sparse / alternating signed → low |STAI|.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # alternate close so signs cancel
        bars_lo["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_lo["tick_volume"][i] = 800.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = signed_trade_arrival_intensity_series(
        bars_lo, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rate_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.5:
        raise RuntimeError(
            f"sparse/cancel STAI |rate| must be << buy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    stai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    stai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ SVAI signed volume: size variation → SVAI varies; STAI stays ~±1.
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )

    svai_hi, _ = signed_volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    svai_lo, _ = signed_volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    svai_hi_v = np.nan_to_num(svai_hi[lo:], nan=0.0)
    svai_lo_v = np.nan_to_num(svai_lo[lo:], nan=0.0)
    if np.allclose(stai_v, svai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SVAI path")
    # Size-robustness: STAI near ±1 while |SVAI| is large volume-scale
    if float(np.max(np.abs(svai_hi_v))) < 50.0:
        raise RuntimeError("SVAI on size-varying buy must be large volume-scale")
    if float(np.max(np.abs(stai_v))) > 1.0 + 1e-6:
        raise RuntimeError("STAI must stay in [-1,1]")
    if float(np.max(np.abs(stai_v - svai_hi_v))) < 50.0:
        raise RuntimeError("STAI must diverge from SVAI by volume scale")

    # ≠ VAI unsigned throughput
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_hi, _ = volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo_v = np.nan_to_num(vai_lo[lo:], nan=0.0)
    if float(np.nanmean(vai_lo[lo:])) <= 0.01:
        raise RuntimeError("VAI on cancel path must stay positive throughput")
    if np.allclose(stai_lo_v, vai_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI cancel path must not equal VAI unsigned path")

    # ≠ TAI count rate (unsigned ≈1 on busy bars)
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_hi, _ = trade_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    tai_hi_v = np.nan_to_num(tai_hi[lo:], nan=0.0)
    if np.allclose(stai_v, tai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to TAI count path")
    # TAI ≈ +1 unsigned; STAI ≈ +1 signed — same magnitude on one-sided buy,
    # but sell path STAI≈-1 while TAI stays +1.
    tai_sell, _ = trade_arrival_intensity_series(
        bars_sell, win=24, vol_floor=VOL_FLOOR
    )
    stai_sell_v = np.nan_to_num(rate_sell[lo:], nan=0.0)
    tai_sell_v = np.nan_to_num(tai_sell[lo:], nan=0.0)
    if float(np.nanmean(tai_sell[lo:])) <= 0.5:
        raise RuntimeError("TAI on sell path must stay positive count rate")
    if np.allclose(stai_sell_v, tai_sell_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI sell path must not equal TAI (sign differs)")

    # ≠ OFI ratio (volume-weighted); STAI is unweighted sign count / W
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    ofi_v = np.nan_to_num(ofi[lo:], nan=0.0)
    # On size-varying buy, OFI≈+1 and STAI≈+1 may be close; force diverge via
    # alternating-size-sign cancel path where OFI volume-weights differ.
    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        # +sign on tiny V, -sign on huge V → OFI strongly negative; STAI near 0
        if (i % 2) == 0:
            bars_mix["close"][i] = m + half * 0.9
            bars_mix["tick_volume"][i] = 10.0
        else:
            bars_mix["close"][i] = m - half * 0.9
            bars_mix["tick_volume"][i] = 5000.0
    stai_mix, _ = signed_trade_arrival_intensity_series(
        bars_mix, win=STAI_WIN, vol_floor=VOL_FLOOR
    )
    s_m, v_m = _sv(bars_mix)
    ofi_mix = rolling_ofi_ratio(s_m, v_m, win=24)
    stai_mix_v = np.nan_to_num(stai_mix[lo:], nan=0.0)
    ofi_mix_v = np.nan_to_num(ofi_mix[lo:], nan=0.0)
    if np.allclose(stai_mix_v, ofi_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to OFI ratio path")
    if float(np.max(np.abs(stai_mix_v - ofi_mix_v))) < 0.2:
        raise RuntimeError("STAI must diverge from OFI on size-asymmetric signs")
    if float(np.nanmax(np.abs(ofi[lo:]))) > 1.0 + 1e-6:
        raise RuntimeError("OFI must stay in [-1,1]")

    # ≠ TS conditional mean
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_lo, _ = trade_size_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(stai_lo_v, np.nan_to_num(ts_lo[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to TS mean path")

    # ≠ TSK / TSS / TSD
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    for name, fn in (
        ("TSK", trade_size_kurtosis_series),
        ("TSS", trade_size_skew_series),
        ("TSD", trade_size_dispersion_series),
    ):
        other, _ = fn(bars_hi, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(stai_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"STAI path must not be identical to {name} path")

    # ≠ SLTCS signed large count share (thresholded)
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs, _ = signed_large_trade_count_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(stai_v, np.nan_to_num(sltcs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SLTCS share path")

    # ≠ SLTS signed large share
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    slts, _ = signed_large_trade_share_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(stai_v, np.nan_to_num(slts[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI path must not be identical to SLTS share path")

    # ≠ QAR / TD / TQR / QRI / RVOL-proxy / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL / Kyle / Amihud
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    checks = [
        ("QAR", quote_arrival_rate_series(bars_lo, win=24, rev_floor=1e-5)[0]),
        ("TD", trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)[0]),
        ("TQR", trade_quote_ratio_series(bars_hi, win=24, rev_floor=1e-5)[0]),
        ("QRI", quote_revision_intensity_series(bars_hi, win=24, flow_mult=1.5)[0]),
        ("QS", quote_slope_intensity(bars_hi, win=24, lag=0)),
        ("ITS", impact_term_structure_series(
            bars_hi, win=24, h_short=4, h_long=12, shock_mult=2.0
        )[0]),
        ("ICX", impact_convexity_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("PTIS", perm_temp_impact_share_series(
            bars_hi, win=24, perm_h=12, shock_mult=2.0
        )[0]),
        ("TID", temp_impact_decay_series(
            bars_hi, win=24, tid_max=12, shock_mult=2.0
        )[0]),
        ("DR", depth_replenishment_series(bars_hi, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_hi, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_hi, win=12)),
    ]
    s, _v = _sv(bars_hi)
    dp_w = window_price_delta(bars_hi, win=12)
    sum_s = window_sum_signed(s, win=12)
    checks.append(("Kyle", kyle_lambda_series(dp_w, sum_s)))
    for name, series in checks:
        other = np.nan_to_num(series[lo:] if len(series) == n else series, nan=0.0)
        if len(other) != len(stai_v):
            other = np.nan_to_num(series[lo:lo + len(stai_v)], nan=0.0)
        if np.allclose(stai_v, other[: len(stai_v)], rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"STAI path must not be identical to {name} path")

    # RVOL≈1 proxy must not equal STAI
    rvol_proxy = np.ones(len(stai_v), dtype=np.float64)
    if np.allclose(stai_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("STAI signed count rate must not equal RVOL≈1 proxy")
'''

    # Replace geometry body between assert def and strat def
    g0 = text.find("def assert_signed_trade_arrival_intensity_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_trade_arrival_intensity_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    # Fix __all__ leftovers
    text = text.replace('"SVAI_WIN"', '"STAI_WIN"')
    text = text.replace(
        '"signed_volume_arrival_intensity_series"',
        '"signed_trade_arrival_intensity_series"',
    )

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    pairs = [
        ("signed_volume_arrival_intensity_htf", "signed_trade_arrival_intensity_htf"),
        ("signed-volume-arrival-intensity-htf", "signed-trade-arrival-intensity-htf"),
        ("signed-volume-arrival-intensity", "signed-trade-arrival-intensity"),
        ("SIGNED_VOLUME_ARRIVAL_INTENSITY", "SIGNED_TRADE_ARRIVAL_INTENSITY"),
        ("thick_edge_signed_volume_arrival_intensity",
         "thick_edge_signed_trade_arrival_intensity"),
        ("THICK_EDGE_SVAIHTF", "THICK_EDGE_STAIHTF"),
        ("THICK_EDGE_SVAI", "THICK_EDGE_STAI"),
        ("H-SVAI-", "H-STAI-"),
        ("SVAIHTF", "STAIHTF"),
        ("svai-", "stai-"),
        ("is_svai_passer", "is_stai_passer"),
        ("SvaiFade", "StaiFade"),
        ("SvaiWith", "StaiWith"),
        ("SvaiBoth", "StaiBoth"),
        ("svai_win", "stai_win"),
        ("SVAI_WIN", "STAI_WIN"),
        ("NEXT_FAMILY = \"signed-trade-arrival-intensity-htf\"",
         "NEXT_FAMILY = \"trade-sign-autocorr-htf\""),
        ("register_signed_volume_arrival_intensity_htf_runners",
         "register_signed_trade_arrival_intensity_htf_runners"),
        ("assert_signed_volume_arrival_intensity_htf_geometry",
         "assert_signed_trade_arrival_intensity_htf_geometry"),
        ("from a6research.signed_volume_arrival_intensity_htf_strats_v1",
         "from a6research.signed_trade_arrival_intensity_htf_strats_v1"),
        ("UPSTREAM_VAI", "UPSTREAM_SVAI"),
        ("thick_edge_volume_arrival_intensity_htf_2026_12_10",
         "thick_edge_signed_volume_arrival_intensity_htf_2026_12_10"),
        ("ortho_base_plus_svai_admitted", "ortho_base_plus_stai_admitted"),
        ("admitted signed-volume-arrival-intensity",
         "admitted signed-trade-arrival-intensity"),
        ("signed volume throughput arrival rate",
         "signed count arrival rate"),
        ("≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio",
         "≠ SVAI signed vol; ≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio"),
        ('"not_volume_arrival_intensity": True,',
         '"not_volume_arrival_intensity": True,\n'
         '            "not_signed_volume_arrival_intensity": True,\n'
         '            "signed_volume_arrival_intensity_exhausted_honored": True,'),
        ('"volume_arrival_intensity_exhausted_honored": True,',
         '"volume_arrival_intensity_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)

    # Replace NEXT_FAMILY_NOTE block
    n0 = text.find("NEXT_FAMILY_NOTE = (")
    if n0 < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    n1 = text.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = text.find("\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        raise SystemExit("SYMBOLS after NEXT missing")
    text = text[:n0] + NEXT_NOTE + "\n" + text[n1:]

    # Replace mechanism string in scope
    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("after mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    # Fix leftover SVAI references that should be STAI in comments/status strings
    text = text.replace("族 signed-volume-arrival-intensity-htf",
                        "族 signed-trade-arrival-intensity-htf")
    text = text.replace(
        "signed volume throughput arrival rate climax→fade",
        "signed count arrival rate climax→fade",
    )
    # Ensure not_signed_volume flag exists once
    if text.count("not_signed_volume_arrival_intensity") == 0:
        text = text.replace(
            '"not_trade_arrival_intensity": True,',
            '"not_signed_volume_arrival_intensity": True,\n'
            '            "signed_volume_arrival_intensity_exhausted_honored": True,\n'
            '            "not_trade_arrival_intensity": True,',
        )

    # Comment at top of DEFAULT_SESSION
    text = text.replace(
        "# A priori session for stacking (signed-volume-arrival-intensity fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-trade-arrival-intensity fade often clusters in London liquidity).",
    )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-trade-arrival-intensity HTF (signed count rate + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_trade_arrival_intensity_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


if __name__ == "__main__":
    gen_strats()
    gen_v1()
    gen_runner()
    print("OK")
