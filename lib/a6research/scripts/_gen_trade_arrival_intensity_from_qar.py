"""One-shot: quote_arrival_rate_htf_* -> trade_arrival_intensity_htf_* (sum(trade_flag)/W)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "quote_arrival_rate_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "quote_arrival_rate_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_arrival_intensity_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_arrival_intensity_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_arrival_intensity_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-arrival-intensity HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-size-kurtosis-htf — excess kurtosis g2=m4/s^4−3 of V|event
    (here = pure *count* arrival rate sum(trade_flag)/W).
  - ≠ trade-size-skew / dispersion / mean — size-moment family.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade *waiting time*
    (dual of count rate; wait ≠ rate).
  - ≠ quote-arrival-rate-htf — pure mid-*revision* count arrival rate
    sum(rev_flag)/W (quote events ≠ trade events).
  - ≠ quote-duration / trade-quote-ratio / quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS — exhausted;
    this is trade-event *count arrival intensity* layer.

Mechanism (frozen before any cell result) — pure trade-event *count*
arrival rate (Engle ACD intensity dual of TD wait; ≠ QAR revision rate):
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori — event indicator only; size discarded).
  - Rolling arrival rate over TAI_WIN (a priori = 24):
      TAI_i = sum(trade_flag[i−W+1 … i]) / W
    = trade-event *count* per bar (pure rate). Warm → NaN.
    No volume in numerator (≠ volume-arrival; ≠ TS mean); no gap mean (≠ TD);
    no mid revision (≠ QAR/QD/QRI); no size moments (≠ TSK/TSS/TSD).
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1); ≠ QAR mid-Δm direction).
  - Climax when TAI[j] ≥ CLIMAX_MULT · mean(TAI[j−LOOK+1 … j]) and TAI[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-arrival climax.
  - Fade: within FADE_MAX, TAI[i] ≤ FADE_FRAC · climax_TAI
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TaiFade → −d; TaiWith → +d; TaiBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-arrival-intensity-htf

Upstream: trade-size-kurtosis (TSK/excess kurtosis) 0/24 FAMILY_EXHAUSTED;
quote-timing + trade-wait + size-mean + large-trade-share family
(LTS/SLTS/LTCS/SLTCS) + size-dispersion + size-skew + size-kurtosis
exhausted; size-moment family done; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: pure trade-event *count* arrival rate TAI=sum(trade_flag)/W
on volume-event bars; climax on rate then fade -> TaiFade/With/Both.
Not TSK excess kurtosis; not TSS |skew|; not TSD CV; not TS mean;
not LTS/SLTS/LTCS/SLTCS share; not TD wait; not QD/QAR/TQR/QRI;
not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL; not DR; not quote-slope;
not PIN/ES-RS/Amihud/VPIN/OFI; not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-arrival-"
    "intensity (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate done): "
    "volume-arrival-intensity-htf — "
    "volume throughput rate sum(V)/W "
    "(!= TAI sum(trade_flag)/W count rate; != TSK/TSS/TSD/TS size moments; "
    "!= LTS/SLTS/LTCS/SLTCS share; != TD wait; != QD/QAR/TQR/QRI; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-arrival-intensity "
            "(TAI=sum(trade_flag)/W count rate on volume-event bars; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TaiFade/With/Both); "
            "!= TSK excess kurtosis(V|event); "
            "!= TSS |skew|=|m3/s^3|; "
            "!= TSD CV=std/mean; "
            "!= TS conditional mean V|event; "
            "!= LTS unsigned volume share; != SLTS signed volume net; "
            "!= LTCS unsigned count share; != SLTCS signed count net; "
            "!= TD mean inter-trade wait; "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W quote count; "
            "!= TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; "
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
def trade_arrival_intensity_series(
    bars: np.ndarray,
    win: int = TAI_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal pure trade-event *count* arrival rate.

    Returns
    -------
    rate : sum(trade_flag) / W rolling; warm → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("tai win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    rate = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        n_tr = float(np.sum(trade_flag[start : i + 1]))
        mu = n_tr / float(win)
        if not np.isfinite(mu) or mu < 0.0:
            rate[i] = 0.0
            shock_signs[i] = 0
            continue
        rate[i] = mu
        mask = trade_flag[start : i + 1] > 0.5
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

    # Inject volume + signed helpers after rolling_mean_mag import.
    if "signed_volume_series" not in text:
        text = text.replace(
            "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag\n",
            "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n"
            "from a6research.volume_delta_exhaustion_htf_strats_v1 import rolling_mean_mag\n",
        )

    pairs = [
        ('MODE_NAMES = ("QarFade", "QarWith", "QarBoth")',
         'MODE_NAMES = ("TaiFade", "TaiWith", "TaiBoth")'),
        ("# Pure mid-revision count arrival-rate window / revision event floor.",
         "# Pure trade-event count arrival-rate window / volume event floor."),
        ("QAR_WIN = 24", "TAI_WIN = 24"),
        ("REV_FLOOR = 1e-5", "VOL_FLOOR = 1.0"),
        ("quote_arrival_rate_htf", "trade_arrival_intensity_htf"),
        ("quote_arrival_rate_series", "trade_arrival_intensity_series"),
        ("assert_quote_arrival_rate_htf_geometry", "assert_trade_arrival_intensity_htf_geometry"),
        ("register_quote_arrival_rate_htf_runners", "register_trade_arrival_intensity_htf_runners"),
        ("strat_quote_arrival_rate_htf", "strat_trade_arrival_intensity_htf"),
        ("is_qar_climax", "is_tai_climax"),
        ("find_qar_fade", "find_tai_fade"),
        ("qar_side", "tai_side"),
        ('"QarWith"', '"TaiWith"'),
        ('"QarFade"', '"TaiFade"'),
        ('"QarBoth"', '"TaiBoth"'),
        ("QarFade", "TaiFade"),
        ("QarWith", "TaiWith"),
        ("QarBoth", "TaiBoth"),
        ("qar win", "tai win"),
        ("QAR_WIN", "TAI_WIN"),
        ("qar_win", "tai_win"),
        ("REV_FLOOR", "VOL_FLOOR"),
        ("rev_floor", "vol_floor"),
        ('"QUOTE_ARRIVAL_RATE_HTF"', '"TRADE_ARRIVAL_INTENSITY_HTF"'),
        ('"quote_arrival_rate_htf"', '"trade_arrival_intensity_htf"'),
        ("expected qar fade", "expected tai fade"),
        ("qar climax", "tai climax"),
        ("qar fade", "tai fade"),
        ("high arrival-rate regime", "high trade-arrival regime"),
        ("busy-revision", "busy-trade"),
        ("sparse-revision", "sparse-trade"),
        ("reason=\"QUOTE_ARRIVAL_RATE_HTF\"", 'reason="TRADE_ARRIVAL_INTENSITY_HTF"'),
        ('reason="QUOTE_ARRIVAL_RATE_HTF"', 'reason="TRADE_ARRIVAL_INTENSITY_HTF"'),
    ]
    text = _replace_pairs(text, pairs)

    # Add _volume_series if missing (QAR has _mid_series).
    if "def _volume_series(" not in text:
        mid_fn = text.find("def _mid_series(")
        if mid_fn < 0:
            raise SystemExit("_mid_series missing")
        end_mid = text.find("\ndef trade_arrival_intensity_series(", mid_fn)
        if end_mid < 0:
            end_mid = text.find("\ndef quote_arrival_rate_series(", mid_fn)
        vol_fn = '''
def _volume_series(bars: np.ndarray) -> np.ndarray:
    if "tick_volume" in bars.dtype.names:
        v = np.asarray(bars["tick_volume"], dtype=np.float64)
    elif "real_volume" in bars.dtype.names:
        v = np.asarray(bars["real_volume"], dtype=np.float64)
    else:
        raise ValueError("bars missing tick_volume/real_volume")
    return np.nan_to_num(v, nan=0.0)


'''
        # Keep _mid_series for any leftover refs, then add volume helper before series.
        insert_at = text.find("\ndef trade_arrival_intensity_series(")
        if insert_at < 0:
            raise SystemExit("series insert point missing after rename")
        text = text[:insert_at] + "\n" + vol_fn + text[insert_at + 1 :]

    # Replace series body.
    start = text.find("def trade_arrival_intensity_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Replace geometry core: from first series call through OFI check.
    g0 = text.find("    # High arrival-rate path:")
    if g0 < 0:
        g0 = text.find("    # High arrival-rate path")
    if g0 < 0:
        # After rename may still have busy-trade comment from pairs
        g0 = text.find("    n = 200\n")
        if g0 < 0:
            raise SystemExit("geometry block start missing")
        # find dtype block start used in QAR
        g0 = text.find("    n = 200", text.find("def assert_trade_arrival_intensity_htf_geometry"))
    g1 = text.find('        raise RuntimeError("QAR path must not be identical to OFI path")', g0)
    if g1 < 0:
        g1 = text.find('        raise RuntimeError("TAI path must not be identical to OFI path")', g0)
    if g1 < 0:
        # After partial rename
        g1 = text.find("    # ≠ OFI signed imbalance ratio", g0)
        if g1 < 0:
            raise SystemExit("geometry end marker missing")
        g1 = text.find("\n\n", text.find("raise RuntimeError", g1))
    else:
        g1 = text.find("\n", g1) + 1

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
    # Busy-trade path: every bar has volume event; mid path irrelevant.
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
        bars_hi["tick_volume"][i] = 100.0  # every bar trades

    rate_hi, signs_hi = trade_arrival_intensity_series(
        bars_hi, win=TAI_WIN, vol_floor=VOL_FLOOR
    )
    warm = TAI_WIN + 2
    if np.any(np.isfinite(rate_hi[:warm])):
        raise RuntimeError("TAI before warm must be NaN")
    hi_m = float(np.nanmean(rate_hi[warm:]))
    # Almost every bar trades → rate ≈ 1.0 (count/W ≈ W/W)
    if not (np.isfinite(hi_m) and hi_m > 0.85):
        raise RuntimeError(f"busy-trade TAI must be ~1 got {hi_m}")

    # Sparse-trade: volume only every 8 bars → sparse arrivals.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i  # large mid steps (QAR would be busy)
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        bars_lo["close"][i] = m + 0.02
        bars_lo["tick_volume"][i] = 8000.0 if (i % 8) == 0 else 0.0
    rate_lo, _ = trade_arrival_intensity_series(
        bars_lo, win=TAI_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(rate_lo[warm:]))
    if lo_m >= hi_m * 0.5:
        raise RuntimeError(
            f"sparse-trade TAI must be << busy got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    tai_v = np.nan_to_num(rate_hi[lo:], nan=0.0)
    tai_lo_v = np.nan_to_num(rate_lo[lo:], nan=0.0)

    # ≠ QAR revision count: sparse-trade + busy-mid → TAI low, QAR high
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series

    qar_lo, _ = quote_arrival_rate_series(bars_lo, win=24, rev_floor=1e-5)
    qar_lo_v = np.nan_to_num(qar_lo[lo:], nan=0.0)
    qar_lm = float(np.nanmean(qar_lo[lo:]))
    if not (np.isfinite(qar_lm) and qar_lm > 0.85):
        raise RuntimeError(f"QAR on busy-mid sparse-trade must be ~1 got {qar_lm}")
    if np.allclose(tai_lo_v, qar_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to QAR count path")
    if float(np.max(np.abs(tai_lo_v - qar_lo_v))) < 1e-5:
        raise RuntimeError("TAI must diverge from QAR by >=1e-5 on synthetic")

    # ≠ TD waiting time: sparse-trade → TD high, TAI low
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    td_lo, _ = trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)
    td_lo_v = np.nan_to_num(td_lo[lo:], nan=0.0)
    if np.allclose(tai_lo_v, td_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TD wait path")

    # ≠ TSK excess kurtosis (size moment ≠ count rate)
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series

    tsk_hi, _ = trade_size_kurtosis_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(tai_v, np.nan_to_num(tsk_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TSK kurtosis path")

    # ≠ TSS |skew|
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series

    tss_hi, _ = trade_size_skew_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(tai_v, np.nan_to_num(tss_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TSS |skew| path")

    # ≠ TSD CV
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    tsd_hi, _ = trade_size_dispersion_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(tai_v, np.nan_to_num(tsd_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TSD CV path")

    # ≠ TS mean
    from a6research.trade_size_htf_strats_v1 import trade_size_series

    ts_hi, _ = trade_size_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(tai_v, np.nan_to_num(ts_hi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TS mean path")

    # ≠ TQR trades/revision mix
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series

    tqr, _ = trade_quote_ratio_series(bars_hi, win=24, rev_floor=1e-5)
    if np.allclose(tai_v, np.nan_to_num(tqr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TQR mix path")

    # ≠ QRI |Δmid|/mid intensity
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )

    qri, _ = quote_revision_intensity_series(bars_hi, win=24, flow_mult=1.5)
    if np.allclose(tai_v, np.nan_to_num(qri[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to QRI intensity path")

    # ≠ quote-slope level λ
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity

    qs = quote_slope_intensity(bars_hi, win=24, lag=0)
    if np.allclose(tai_v, np.nan_to_num(qs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to quote-slope QS path")

    # ≠ ITS short/long π gap
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )

    its, _ = impact_term_structure_series(
        bars_hi, win=24, h_short=4, h_long=12, shock_mult=2.0
    )
    if np.allclose(tai_v, np.nan_to_num(its[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to ITS term-structure path")

    # ≠ ICX curvature
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series

    icx, _ = impact_convexity_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(tai_v, np.nan_to_num(icx[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to ICX curvature path")

    # ≠ IAS
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series

    ias, _ = impact_asymmetry_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(tai_v, np.nan_to_num(ias[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to IAS asymmetry path")

    # ≠ PTIS
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    ptis, _ = perm_temp_impact_share_series(bars_hi, win=24, perm_h=12, shock_mult=2.0)
    if np.allclose(tai_v, np.nan_to_num(ptis[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to PTIS level-share path")

    # ≠ TID HL
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series

    tid, _ = temp_impact_decay_series(bars_hi, win=24, tid_max=12, shock_mult=2.0)
    if np.allclose(tai_v, np.nan_to_num(tid[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to TID HL path")

    # ≠ depth-replenishment
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series

    dr, _ = depth_replenishment_series(bars_hi, win=24, dr_max=12)
    if np.allclose(tai_v, np.nan_to_num(dr[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to depth-replenishment DR path")

    # ≠ resilience RHL
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    rhl, _ = resilience_half_life_series(bars_hi, win=24, rhl_max=12, look=24)
    if np.allclose(tai_v, np.nan_to_num(rhl[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to resilience RHL path")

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
    if np.allclose(tai_v, np.nan_to_num(kyle[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to Kyle λ path")

    # ≠ Amihud |r|/V
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(tai_v, np.nan_to_num(ami[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to Amihud ILLIQ path")

    # ≠ OFI signed imbalance ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import rolling_ofi_ratio

    s_ofi, v_ofi = _sv(bars_hi)
    ofi = rolling_ofi_ratio(s_ofi, v_ofi, win=24)
    if np.allclose(tai_v, np.nan_to_num(ofi[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("TAI path must not be identical to OFI path")
'''

    # Find start of synthetic block more reliably
    assert_fn = text.find("def assert_trade_arrival_intensity_htf_geometry")
    syn0 = text.find("    n = 200", assert_fn)
    if syn0 < 0:
        raise SystemExit("synthetic n=200 missing")
    # End just before strat_ function
    syn1 = text.find("\ndef strat_trade_arrival_intensity_htf(", syn0)
    if syn1 < 0:
        raise SystemExit("strat fn missing")
    # Keep the fade unit tests that precede n=200
    fade_end = syn0
    text = text[:fade_end] + new_geom + "\n" + text[syn1:]

    # Fix __all__
    text = _replace_pairs(
        text,
        [
            ('"QAR_WIN"', '"TAI_WIN"'),
            ('"REV_FLOOR"', '"VOL_FLOOR"'),
            ('"quote_arrival_rate_series"', '"trade_arrival_intensity_series"'),
            ('"is_qar_climax"', '"is_tai_climax"'),
            ('"find_qar_fade"', '"find_tai_fade"'),
            ('"qar_side"', '"tai_side"'),
        ],
    )

    # strat params: qar_win/rev_floor already renamed via pairs; ensure look check
    text = text.replace(
        "if look < 4 or fade_max < 1 or tai_win != TAI_WIN:",
        "if look < 4 or fade_max < 1 or tai_win != TAI_WIN:",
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
            "from a6research.quote_arrival_rate_htf_strats_v1 import",
            "from a6research.trade_arrival_intensity_htf_strats_v1 import",
        ),
        ("assert_quote_arrival_rate_htf_geometry", "assert_trade_arrival_intensity_htf_geometry"),
        ("register_quote_arrival_rate_htf_runners", "register_trade_arrival_intensity_htf_runners"),
        ("QAR_WIN", "TAI_WIN"),
        ("qar_win", "tai_win"),
        ("REV_FLOOR", "VOL_FLOOR"),
        ("rev_floor", "vol_floor"),
        ('FAMILY = "quote-arrival-rate-htf"', 'FAMILY = "trade-arrival-intensity-htf"'),
        (
            "thick_edge_quote_arrival_rate_htf_2026_12_10",
            "thick_edge_trade_arrival_intensity_htf_2026_12_10",
        ),
        ("quote_arrival_rate_htf", "trade_arrival_intensity_htf"),
        ("quote-arrival-rate-htf", "trade-arrival-intensity-htf"),
        ("quote-arrival-rate", "trade-arrival-intensity"),
        ("QUOTE_ARRIVAL_RATE", "TRADE_ARRIVAL_INTENSITY"),
        ("QARHTF", "TAIHTF"),
        ("THICK_EDGE_QARHTF", "THICK_EDGE_TAIHTF"),
        ("THICK_EDGE_QAR", "THICK_EDGE_TAI"),
        ("H-QAR-", "H-TAI-"),
        ("is_qar_passer", "is_tai_passer"),
        ('f"qar-{passer', 'f"tai-{passer'),
        ("QarFade/With/Both", "TaiFade/With/Both"),
        (
            "quote_arrival_rate_climax_then_fade",
            "trade_arrival_intensity_climax_then_fade",
        ),
        (
            "pure mid-revision count arrival rate",
            "pure trade-event count arrival rate",
        ),
        (
            "session_order_token_ortho_base_plus_qar_admitted",
            "session_order_token_ortho_base_plus_tai_admitted",
        ),
        ("admitted quote-arrival-rate", "admitted trade-arrival-intensity"),
        ('NEXT_FAMILY = "quote-duration-htf"', 'NEXT_FAMILY = "volume-arrival-intensity-htf"'),
        ("UPSTREAM_TQR", "UPSTREAM_TSK"),
        (
            '    / "thick_edge_trade_quote_ratio_htf_2026_12_10"',
            '    / "thick_edge_trade_size_kurtosis_htf_2026_12_10"',
        ),
        (
            "quote-arrival-rate fade often clusters",
            "trade-arrival-intensity fade often clusters",
        ),
        ("MODE_NAMES", "MODE_NAMES"),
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
    extra_flags = [
        ("not_trade_quote_ratio", True),
        ("not_quote_arrival_rate", True),
        ("not_quote_duration", True),
        ("not_trade_duration", True),
        ("not_trade_size", True),
        ("not_trade_size_dispersion", True),
        ("not_trade_size_skew", True),
        ("not_trade_size_kurtosis", True),
        ("not_large_trade_share_family", True),
    ]
    for flag, _ in extra_flags:
        key = f'"{flag}": True,'
        if key not in text:
            needle = '"not_trade_quote_ratio": True,'
            if needle in text and flag != "not_trade_quote_ratio":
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

    # hypothesis text polish
    text = text.replace(
        "≠ ITS short/long π gap",
        "≠ TSK kurt; ≠ TSS|skew|; ≠ TSD CV; ≠ TS mean; ≠ TD wait; ≠ QAR rev-count; ≠ ITS short/long π gap",
    )

    DST_V1.write_text(text, encoding="utf-8")
    DST_RUNNER.write_text(
        '''"""CLI: trade-arrival-intensity HTF (trade-event count rate + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_arrival_intensity_htf_v1 import main  # noqa: E402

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
