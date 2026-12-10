"""One-shot: volume_arrival_intensity_htf_* -> signed_volume_arrival_intensity_htf_* (sum(s)/W)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "volume_arrival_intensity_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "volume_arrival_intensity_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_volume_arrival_intensity_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_volume_arrival_intensity_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_signed_volume_arrival_intensity_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W
    (here = *signed* throughput sum(s)/W; climax on |SVAI|).
  - ≠ trade-arrival-intensity-htf — pure *count* arrival rate
    sum(trade_flag)/W.
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI — signed imbalance *ratio* sum(s)/sum(V) (bounded [-1,1]);
    here = absolute signed *rate* sum(s)/W (unbounded magnitude).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY / VOLUME_ARRIVAL_INTENSITY — exhausted;
    this is *signed* volume throughput arrival intensity layer.

Mechanism (frozen before any cell result) — signed volume *throughput*
arrival rate (≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio):
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Rolling signed throughput over SVAI_WIN (a priori = 24):
      SVAI_i = sum(s[i−W+1 … i]) / W
    = signed volume per bar (absolute signed rate). Warm → NaN.
    Includes all bars in denominator (zeros contribute 0 to sum);
    uses signed magnitude (≠ VAI unsigned sum(V)/W; ≠ TAI count;
    ≠ OFI ratio); no size moments; no large-share filter; no RVOL.
  - Direction d = sign(SVAI) at climax (0 if |SVAI|≈0).
  - Climax when |SVAI|[j] ≥ CLIMAX_MULT · mean(|SVAI|[j−LOOK+1 … j])
    and |SVAI|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |SVAI|[i] ≤ FADE_FRAC · |climax_SVAI|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SvaiFade → −d; SvaiWith → +d; SvaiBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-volume-arrival-intensity-htf

Upstream: volume-arrival-intensity (VAI unsigned sum(V)/W) 0/24
FAMILY_EXHAUSTED; trade-arrival-intensity + quote-timing + trade-wait +
size-mean + large-trade-share family + size-moments + volume-throughput
exhausted; claimable session_order maintains ortho+AR ~0.2565%/day.
Still microstructure. ENABLE=false; no gate relax.

Mechanism: signed volume *throughput* arrival rate SVAI=sum(s)/W
on CLV-signed tick_volume bars; climax on |SVAI| then fade ->
SvaiFade/With/Both.
Not VAI unsigned sum(V)/W; not TAI sum(trade_flag)/W; not TSK/TSS/TSD/TS;
not LTS/SLTS/LTCS/SLTCS; not TD wait; not QD/QAR/TQR/QRI; not RVOL;
not OFI ratio sum(s)/sum(V); not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL;
not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-volume-"
    "arrival-intensity (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate + volume-throughput + signed-volume-"
    "throughput done): "
    "signed-trade-arrival-intensity-htf — "
    "signed count arrival rate sum(sign(s))/W "
    "(!= SVAI signed volume sum(s)/W; != VAI unsigned sum(V)/W; "
    "!= TAI unsigned count; != TSK/TSS/TSD/TS; != LTS/SLTS/LTCS/SLTCS; "
    "!= TD; != QD/QAR/TQR/QRI; != RVOL; != OFI ratio; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN)"
)'''

MECH = '''"mechanism": (
            "signed-volume-arrival-intensity "
            "(SVAI=sum(s)/W signed volume throughput on CLV-signed tick_volume; "
            "|SVAI|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SvaiFade/With/Both); "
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
def signed_volume_arrival_intensity_series(
    bars: np.ndarray,
    win: int = SVAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal *signed* volume *throughput* arrival rate.

    Returns
    -------
    rate : sum(s) / W rolling; warm → NaN
    shock_signs : sign(rate) at i (0 if |rate|≈0)
    """
    if win < 4:
        raise ValueError("svai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity with VAI; SVAI sums all bars
    # (zeros contribute 0). Event floor only gates shock_signs fallback.
    _ = float(vol_floor)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        s_sum = float(np.nansum(signed[start : i + 1]))
        mu = s_sum / float(win)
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
def is_svai_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |SVAI| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_svai_fade(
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
        if not is_svai_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_svai_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def svai_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SvaiWith":
        return d
    if mode == "SvaiFade":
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
        ('MODE_NAMES = ("VaiFade", "VaiWith", "VaiBoth")',
         'MODE_NAMES = ("SvaiFade", "SvaiWith", "SvaiBoth")'),
        ("# Pure volume throughput arrival-rate window / volume event floor.",
         "# Signed volume throughput arrival-rate window / volume event floor."),
        ("volume_arrival_intensity_htf", "signed_volume_arrival_intensity_htf"),
        ("volume_arrival_intensity_series", "signed_volume_arrival_intensity_series"),
        ("assert_volume_arrival_intensity_htf_geometry",
         "assert_signed_volume_arrival_intensity_htf_geometry"),
        ("register_volume_arrival_intensity_htf_runners",
         "register_signed_volume_arrival_intensity_htf_runners"),
        ("strat_volume_arrival_intensity_htf", "strat_signed_volume_arrival_intensity_htf"),
        ("is_vai_climax", "is_svai_climax"),
        ("find_vai_fade", "find_svai_fade"),
        ("vai_side", "svai_side"),
        ('"VaiWith"', '"SvaiWith"'),
        ('"VaiFade"', '"SvaiFade"'),
        ('"VaiBoth"', '"SvaiBoth"'),
        ("VaiFade", "SvaiFade"),
        ("VaiWith", "SvaiWith"),
        ("VaiBoth", "SvaiBoth"),
        ("vai win", "svai win"),
        ("vai_win", "svai_win"),
        ('"VOLUME_ARRIVAL_INTENSITY_HTF"', '"SIGNED_VOLUME_ARRIVAL_INTENSITY_HTF"'),
        ('"volume_arrival_intensity_htf"', '"signed_volume_arrival_intensity_htf"'),
        ("expected vai fade", "expected svai fade"),
        ("vai climax", "svai climax"),
        ("vai fade", "svai fade"),
        ("high volume-throughput regime", "high signed-volume-throughput regime"),
        ("busy-volume", "busy-signed-volume"),
        ("sparse-volume", "sparse-signed-volume"),
        ('reason="VOLUME_ARRIVAL_INTENSITY_HTF"',
         'reason="SIGNED_VOLUME_ARRIVAL_INTENSITY_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    # Lookbehind-safe: do not turn header SVAI_WIN into SSVAI_WIN.
    text = re.sub(r"(?<!S)VAI_WIN", "SVAI_WIN", text)

    # Replace series body.
    start = text.find("def signed_volume_arrival_intensity_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Replace climax/fade/side with abs-magnitude versions.
    c0 = text.find("def is_svai_climax(")
    if c0 < 0:
        raise SystemExit("is_svai_climax missing")
    c1 = text.find("\ndef assert_signed_volume_arrival_intensity_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Signed intensity toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_svai_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected svai fade at j=4 sign=+1 got side={side} j={j}")
    if svai_side(1, "SvaiFade") != -1:
        raise RuntimeError("SvaiFade must fade high signed-volume-throughput regime")
    if svai_side(1, "SvaiWith") != 1:
        raise RuntimeError("SvaiWith must follow high signed-volume-throughput regime")
    if svai_side(1, "SvaiBoth") != -1:
        raise RuntimeError("SvaiBoth prefers fade")
    # Negative climax also fires.
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_svai_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg svai fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_svai_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+svai climax must fire")
    if not is_svai_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-svai climax must fire on |rate|")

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
    # Persistent buy pressure: close near high → s≈+V; SVAI≈+1900.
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
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 1800.0

    rate_hi, signs_hi = signed_volume_arrival_intensity_series(
        bars_hi, win=SVAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = SVAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("SVAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 1000.0):
        raise RuntimeError(f"buy-pressure SVAI must be large +ve got {hi_m}")
    if float(np.nanmean(signs_hi[warm:].astype(np.float64))) < 0.5:
        raise RuntimeError("buy-pressure shock_signs must be mostly +1")

    # Persistent sell pressure: close near low → s≈−V; SVAI≈−1900.
    bars_sell = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_sell["time"][i] = i
        bars_sell["open"][i] = m + 0.01
        bars_sell["high"][i] = m + half
        bars_sell["low"][i] = m - half
        bars_sell["close"][i] = m - half * 0.9
        bars_sell["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 1800.0
    rate_sell, signs_sell = signed_volume_arrival_intensity_series(
        bars_sell, win=SVAI_WIN, vol_floor=VOL_FLOOR
    )
    sell_m = float(np.nanmean(rate_sell[warm:]))
    if not (np.isfinite(sell_m) and sell_m < -1000.0):
        raise RuntimeError(f"sell-pressure SVAI must be large -ve got {sell_m}")

    # Sparse / alternating signed → low |SVAI|.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        # alternate close so signed cancels
        bars_lo["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_lo["tick_volume"][i] = 800.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = signed_volume_arrival_intensity_series(
        bars_lo, win=SVAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rate_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.5:
        raise RuntimeError(
            f"sparse/cancel SVAI |rate| must be << buy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    svai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    svai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ VAI unsigned throughput: same bars_hi → VAI>0 large; SVAI signed ≈ VAI
    # on one-sided buy, but on cancel path SVAI≈0 while VAI>0.
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_hi, _ = volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    vai_hi_v = np.nan_to_num(vai_hi[lo:], nan=0.0)
    vai_lo_v = np.nan_to_num(vai_lo[lo:], nan=0.0)
    # cancel path: VAI remains positive throughput; SVAI near 0
    if float(np.nanmean(vai_lo[lo:])) <= abs(hi_m) * 0.01:
        raise RuntimeError("VAI on cancel path must stay positive throughput")
    if np.allclose(svai_lo_v, vai_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI cancel path must not equal VAI unsigned path")
    if float(np.max(np.abs(svai_lo_v - vai_lo_v))) < 1.0:
        raise RuntimeError("SVAI must diverge from VAI by >=1 on cancel synthetic")

    # ≠ TAI count rate
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_hi, _ = trade_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    tai_hi_v = np.nan_to_num(tai_hi[lo:], nan=0.0)
    if np.allclose(svai_v, tai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI path must not be identical to TAI count path")

    # ≠ OFI ratio (bounded); SVAI is absolute rate
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    ofi_v = np.nan_to_num(ofi[lo:], nan=0.0)
    if np.allclose(svai_v, ofi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI path must not be identical to OFI ratio path")
    if float(np.max(np.abs(svai_v))) < 10.0:
        raise RuntimeError("SVAI absolute rate must exceed OFI-scale magnitudes")
    if float(np.nanmax(np.abs(ofi[lo:]))) > 1.0 + 1e-6:
        raise RuntimeError("OFI must stay in [-1,1]")

    # ≠ TS conditional mean
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_lo, _ = trade_size_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(svai_lo_v, np.nan_to_num(ts_lo[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI path must not be identical to TS mean path")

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
        if np.allclose(svai_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVAI path must not be identical to {name} path")

    # ≠ SLTS signed large share (bounded)
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    slts, _ = signed_large_trade_share_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(svai_v, np.nan_to_num(slts[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI path must not be identical to SLTS share path")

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
        if len(other) != len(svai_v):
            other = np.nan_to_num(series[lo:lo + len(svai_v)], nan=0.0)
        if np.allclose(svai_v, other[: len(svai_v)], rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVAI path must not be identical to {name} path")

    # RVOL≈1 proxy must not equal absolute SVAI
    rvol_proxy = np.ones(len(svai_v), dtype=np.float64)
    if np.allclose(svai_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAI absolute signed rate must not equal RVOL≈1 proxy")
'''

    assert_fn = text.find("def assert_signed_volume_arrival_intensity_htf_geometry")
    # Wipe old geometry body that still has VAI toy/synth (already partly renamed).
    # Find first executable line after def and replace through strat fn.
    syn0 = text.find("    intens = np.array", assert_fn)
    if syn0 < 0:
        syn0 = text.find("    n = 200", assert_fn)
    if syn0 < 0:
        raise SystemExit("geometry body missing")
    syn1 = text.find("\ndef strat_signed_volume_arrival_intensity_htf(", syn0)
    if syn1 < 0:
        raise SystemExit("strat fn missing")
    text = text[:syn0] + new_geom + "\n" + text[syn1:]

    # Strat: use abs intensity for mean_lam (like SLTS).
    text = text.replace(
        "    intens_fill = np.nan_to_num(intensity, nan=0.0)\n"
        "    mean_lam = rolling_mean_mag(intens_fill, look)",
        "    intens_fill = np.abs(np.nan_to_num(intensity, nan=0.0))\n"
        "    mean_lam = rolling_mean_mag(intens_fill, look)",
    )

    text = _replace_pairs(
        text,
        [
            ('"VAI_WIN"', '"SVAI_WIN"'),
            ('"volume_arrival_intensity_series"',
             '"signed_volume_arrival_intensity_series"'),
            ('"is_vai_climax"', '"is_svai_climax"'),
            ('"find_vai_fade"', '"find_svai_fade"'),
            ('"vai_side"', '"svai_side"'),
        ],
    )

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    exact = [
        (
            "from a6research.volume_arrival_intensity_htf_strats_v1 import",
            "from a6research.signed_volume_arrival_intensity_htf_strats_v1 import",
        ),
        (
            "assert_volume_arrival_intensity_htf_geometry",
            "assert_signed_volume_arrival_intensity_htf_geometry",
        ),
        (
            "register_volume_arrival_intensity_htf_runners",
            "register_signed_volume_arrival_intensity_htf_runners",
        ),
        (
            "session_order_token_ortho_base_plus_vai_admitted",
            "session_order_token_ortho_base_plus_svai_admitted",
        ),
        (
            "volume_arrival_intensity_climax_then_fade",
            "signed_volume_arrival_intensity_climax_then_fade",
        ),
        ("admitted volume-arrival-intensity", "admitted signed-volume-arrival-intensity"),
        (
            "volume-arrival-intensity fade often clusters",
            "signed-volume-arrival-intensity fade often clusters",
        ),
        ("pure volume throughput arrival rate", "signed volume throughput arrival rate"),
        ("VaiFade/With/Both", "SvaiFade/With/Both"),
        ("is_vai_passer", "is_svai_passer"),
        ('f"vai-{passer', 'f"svai-{passer'),
        ("H-VAI-", "H-SVAI-"),
        ("THICK_EDGE_VAIHTF", "THICK_EDGE_SVAIHTF"),
        ("THICK_EDGE_VAI ", "THICK_EDGE_SVAI "),
        # VAIHTF only when not already SVAIHTF
        ("VOLUME_ARRIVAL_INTENSITY", "SIGNED_VOLUME_ARRIVAL_INTENSITY"),
        (
            'FAMILY = "volume-arrival-intensity-htf"',
            'FAMILY = "signed-volume-arrival-intensity-htf"',
        ),
        (
            "thick_edge_volume_arrival_intensity_htf_2026_12_10",
            "thick_edge_signed_volume_arrival_intensity_htf_2026_12_10",
        ),
        (
            'NEXT_FAMILY = "signed-volume-arrival-intensity-htf"',
            'NEXT_FAMILY = "signed-trade-arrival-intensity-htf"',
        ),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    # Lookbehind-safe renames (won't re-prefix signed_).
    text = re.sub(r"(?<!S)VAI_WIN", "SVAI_WIN", text)
    text = re.sub(r"(?<!s)vai_win", "svai_win", text)
    text = re.sub(
        r"(?<!signed_)volume_arrival_intensity_htf",
        "signed_volume_arrival_intensity_htf",
        text,
    )
    text = re.sub(
        r"(?<!signed-)volume-arrival-intensity-htf",
        "signed-volume-arrival-intensity-htf",
        text,
    )
    text = re.sub(
        r"(?<!signed-)volume-arrival-intensity",
        "signed-volume-arrival-intensity",
        text,
    )

    # Upstream VAI evidence — retarget from TAI slot.
    text = text.replace("UPSTREAM_TAI", "UPSTREAM_VAI")
    text = text.replace(
        '    / "thick_edge_trade_arrival_intensity_htf_2026_12_10"',
        '    / "thick_edge_volume_arrival_intensity_htf_2026_12_10"',
    )
    # If UPSTREAM_VAI path was swept into signed OUT_DIR name, restore unsigned VAI.
    text = re.sub(
        r'(UPSTREAM_VAI\s*=\s*\(\s*REPO_ROOT\s*/\s*"research"\s*/\s*"evidence"\s*/\s*)'
        r'"thick_edge_signed_volume_arrival_intensity_htf_2026_12_10"',
        r'\1"thick_edge_volume_arrival_intensity_htf_2026_12_10"',
        text,
    )

    start = text.find("NEXT_FAMILY_NOTE = (")
    end = text.find(")\n\nSYMBOLS_CANDIDATE", start)
    if start < 0 or end < 0:
        raise SystemExit("NEXT_FAMILY_NOTE block missing")
    text = text[:start] + NEXT_NOTE + text[end + 1 :]

    m0 = text.find('"mechanism": (')
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m0 < 0 or m1 < 0:
        raise SystemExit("mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    # Extra not_* flags
    for flag in (
        "not_volume_arrival_intensity",
        "not_trade_arrival_intensity",
        "not_relative_volume_thrust",
        "not_ofi_ratio",
        "not_trade_quote_ratio",
        "not_quote_arrival_rate",
        "not_quote_duration",
        "not_trade_duration",
        "not_trade_size",
        "not_trade_size_dispersion",
        "not_trade_size_skew",
        "not_trade_size_kurtosis",
        "not_large_trade_share_family",
    ):
        key = f'"{flag}": True,'
        if key not in text:
            needle = '"not_trade_quote_ratio": True,'
            if needle in text:
                text = text.replace(
                    needle,
                    needle + f'\n            "{flag}": True,',
                    1,
                )

    # Honor VAI pause
    if "volume_arrival_intensity_exhausted_honored" not in text:
        text = text.replace(
            '"not_volume_arrival_intensity": True,',
            '"not_volume_arrival_intensity": True,\n'
            '            "volume_arrival_intensity_exhausted_honored": True,',
            1,
        )

    text = text.replace(
        "≠ TAI count; ≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ RVOL; ≠ ITS short/long π gap",
        "≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio; ≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ RVOL; ≠ ITS short/long π gap",
    )

    DST_V1.write_text(text, encoding="utf-8")
    DST_RUNNER.write_text(
        '''"""CLI: signed-volume-arrival-intensity HTF (signed volume rate + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_volume_arrival_intensity_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_V1}")
    print(f"wrote {DST_RUNNER}")


def main() -> None:
    gen_strats()
    gen_v1()
    # Sanity must-haves
    st = DST_STRATS.read_text(encoding="utf-8")
    v1 = DST_V1.read_text(encoding="utf-8")
    for must in (
        "SVAI_WIN",
        "SvaiFade",
        "signed_volume_arrival_intensity_series",
        "is_svai_climax",
        "abs(float(lam_i))",
        "assert_signed_volume_arrival_intensity_htf_geometry",
    ):
        print(("ok" if must in st else "MISSING"), "strats:", must)
    for must in (
        'FAMILY = "signed-volume-arrival-intensity-htf"',
        'NEXT_FAMILY = "signed-trade-arrival-intensity-htf"',
        "thick_edge_signed_volume_arrival_intensity_htf_2026_12_10",
        "UPSTREAM_VAI",
        "thick_edge_volume_arrival_intensity_htf_2026_12_10",
        "not_volume_arrival_intensity",
        "not_ofi_ratio",
        "SvaiFade/With/Both",
        "SVAI_WIN",
    ):
        print(("ok" if must in v1 else "MISSING"), "v1:", must)
    for bad in (
        "SSVAI_WIN",
        "signed-signed-",
        "assert_signed_signed_",
        'FAMILY = "signed-signed',
        'NEXT_FAMILY = "signed-volume-arrival-intensity-htf"',
        "VaiFade",
    ):
        hit = bad in st or bad in v1
        print(("BAD" if hit else "ok-absent"), bad)


if __name__ == "__main__":
    main()
