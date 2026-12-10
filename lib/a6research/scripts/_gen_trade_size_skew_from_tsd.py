"""One-shot: trade_size_dispersion_htf_* -> trade_size_skew_htf_* (|skew(V|event)|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_size_dispersion_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_size_dispersion_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_size_skew_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_size_skew_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_size_skew_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-skew HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-size-dispersion-htf — CV = std(V|event)/mean(V|event)
    (here = |skew(V|event)|; alternating thin/fat → CV high、|skew|≈0).
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share —
    large-print *share* family (thresholded share ≠ skew).
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused (those = *return* moments;
    this = trade-*size* distribution skew).
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION — exhausted; this is trade-size *skew* layer.

Mechanism (frozen before any cell result) — trade-size absolute skewness:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling |skew| over TSS_WIN (a priori = 24) on trade-event bars:
      g1 = m3 / s^3; m3=mean((V−μ)^3); s=std(V, ddof=0); TSS_i = |g1|
      need ≥3 events and s>EPS; else NaN. Warm → NaN.
    High |skew| = asymmetric size mix (rare fat or rare thin);
    ≠ TSD CV (symmetric two-point → CV high、|skew|≈0);
    ≠ TS level mean; ≠ LTS/SLTS/LTCS/SLTCS thresholded share; ≠ TD wait.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when TSS[j] ≥ CLIMAX_MULT · mean(TSS[j−LOOK+1 … j]) and TSS[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-|skew| climax.
  - Fade: within FADE_MAX, TSS[i] ≤ FADE_FRAC · climax_TSS
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TssFade → −d; TssWith → +d; TssBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-size-skew-htf

Upstream: trade-size-dispersion (TSD/CV) 0/24 FAMILY_EXHAUSTED;  # noqa: kept literal
quote-timing + trade-wait + size-mean + large-trade-share family
(LTS/SLTS/LTCS/SLTCS) + size-dispersion exhausted; claimable
session_order maintains ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: trade-size *skew* |g1|=|m3/s^3| of V|event on trade-event
bars in W; climax on |skew| then fade -> TssFade/With/Both.
Not TSD CV; not TS mean; not LTS/SLTS/LTCS/SLTCS share; not TD wait;
not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL;
not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI;
not HIGHER_MOMENT_JUMP (return moments ≠ size skew).

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-size-"
    "skew (quote-timing + trade-wait + size-mean + large-share family + "
    "size-dispersion/CV + size-skew done): trade-size-kurtosis-htf — "
    "excess kurtosis of V|event "
    "(!= TSS |skew|; != TSD CV; != TS mean; != LTS/SLTS/LTCS/SLTCS share; "
    "!= TD wait; != QD/QAR/TQR/QRI; != ITS/ICX/IAS/PTIS/TID; != Kyle; "
    "!= RHL; != DR; != QS; != PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-size-skew "
            "(TSS=|skew(V|event)|=|m3/s^3| on trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TssFade/With/Both); "
            "!= TSD CV=std/mean; "
            "!= TS conditional mean V|event; "
            "!= LTS unsigned volume share; != SLTS signed volume net; "
            "!= LTCS unsigned count share; != SLTCS signed count net; "
            "!= TD mean inter-trade wait; "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W count rate; "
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
def trade_size_skew_series(
    bars: np.ndarray,
    win: int = TSS_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal trade-size *absolute skewness* |g1| = |m3 / s^3| of V|event.

    Returns
    -------
    skew_abs : |Fisher skewness| on trade-event bars in window; warm / <3 → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("tss win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    skew_abs = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        n_ev = int(np.sum(mask))
        if n_ev < 3:
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        mu = float(np.mean(vv))
        if not np.isfinite(mu):
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        centered = vv - mu
        m2 = float(np.mean(centered * centered))
        if not np.isfinite(m2):
            skew_abs[i] = np.nan
            shock_signs[i] = 0
            continue
        # Degenerate (uniform sizes) → |skew| = 0 by definition (≠ NaN).
        if m2 <= EPS:
            skew_abs[i] = 0.0
        else:
            m3 = float(np.mean(centered * centered * centered))
            if not np.isfinite(m3):
                skew_abs[i] = np.nan
                shock_signs[i] = 0
                continue
            s = float(np.sqrt(m2))
            g1 = m3 / (s * s * s)
            if not np.isfinite(g1):
                skew_abs[i] = np.nan
                shock_signs[i] = 0
                continue
            skew_abs[i] = abs(g1)
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return skew_abs, shock_signs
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
        ('MODE_NAMES = ("TsdFade", "TsdWith", "TsdBoth")',
         'MODE_NAMES = ("TssFade", "TssWith", "TssBoth")'),
        ("# Trade-size dispersion (CV) window / volume event floor.",
         "# Trade-size absolute skewness window / volume event floor."),
        ("TSD_WIN = 24", "TSS_WIN = 24"),
        ("trade_size_dispersion_htf", "trade_size_skew_htf"),
        ("trade_size_dispersion_series", "trade_size_skew_series"),
        ("assert_trade_size_dispersion_htf_geometry", "assert_trade_size_skew_htf_geometry"),
        ("register_trade_size_dispersion_htf_runners", "register_trade_size_skew_htf_runners"),
        ("strat_trade_size_dispersion_htf", "strat_trade_size_skew_htf"),
        ("is_tsd_climax", "is_tss_climax"),
        ("find_tsd_fade", "find_tss_fade"),
        ("tsd_side", "tss_side"),
        ('"TsdWith"', '"TssWith"'),
        ('"TsdFade"', '"TssFade"'),
        ('"TsdBoth"', '"TssBoth"'),
        ("TsdFade", "TssFade"),
        ("TsdWith", "TssWith"),
        ("TsdBoth", "TssBoth"),
        ("tsd win", "tss win"),
        ("TSD_WIN", "TSS_WIN"),
        ("tsd_win", "tss_win"),
        ('"TRADE_SIZE_DISPERSION_HTF"', '"TRADE_SIZE_SKEW_HTF"'),
        ('"trade_size_dispersion_htf"', '"trade_size_skew_htf"'),
        ('"TSD_WIN"', '"TSS_WIN"'),
        ("expected tsd fade", "expected tss fade"),
        ("tsd climax", "tss climax"),
        ("tsd fade", "tss fade"),
        ("high-dispersion regime", "high-|skew| regime"),
        ("Causal trade-size *dispersion* CV = std(V|event) / mean(V|event).",
         "Causal trade-size *absolute skewness* |g1| = |m3 / s^3| of V|event."),
        (
            "cv : coefficient of variation on trade-event bars in window; warm / <2 → NaN\n"
            "    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)",
            "skew_abs : |Fisher skewness| on trade-event bars in window; warm / <3 → NaN\n"
            "    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)",
        ),
        ("uniform-small TSD", "uniform-small TSS"),
        ("fat-uniform TSD", "fat-uniform TSS"),
        ("TSD before", "TSS before"),
        ("TSD path", "TSS path"),
        ("TSD must", "TSS must"),
        ("TSD CV", "TSS |skew|"),
        ("TSD≈", "TSS≈"),
        ("TSD≫", "TSS≫"),
        ("TSD ", "TSS "),
        (" TSD", " TSS"),
        ("(TSD)", "(TSS)"),
        ("reason=\"TRADE_SIZE_DISPERSION_HTF\"", 'reason="TRADE_SIZE_SKEW_HTF"'),
        ('reason="TRADE_SIZE_DISPERSION_HTF"', 'reason="TRADE_SIZE_SKEW_HTF"'),
    ]
    text = _replace_pairs(text, pairs)

    # Replace series function body with |skew| formula.
    start = text.find("def trade_size_skew_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Patch geometry asserts for skew semantics + ≠ TSD / ≠ TS / ≠ LTS family.
    m_core0 = text.find("    cv_small, signs_small = trade_size_skew_series(")
    if m_core0 < 0:
        m_core0 = text.find("    skew_abs_small, signs_small = trade_size_skew_series(")
    if m_core0 < 0:
        # after rename may still say cv_ from incomplete replace of var names in geom
        m_core0 = text.find("    cv_small, signs_small = trade_size_skew_series(")
    m_core1 = text.find("    # ≠ TD waiting time.", m_core0 if m_core0 >= 0 else 0)
    if m_core0 < 0 or m_core1 < 0:
        raise SystemExit("geometry core markers missing after rename")
    new_geom_core = '''    sk_small, signs_small = trade_size_skew_series(
        bars_small, win=TSS_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSS_WIN + 2
    if np.any(np.isfinite(sk_small[:warm])):
        raise RuntimeError("TSS before warm must be NaN")
    small_m = float(np.nanmean(sk_small[warm:]))
    if not (np.isfinite(small_m) and small_m < 1e-9):
        raise RuntimeError(f"uniform-small TSS |skew| must be ~0 got {small_m}")

    # Fat *uniform* prints: volume 8000 every bar → |skew| still ≈ 0 (≠ TS level).
    bars_fat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_fat["time"][i] = i
        bars_fat["open"][i] = m
        bars_fat["high"][i] = m + half
        bars_fat["low"][i] = m - half
        bars_fat["close"][i] = m + 0.02
        bars_fat["tick_volume"][i] = 8000.0
    sk_fat, _ = trade_size_skew_series(bars_fat, win=TSS_WIN, vol_floor=VOL_FLOOR)
    fat_m = float(np.nanmean(sk_fat[warm:]))
    if not (np.isfinite(fat_m) and fat_m < 1e-9):
        raise RuntimeError(
            f"fat-uniform TSS |skew| must stay ~0 (≠ TS level) got {fat_m}"
        )

    # Alternating thin/fat → |skew|≈0 (symmetric two-point) but TSD CV high.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + 0.02
        bars_alt["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    sk_alt, _ = trade_size_skew_series(bars_alt, win=TSS_WIN, vol_floor=VOL_FLOOR)
    alt_m = float(np.nanmean(sk_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < 0.15):
        raise RuntimeError(
            f"alternating sizes must yield near-zero TSS |skew| got {alt_m}"
        )

    # Right-skew: mostly thin with rare fat → high |skew| (climax fuel).
    bars_rskew = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_rskew["time"][i] = i
        bars_rskew["open"][i] = m
        bars_rskew["high"][i] = m + half
        bars_rskew["low"][i] = m - half
        bars_rskew["close"][i] = m + 0.02
        bars_rskew["tick_volume"][i] = 5000.0 if (i % 8) == 0 else 50.0
    sk_rs, _ = trade_size_skew_series(bars_rskew, win=TSS_WIN, vol_floor=VOL_FLOOR)
    rs_m = float(np.nanmean(sk_rs[warm:]))
    if not (np.isfinite(rs_m) and rs_m > 1.0):
        raise RuntimeError(f"right-skew sizes must yield high TSS |skew| got {rs_m}")

    # ≠ TSD CV: alternating path — CV high、|skew|≈0.
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series as _tsd_series,
    )

    tsd_alt, _ = _tsd_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    tsd_am = float(np.nanmean(tsd_alt[warm:]))
    if not (np.isfinite(tsd_am) and tsd_am > 0.5):
        raise RuntimeError(f"TSD CV on alternating must stay high got {tsd_am}")
    if abs(tsd_am - alt_m) < 0.3:
        raise RuntimeError(
            f"TSS |skew| must not collapse to TSD CV got skew={alt_m} cv={tsd_am}"
        )
    if np.allclose(
        np.nan_to_num(sk_alt[warm:], nan=0.0),
        np.nan_to_num(tsd_alt[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TSD CV path")

    # ≠ TS mean: right-skew path — TS≈ level, |skew| scale-free.
    from a6research.trade_size_htf_strats_v1 import trade_size_series as _ts_series

    ts_rs, _ = _ts_series(bars_rskew, win=24, vol_floor=VOL_FLOOR)
    ts_rm = float(np.nanmean(ts_rs[warm:]))
    if abs(ts_rm - rs_m) < 1.0:
        raise RuntimeError(
            f"TSS |skew| must not collapse to TS mean got skew={rs_m} ts={ts_rm}"
        )
    if np.allclose(
        np.nan_to_num(sk_rs[warm:], nan=0.0),
        np.nan_to_num(ts_rs[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TS mean path")

    lo = warm
    ts_v = np.nan_to_num(sk_small[lo:], nan=0.0)

'''
    text = text[:m_core0] + new_geom_core + text[m_core1:]

    # Fix TD decouple block to reuse right-skew path (high |skew|; TD≈1).
    m_td0 = text.find("    # ≠ TD waiting time.")
    m_td1 = text.find("    # Sparse large vs dense small:", m_td0)
    if m_td0 < 0 or m_td1 < 0:
        raise SystemExit("TD decouple markers missing")
    new_td = '''    # ≠ TD waiting time. Reuse right-skew path (high |skew|; TD≈1).
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    bars_decouple = bars_rskew
    ts_d = sk_rs
    td_d, _ = trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    if np.allclose(ts_dv, td_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSS path must not be identical to TD wait path")
    if float(np.max(np.abs(ts_dv - td_dv))) < 1e-5:
        raise RuntimeError("TSS must diverge from TD by >=1e-5 on decoupled synthetic")

'''
    text = text[:m_td0] + new_td + text[m_td1:]

    # Fix remaining cv_* / bars_alt references in sparse/mix/LTS blocks that
    # still call trade_size_skew_series but may use old var names from TSD geom.
    # Sparse/dense and mix blocks still use trade_size_skew_series after rename;
    # ensure local vars sk_* where cv_* lingered.
    text = text.replace(
        "    ts_s, _ = trade_size_skew_series(bars_sparse, win=TSS_WIN, vol_floor=VOL_FLOOR)\n"
        "    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)\n"
        "    ts_sv = np.nan_to_num(ts_s[lo:], nan=0.0)\n",
        "    sk_s, _ = trade_size_skew_series(bars_sparse, win=TSS_WIN, vol_floor=VOL_FLOOR)\n"
        "    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)\n"
        "    ts_sv = np.nan_to_num(sk_s[lo:], nan=0.0)\n",
    )
    text = text.replace(
        "    ts_m, _ = trade_size_skew_series(bars_mix, win=TSS_WIN, vol_floor=VOL_FLOOR)\n",
        "    sk_m, _ = trade_size_skew_series(bars_mix, win=TSS_WIN, vol_floor=VOL_FLOOR)\n",
    )
    text = text.replace(
        "    ts_mv = np.nan_to_num(ts_m[lo:], nan=0.0)\n",
        "    ts_mv = np.nan_to_num(sk_m[lo:], nan=0.0)\n",
    )

    # Replace LTS/SLTCS asserts to use right-skew path + add ≠ TSD assert already done.
    lts_assert = '''
    # ≠ LTS large-trade volume share (thresholded share ≠ |skew|)
    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_a, _ = large_trade_share_series(bars_rskew, win=24, vol_floor=VOL_FLOOR, large_k=1.5)
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(lts_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to LTS share path")

    # ≠ SLTCS signed count net share
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs_a, _ = signed_large_trade_count_share_series(
        bars_rskew, win=24, vol_floor=VOL_FLOOR, large_k=1.5
    )
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(sltcs_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to SLTCS count-share path")

    # ≠ TSD again on right-skew path (both elevated but not identical)
    tsd_rs, _ = _tsd_series(bars_rskew, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(
        np.nan_to_num(sk_rs[lo:], nan=0.0),
        np.nan_to_num(tsd_rs[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSS path must not be identical to TSD CV on right-skew")

'''
    # Remove old LTS block if present (from TSD source using bars_alt/cv_alt)
    old_lts_start = text.find("    # ≠ LTS large-trade volume share")
    if old_lts_start >= 0:
        old_lts_end = text.find("    # silence unused\n", old_lts_start)
        if old_lts_end < 0:
            raise SystemExit("silence unused missing after LTS block")
        text = text[:old_lts_start] + lts_assert + text[old_lts_end:]
    elif "TSS path must not be identical to LTS share path" not in text:
        text = text.replace(
            "    # silence unused\n    _ = signs_small\n",
            lts_assert + "    # silence unused\n    _ = signs_small\n",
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
            "from a6research.trade_size_dispersion_htf_strats_v1 import",
            "from a6research.trade_size_skew_htf_strats_v1 import",
        ),
        (
            "session_order_token_ortho_base_plus_tsd_admitted",
            "session_order_token_ortho_base_plus_tss_admitted",
        ),
        (
            "trade_size_dispersion_climax_then_fade",
            "trade_size_skew_climax_then_fade",
        ),
        ("admitted trade-size-dispersion", "admitted trade-size-skew"),
        (
            "trade-size-dispersion fade often clusters",
            "trade-size-skew fade often clusters",
        ),
        ("trade-size dispersion CV", "trade-size absolute skewness"),
        ("TsdFade/With/Both", "TssFade/With/Both"),
        ("is_tsd_passer", "is_tss_passer"),
        ('f"tsd-{passer', 'f"tss-{passer'),
        ("H-TSD-", "H-TSS-"),
        ("THICK_EDGE_TSDHTF", "THICK_EDGE_TSSHTF"),
        ("TSDHTF", "TSSHTF"),
        (
            'NEXT_FAMILY = "trade-size-skew-htf"',
            'NEXT_FAMILY = "trade-size-kurtosis-htf"',
        ),
        (
            'FAMILY = "trade-size-dispersion-htf"',
            'FAMILY = "trade-size-skew-htf"',
        ),
        (
            "thick_edge_trade_size_dispersion_htf_2026_12_10",
            "thick_edge_trade_size_skew_htf_2026_12_10",
        ),
        ("TSD_WIN", "TSS_WIN"),
        ("tsd_win", "tss_win"),
        ("TsdFade", "TssFade"),
        ("TsdWith", "TssWith"),
        ("TsdBoth", "TssBoth"),
        ("UPSTREAM_SLTCS", "UPSTREAM_TSD"),
        (
            '    / "thick_edge_signed_large_trade_count_share_htf_2026_12_10"',
            '    / "thick_edge_trade_size_dispersion_htf_2026_12_10"',
        ),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    # Remaining module / family renames (avoid double-skew).
    text = re.sub(
        r"(?<!skew_)trade_size_dispersion_htf",
        "trade_size_skew_htf",
        text,
    )
    text = re.sub(
        r"(?<!skew-)trade-size-dispersion-htf",
        "trade-size-skew-htf",
        text,
    )
    text = text.replace("TRADE_SIZE_SKEW_SKEW", "TRADE_SIZE_SKEW")
    text = re.sub(
        r"(?<!SKEW_)(?<!SIZE_)TRADE_SIZE_DISPERSION(?!_SKEW)",
        "TRADE_SIZE_SKEW",
        text,
    )
    text = text.replace(
        "trade-size-skew-skew",
        "trade-size-skew",
    )
    # Fix leftover dispersion tokens in comments / pause honors
    text = text.replace("trade-size-dispersion", "trade-size-skew")
    # But restore upstream TSD evidence path if mangled
    text = text.replace(
        "thick_edge_trade_size_skew_htf_2026_12_10",
        "thick_edge_trade_size_skew_htf_2026_12_10",
    )
    # UPSTREAM_TSD path must stay pointing at dispersion evidence
    text = text.replace(
        '    / "thick_edge_trade_size_skew_htf_2026_12_10"\n)\nUPSTREAM_AR',
        '    / "thick_edge_trade_size_dispersion_htf_2026_12_10"\n)\nUPSTREAM_AR',
    )
    # OUT_DIR must be skew
    if 'OUT_DIR = (\n    REPO_ROOT / "research" / "evidence" / "thick_edge_trade_size_dispersion' in text:
        text = text.replace(
            "thick_edge_trade_size_dispersion_htf_2026_12_10",
            "thick_edge_trade_size_skew_htf_2026_12_10",
        )
        # undo UPSTREAM if both replaced
        text = text.replace(
            'UPSTREAM_TSD = (\n    REPO_ROOT\n    / "research"\n    / "evidence"\n'
            '    / "thick_edge_trade_size_skew_htf_2026_12_10"\n)',
            'UPSTREAM_TSD = (\n    REPO_ROOT\n    / "research"\n    / "evidence"\n'
            '    / "thick_edge_trade_size_dispersion_htf_2026_12_10"\n)',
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

    # Honor exhausted prior layers including TSD.
    needle = '"not_trade_duration": True,'
    flag = (
        '"not_trade_duration": True,\n'
        '            "not_trade_size": True,\n'
        '            "not_large_trade_share": True,\n'
        '            "not_signed_large_trade_share": True,\n'
        '            "not_large_trade_count_share": True,\n'
        '            "not_signed_large_trade_count_share": True,\n'
        '            "not_trade_size_dispersion": True,\n'
        '            "trade_size_pause_honored": True,\n'
        '            "large_trade_share_family_exhausted_honored": True,\n'
        '            "trade_size_dispersion_pause_honored": True,'
    )
    if '"not_trade_size_dispersion"' not in text:
        text = text.replace(needle, flag, 1)
        if text.count('"not_trade_duration": True,') > 1 and text.count(
            '"not_trade_size_dispersion"'
        ) < 2:
            text = text.replace(needle, flag, 1)

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-size-skew HTF (|skew(V|event)| + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_size_skew_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    main()
    raise SystemExit(0)
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


def main() -> None:
    gen_strats()
    gen_v1()
    gen_runner()
    t = DST_STRATS.read_text(encoding="utf-8")
    v = DST_V1.read_text(encoding="utf-8")
    for must in (
        "trade_size_skew_series",
        "TSS_WIN",
        "TssFade",
        "|m3 / s^3|",
        "assert_trade_size_skew_htf_geometry",
        "uniform-small TSS |skew| must be ~0",
        "TSS path must not be identical to TSD CV path",
        "TSS path must not be identical to TS mean path",
        "TSS path must not be identical to LTS share path",
    ):
        print(("ok" if must in t else "MISSING"), "strats", must)
    for must in (
        'FAMILY = "trade-size-skew-htf"',
        'NEXT_FAMILY = "trade-size-kurtosis-htf"',
        "thick_edge_trade_size_skew_htf_2026_12_10",
        "UPSTREAM_TSD",
        "TssFade/With/Both",
        "trade-size-skew",
        "thick_edge_trade_size_dispersion_htf_2026_12_10",
    ):
        print(("ok" if must in v else "MISSING"), "v1", must)
    for bad in (
        "TRADE_SIZE_SKEW_SKEW",
        "trade-size-skew-skew",
        "TSSSD_WIN",
        "assert_trade_size_skew_skew",
        "TsstssFade",
        "TsdFade",
        "TSD_WIN",
        "trade_size_dispersion_series",
    ):
        print(("BAD" if bad in t or (bad in v and bad not in (
            "thick_edge_trade_size_dispersion_htf_2026_12_10",
        )) else "clean"), bad)


if __name__ == "__main__":
    main()
