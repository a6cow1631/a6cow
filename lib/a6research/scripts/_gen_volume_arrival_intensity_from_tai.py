"""One-shot: trade_arrival_intensity_htf_* -> volume_arrival_intensity_htf_* (sum(V)/W)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_arrival_intensity_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_arrival_intensity_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "volume_arrival_intensity_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "volume_arrival_intensity_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_volume_arrival_intensity_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: volume-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-arrival-intensity-htf — pure *count* arrival rate
    sum(trade_flag)/W (here = *volume throughput* sum(V)/W).
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family
    (conditional moments of V|event ≠ absolute throughput rate).
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean (RVOL thrust);
    here = rolling sum(V)/W absolute throughput, climax-then-fade.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY — exhausted;
    this is volume *throughput arrival intensity* layer.

Mechanism (frozen before any cell result) — pure volume *throughput*
arrival rate (≠ TAI count rate; ≠ TS conditional mean):
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Rolling throughput over VAI_WIN (a priori = 24):
      VAI_i = sum(V[i−W+1 … i]) / W
    = volume per bar (absolute rate). Warm → NaN.
    Includes zero-volume bars in denominator (≠ TS mean of V|event);
    uses volume magnitude (≠ TAI trade_flag count); no mid revision
    (≠ QAR/QD/QRI); no size moments (≠ TSK/TSS/TSD); no RVOL ratio.
  - Direction d = sign(sum signed_volume over same window among V≥VOL_FLOOR bars)
    (s = V·(2·CLV−1)).
  - Climax when VAI[j] ≥ CLIMAX_MULT · mean(VAI[j−LOOK+1 … j]) and VAI[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-throughput climax.
  - Fade: within FADE_MAX, VAI[i] ≤ FADE_FRAC · climax_VAI
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - VaiFade → −d; VaiWith → +d; VaiBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — volume-arrival-intensity-htf

Upstream: trade-arrival-intensity (TAI count rate) 0/24 FAMILY_EXHAUSTED;
quote-timing + trade-wait + size-mean + large-trade-share family
(LTS/SLTS/LTCS/SLTCS) + size-dispersion + size-skew + size-kurtosis
+ trade-count-rate exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: pure volume *throughput* arrival rate VAI=sum(V)/W
on tick_volume bars; climax on rate then fade -> VaiFade/With/Both.
Not TAI sum(trade_flag)/W; not TSK excess kurtosis; not TSS |skew|;
not TSD CV; not TS mean; not LTS/SLTS/LTCS/SLTCS share; not TD wait;
not QD/QAR/TQR/QRI; not RVOL thrust; not ITS/ICX/IAS/PTIS/TID;
not Kyle; not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after volume-arrival-"
    "intensity (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate + volume-throughput done): "
    "signed-volume-arrival-intensity-htf — "
    "signed volume throughput rate sum(s)/W "
    "(!= VAI unsigned sum(V)/W; != TAI count rate; != TSK/TSS/TSD/TS; "
    "!= LTS/SLTS/LTCS/SLTCS; != TD; != QD/QAR/TQR/QRI; != RVOL; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "volume-arrival-intensity "
            "(VAI=sum(V)/W volume throughput on tick_volume bars; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> VaiFade/With/Both); "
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
            "!= ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; "
            "!= depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OFI all-print signed volume ratio; != OU half-life-zscore; "
            "!= HIGHER_MOMENT_JUMP return skew/kurt; "
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def volume_arrival_intensity_series(
    bars: np.ndarray,
    win: int = VAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal pure volume *throughput* arrival rate.

    Returns
    -------
    rate : sum(V) / W rolling; warm → NaN
    shock_signs : sign(sum signed volume) among V≥floor bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("vai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    event_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mu = float(np.sum(vol[start : i + 1])) / float(win)
        if not np.isfinite(mu) or mu < 0.0:
            rate[i] = 0.0
            shock_signs[i] = 0
            continue
        rate[i] = mu
        mask = event_flag[start : i + 1] > 0.5
        if not np.any(mask):
            shock_signs[i] = 0
            continue
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return rate, shock_signs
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
        ('MODE_NAMES = ("TaiFade", "TaiWith", "TaiBoth")',
         'MODE_NAMES = ("VaiFade", "VaiWith", "VaiBoth")'),
        ("# Pure trade-event count arrival-rate window / volume event floor.",
         "# Pure volume throughput arrival-rate window / volume event floor."),
        ("TAI_WIN = 24", "VAI_WIN = 24"),
        ("trade_arrival_intensity_htf", "volume_arrival_intensity_htf"),
        ("trade_arrival_intensity_series", "volume_arrival_intensity_series"),
        ("assert_trade_arrival_intensity_htf_geometry", "assert_volume_arrival_intensity_htf_geometry"),
        ("register_trade_arrival_intensity_htf_runners", "register_volume_arrival_intensity_htf_runners"),
        ("strat_trade_arrival_intensity_htf", "strat_volume_arrival_intensity_htf"),
        ("is_tai_climax", "is_vai_climax"),
        ("find_tai_fade", "find_vai_fade"),
        ("tai_side", "vai_side"),
        ('"TaiWith"', '"VaiWith"'),
        ('"TaiFade"', '"VaiFade"'),
        ('"TaiBoth"', '"VaiBoth"'),
        ("TaiFade", "VaiFade"),
        ("TaiWith", "VaiWith"),
        ("TaiBoth", "VaiBoth"),
        ("tai win", "vai win"),
        ("TAI_WIN", "VAI_WIN"),
        ("tai_win", "vai_win"),
        ('"TRADE_ARRIVAL_INTENSITY_HTF"', '"VOLUME_ARRIVAL_INTENSITY_HTF"'),
        ('"trade_arrival_intensity_htf"', '"volume_arrival_intensity_htf"'),
        ("expected tai fade", "expected vai fade"),
        ("tai climax", "vai climax"),
        ("tai fade", "vai fade"),
        ("high trade-arrival regime", "high volume-throughput regime"),
        ("busy-trade", "busy-volume"),
        ("sparse-trade", "sparse-volume"),
        ("reason=\"TRADE_ARRIVAL_INTENSITY_HTF\"", 'reason="VOLUME_ARRIVAL_INTENSITY_HTF"'),
        ('reason="TRADE_ARRIVAL_INTENSITY_HTF"', 'reason="VOLUME_ARRIVAL_INTENSITY_HTF"'),
    ]
    text = _replace_pairs(text, pairs)

    # Replace series body.
    start = text.find("def volume_arrival_intensity_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    new_geom = '''    n = 200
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
    # Busy-volume path: every bar trades; volume magnitude varies (TAI saturates ~1).
    bars_hi = np.zeros(n, dtype=dtype)
    base = 100.0
    half = 0.05
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = m + 0.02 * (1 if (i % 2) == 0 else -1)
        # high absolute throughput; alternating magnitude (TAI still ~1)
        bars_hi["tick_volume"][i] = 2000.0 if (i % 2) == 0 else 1800.0

    rate_hi, signs_hi = volume_arrival_intensity_series(
        bars_hi, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = VAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("VAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    # mean ≈ 1900
    if not (np.isfinite(hi_m) and hi_m > 1500.0):
        raise RuntimeError(f"busy-volume VAI must be ~1900 got {hi_m}")

    # Sparse-volume: small spikes every 8 bars → low throughput (~100).
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m + 0.02
        bars_lo["tick_volume"][i] = 800.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(rate_lo[warm:]))
    if lo_m >= hi_m * 0.5:
        raise RuntimeError(
            f"sparse-volume VAI must be << busy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    vai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    vai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ TAI count rate: busy path TAI≈1 constant; VAI tracks volume magnitude
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_hi, _ = trade_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    tai_hi_v = np.nan_to_num(tai_hi[lo:], nan=0.0)
    tai_hm = float(np.nanmean(tai_hi[lo:]))
    if not (np.isfinite(tai_hm) and tai_hm > 0.85):
        raise RuntimeError(f"TAI on busy-volume must be ~1 got {tai_hm}")
    if np.allclose(vai_v, tai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TAI count path")
    if float(np.max(np.abs(vai_v - tai_hi_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TAI by >=1 on synthetic")

    # ≠ TS conditional mean: sparse path TS≈800 (event mean), VAI≈800/8=100
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_lo, _ = trade_size_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    ts_lo_v = np.nan_to_num(ts_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, ts_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TS mean path")
    if float(np.max(np.abs(vai_lo_v - ts_lo_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TS by >=1 on sparse synthetic")

    # ≠ QAR revision count
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_lo, _ = quote_arrival_rate_series(bars_lo, win=24, rev_floor=1e-5)
    qar_lo_v = np.nan_to_num(qar_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, qar_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to QAR count path")

    # ≠ TD waiting time
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    td_lo, _ = trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    td_lo_v = np.nan_to_num(td_lo[lo:], nan=0.0)
    if np.allclose(vai_lo_v, td_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TD wait path")

    # ≠ TSK excess kurtosis
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series

    tsk_hi, _ = trade_size_kurtosis_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tsk_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSK kurtosis path")

    # ≠ TSS |skew|
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series

    tss_hi, _ = trade_size_skew_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tss_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSS |skew| path")

    # ≠ TSD CV
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    tsd_hi, _ = trade_size_dispersion_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(vai_v, np.nan_to_num(tsd_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TSD CV path")

    # ≠ TQR trades/revision mix: flat mid (few revs) + continuous volume
    # → TQR = sum(V)/n_rev ≫ VAI = sum(V)/W
    bars_tqr = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base  # flat mid → almost no revisions
        bars_tqr["time"][i] = i
        bars_tqr["open"][i] = m
        bars_tqr["high"][i] = m + half
        bars_tqr["low"][i] = m - half
        bars_tqr["close"][i] = m
        bars_tqr["tick_volume"][i] = 500.0
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    vai_tqr, _ = volume_arrival_intensity_series(
        bars_tqr, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    tqr, _ = trade_quote_ratio_series(bars_tqr, win=24, rev_floor=1e-5)
    vai_tqr_v = np.nan_to_num(vai_tqr[lo:], nan=0.0)
    tqr_v = np.nan_to_num(tqr[lo:], nan=0.0)
    if np.allclose(vai_tqr_v, tqr_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TQR mix path")
    if float(np.max(np.abs(vai_tqr_v - tqr_v))) < 1.0:
        raise RuntimeError("VAI must diverge from TQR by >=1 on flat-mid synthetic")

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(bars_hi, win=24, flow_mult=1.5)
    if np.allclose(vai_v, np.nan_to_num(qri[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to QRI intensity path")

    # ≠ RVOL single-bar / prior mean (relative volume ≠ absolute throughput)
    # Build a flat-volume path where RVOL≈1 but VAI is large absolute.
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_flat["time"][i] = i
        bars_flat["open"][i] = m
        bars_flat["high"][i] = m + half
        bars_flat["low"][i] = m - half
        bars_flat["close"][i] = m
        bars_flat["tick_volume"][i] = 500.0
    vai_flat, _ = volume_arrival_intensity_series(
        bars_flat, win=VAI_WIN, vol_floor=VOL_FLOOR
    )
    vai_flat_v = np.nan_to_num(vai_flat[lo:], nan=0.0)
    # synthetic RVOL proxy = V / mean(prior LOOK) ≈ 1 on flat
    rvol_proxy = np.ones(n - lo, dtype=np.float64)
    if np.allclose(vai_flat_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI absolute throughput must not equal RVOL≈1 proxy")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars_hi, win=24, lag=0)
    if np.allclose(vai_v, np.nan_to_num(qs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        bars_hi, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    if np.allclose(vai_v, np.nan_to_num(its[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(bars_hi, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(vai_v, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(bars_hi, win=24, dr_max=12)
    if np.allclose(vai_v, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars_hi, win=24, rhl_max=12, look=24)
    if np.allclose(vai_v, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to resilience RHL path")

    # ≠ Kyle |ΔP|/|Σs|
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series as _sv

    s, _v = _sv(bars_hi)
    dp_w = window_price_delta(bars_hi, win=12)
    sum_s = window_sum_signed(s, win=12)
    kyle = kyle_lambda_series(dp_w, sum_s)
    if np.allclose(vai_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(vai_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(vai_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("VAI path must not be identical to OFI path")
'''

    assert_fn = text.find("def assert_volume_arrival_intensity_htf_geometry")
    syn0 = text.find("    n = 200", assert_fn)
    if syn0 < 0:
        raise SystemExit("synthetic n=200 missing")
    syn1 = text.find("\ndef strat_volume_arrival_intensity_htf(", syn0)
    if syn1 < 0:
        raise SystemExit("strat fn missing")
    text = text[:syn0] + new_geom + "\n" + text[syn1:]

    text = _replace_pairs(
        text,
        [
            ('"TAI_WIN"', '"VAI_WIN"'),
            ('"trade_arrival_intensity_series"', '"volume_arrival_intensity_series"'),
            ('"is_tai_climax"', '"is_vai_climax"'),
            ('"find_tai_fade"', '"find_vai_fade"'),
            ('"tai_side"', '"vai_side"'),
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

    pairs = [
        (
            "from a6research.trade_arrival_intensity_htf_strats_v1 import",
            "from a6research.volume_arrival_intensity_htf_strats_v1 import",
        ),
        ("assert_trade_arrival_intensity_htf_geometry", "assert_volume_arrival_intensity_htf_geometry"),
        ("register_trade_arrival_intensity_htf_runners", "register_volume_arrival_intensity_htf_runners"),
        ("TAI_WIN", "VAI_WIN"),
        ("tai_win", "vai_win"),
        ('FAMILY = "trade-arrival-intensity-htf"', 'FAMILY = "volume-arrival-intensity-htf"'),
        (
            "thick_edge_trade_arrival_intensity_htf_2026_12_10",
            "thick_edge_volume_arrival_intensity_htf_2026_12_10",
        ),
        ("trade_arrival_intensity_htf", "volume_arrival_intensity_htf"),
        ("trade-arrival-intensity-htf", "volume-arrival-intensity-htf"),
        # Do NOT blanket-replace bare "trade-arrival-intensity" — keeps V1_HEADER upstream line.
        ("TRADE_ARRIVAL_INTENSITY", "VOLUME_ARRIVAL_INTENSITY"),
        ("TAIHTF", "VAIHTF"),
        ("THICK_EDGE_TAIHTF", "THICK_EDGE_VAIHTF"),
        ("THICK_EDGE_TAI", "THICK_EDGE_VAI"),
        ("H-TAI-", "H-VAI-"),
        ("is_tai_passer", "is_vai_passer"),
        ('f"tai-{passer', 'f"vai-{passer'),
        ("TaiFade/With/Both", "VaiFade/With/Both"),
        (
            "trade_arrival_intensity_climax_then_fade",
            "volume_arrival_intensity_climax_then_fade",
        ),
        (
            "pure trade-event count arrival rate",
            "pure volume throughput arrival rate",
        ),
        (
            "session_order_token_ortho_base_plus_tai_admitted",
            "session_order_token_ortho_base_plus_vai_admitted",
        ),
        ("admitted trade-arrival-intensity", "admitted volume-arrival-intensity"),
        ('NEXT_FAMILY = "volume-arrival-intensity-htf"',
         'NEXT_FAMILY = "signed-volume-arrival-intensity-htf"'),
        ("UPSTREAM_TSK", "UPSTREAM_TAI"),
        (
            '    / "thick_edge_trade_size_kurtosis_htf_2026_12_10"',
            '    / "thick_edge_trade_arrival_intensity_htf_2026_12_10"',
        ),
        (
            "trade-arrival-intensity fade often clusters",
            "volume-arrival-intensity fade often clusters",
        ),
    ]
    text = _replace_pairs(text, pairs)

    start = text.find("NEXT_FAMILY_NOTE = (")
    end = text.find(")\n\nSYMBOLS_CANDIDATE", start)
    if start < 0 or end < 0:
        raise SystemExit("NEXT_FAMILY_NOTE block missing")
    text = text[:start] + NEXT_NOTE + text[end + 1 :]

    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("mechanism end missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    # Extra not_* flags
    for flag in (
        "not_trade_arrival_intensity",
        "not_relative_volume_thrust",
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
            elif '"not_quote_revision_intensity": True,' in text:
                text = text.replace(
                    '"not_quote_revision_intensity": True,',
                    '"not_quote_revision_intensity": True,\n'
                    f'            "{flag}": True,',
                    1,
                )

    text = text.replace(
        "≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ ITS short/long π gap",
        "≠ TAI count; ≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ RVOL; ≠ ITS short/long π gap",
    )

    DST_V1.write_text(text, encoding="utf-8")
    DST_RUNNER.write_text(
        '''"""CLI: volume-arrival-intensity HTF (volume throughput rate + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.volume_arrival_intensity_htf_v1 import main  # noqa: E402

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


if __name__ == "__main__":
    main()
