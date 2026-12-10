"""One-shot: trade_size_skew_htf_* -> trade_size_kurtosis_htf_* (excess kurtosis(V|event))."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_size_skew_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_size_skew_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_size_kurtosis_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_size_kurtosis_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_size_kurtosis_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-kurtosis HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-size-skew-htf — |skew| = |m3/s^3|
    (here = excess kurtosis g2 = m4/s^4 − 3; leptokurtic rare fat tails).
  - ≠ trade-size-dispersion-htf — CV = std(V|event)/mean(V|event).
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share —
    large-print *share* family (thresholded share ≠ kurtosis).
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused (those = *return* moments;
    this = trade-*size* distribution excess kurtosis).
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW — exhausted; this is trade-size
    *kurtosis* layer.

Mechanism (frozen before any cell result) — trade-size excess kurtosis:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling excess kurtosis over TSK_WIN (a priori = 24) on trade-event bars:
      g2 = m4 / s^4 − 3; m4=mean((V−μ)^4); s=std(V, ddof=0); TSK_i = g2
      need ≥4 events and s>EPS; else NaN. Warm → NaN. Degenerate → 0.
    High g2 = leptokurtic size mix (rare extreme prints);
    ≠ TSS |skew| (right-skew alone ≠ heavy tails);
    ≠ TSD CV; ≠ TS level mean; ≠ LTS/SLTS/LTCS/SLTCS share; ≠ TD wait.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when TSK[j] ≥ CLIMAX_MULT · mean(TSK[j−LOOK+1 … j]) and TSK[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-kurtosis climax.
  - Fade: within FADE_MAX, TSK[i] ≤ FADE_FRAC · climax_TSK
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TskFade → −d; TskWith → +d; TskBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-size-kurtosis-htf

Upstream: trade-size-skew (TSS/|skew|) 0/24 FAMILY_EXHAUSTED;
quote-timing + trade-wait + size-mean + large-trade-share family
(LTS/SLTS/LTCS/SLTCS) + size-dispersion + size-skew exhausted; claimable
session_order maintains ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: trade-size *excess kurtosis* g2=m4/s^4-3 of V|event on
trade-event bars in W; climax on kurtosis then fade -> TskFade/With/Both.
Not TSS |skew|; not TSD CV; not TS mean; not LTS/SLTS/LTCS/SLTCS share;
not TD wait; not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not Kyle;
not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI;
not HIGHER_MOMENT_JUMP (return moments ≠ size kurtosis).

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-size-"
    "kurtosis (quote-timing + trade-wait + size-mean + large-share family + "
    "size-dispersion/CV + size-skew + size-kurtosis done): "
    "trade-arrival-intensity-htf — "
    "trade-event count rate sum(trade_flag)/W "
    "(!= TSK excess kurtosis; != TSS |skew|; != TSD CV; != TS mean; "
    "!= LTS/SLTS/LTCS/SLTCS share; != TD wait; != QD/QAR/TQR/QRI; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-size-kurtosis "
            "(TSK=excess kurtosis(V|event)=m4/s^4-3 on trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TskFade/With/Both); "
            "!= TSS |skew|=|m3/s^3|; "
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
def trade_size_kurtosis_series(
    bars: np.ndarray,
    win: int = TSK_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal trade-size *excess kurtosis* g2 = m4 / s^4 − 3 of V|event.

    Returns
    -------
    kurt_ex : Fisher excess kurtosis on trade-event bars in window; warm / <4 → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 5:
        raise ValueError("tsk win must be >= 5")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    kurt_ex = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        n_ev = int(np.sum(mask))
        if n_ev < 4:
            kurt_ex[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        mu = float(np.mean(vv))
        if not np.isfinite(mu):
            kurt_ex[i] = np.nan
            shock_signs[i] = 0
            continue
        centered = vv - mu
        m2 = float(np.mean(centered * centered))
        if not np.isfinite(m2):
            kurt_ex[i] = np.nan
            shock_signs[i] = 0
            continue
        # Degenerate (uniform sizes) → excess kurtosis = 0 by definition (≠ NaN).
        if m2 <= EPS:
            kurt_ex[i] = 0.0
        else:
            m4 = float(np.mean(centered * centered * centered * centered))
            if not np.isfinite(m4):
                kurt_ex[i] = np.nan
                shock_signs[i] = 0
                continue
            s2 = m2
            g2 = m4 / (s2 * s2) - 3.0
            if not np.isfinite(g2):
                kurt_ex[i] = np.nan
                shock_signs[i] = 0
                continue
            kurt_ex[i] = g2
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return kurt_ex, shock_signs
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
        ('MODE_NAMES = ("TssFade", "TssWith", "TssBoth")',
         'MODE_NAMES = ("TskFade", "TskWith", "TskBoth")'),
        ("# Trade-size absolute skewness window / volume event floor.",
         "# Trade-size excess kurtosis window / volume event floor."),
        ("TSS_WIN = 24", "TSK_WIN = 24"),
        ("trade_size_skew_htf", "trade_size_kurtosis_htf"),
        ("trade_size_skew_series", "trade_size_kurtosis_series"),
        ("assert_trade_size_skew_htf_geometry", "assert_trade_size_kurtosis_htf_geometry"),
        ("register_trade_size_skew_htf_runners", "register_trade_size_kurtosis_htf_runners"),
        ("strat_trade_size_skew_htf", "strat_trade_size_kurtosis_htf"),
        ("is_tss_climax", "is_tsk_climax"),
        ("find_tss_fade", "find_tsk_fade"),
        ("tss_side", "tsk_side"),
        ('"TssWith"', '"TskWith"'),
        ('"TssFade"', '"TskFade"'),
        ('"TssBoth"', '"TskBoth"'),
        ("TssFade", "TskFade"),
        ("TssWith", "TskWith"),
        ("TssBoth", "TskBoth"),
        ("tss win", "tsk win"),
        ("TSS_WIN", "TSK_WIN"),
        ("tss_win", "tsk_win"),
        ('"TRADE_SIZE_SKEW_HTF"', '"TRADE_SIZE_KURTOSIS_HTF"'),
        ('"trade_size_skew_htf"', '"trade_size_kurtosis_htf"'),
        ('"TSS_WIN"', '"TSK_WIN"'),
        ("expected tss fade", "expected tsk fade"),
        ("tss climax", "tsk climax"),
        ("tss fade", "tsk fade"),
        ("high-|skew| regime", "high-kurtosis regime"),
        ("reason=\"TRADE_SIZE_SKEW_HTF\"", 'reason="TRADE_SIZE_KURTOSIS_HTF"'),
        ('reason="TRADE_SIZE_SKEW_HTF"', 'reason="TRADE_SIZE_KURTOSIS_HTF"'),
    ]
    text = _replace_pairs(text, pairs)

    # Replace series function body with excess kurtosis formula.
    start = text.find("def trade_size_kurtosis_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Patch geometry asserts for kurtosis semantics.
    m_core0 = text.find("    sk_small, signs_small = trade_size_kurtosis_series(")
    if m_core0 < 0:
        m_core0 = text.find("    skew_abs_small, signs_small = trade_size_kurtosis_series(")
    if m_core0 < 0:
        raise SystemExit("geometry core start missing after rename")
    m_core1 = text.find("    # ≠ TD waiting time.", m_core0)
    if m_core1 < 0:
        raise SystemExit("geometry core end marker missing")

    new_geom_core = '''    ku_small, signs_small = trade_size_kurtosis_series(
        bars_small, win=TSK_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSK_WIN + 2
    if np.any(np.isfinite(ku_small[:warm])):
        raise RuntimeError("TSK before warm must be NaN")
    small_m = float(np.nanmean(ku_small[warm:]))
    if not (np.isfinite(small_m) and abs(small_m) < 1e-9):
        raise RuntimeError(f"uniform-small TSK excess kurt must be ~0 got {small_m}")

    # Fat *uniform* prints: volume 8000 every bar → excess kurt still ≈ 0 (≠ TS level).
    bars_fat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_fat["time"][i] = i
        bars_fat["open"][i] = m
        bars_fat["high"][i] = m + half
        bars_fat["low"][i] = m - half
        bars_fat["close"][i] = m + 0.02
        bars_fat["tick_volume"][i] = 8000.0
    ku_fat, _ = trade_size_kurtosis_series(bars_fat, win=TSK_WIN, vol_floor=VOL_FLOOR)
    fat_m = float(np.nanmean(ku_fat[warm:]))
    if not (np.isfinite(fat_m) and abs(fat_m) < 1e-9):
        raise RuntimeError(
            f"fat-uniform TSK excess kurt must stay ~0 (≠ TS level) got {fat_m}"
        )

    # Alternating thin/fat (symmetric two-point) → excess kurt negative (platykurtic).
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + 0.02
        bars_alt["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    ku_alt, _ = trade_size_kurtosis_series(bars_alt, win=TSK_WIN, vol_floor=VOL_FLOOR)
    alt_m = float(np.nanmean(ku_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < -0.5):
        raise RuntimeError(
            f"alternating sizes must yield negative TSK excess kurt got {alt_m}"
        )

    # Leptokurtic: mostly thin with rare extreme fat → high positive excess kurtosis.
    bars_lept = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lept["time"][i] = i
        bars_lept["open"][i] = m
        bars_lept["high"][i] = m + half
        bars_lept["low"][i] = m - half
        bars_lept["close"][i] = m + 0.02
        bars_lept["tick_volume"][i] = 20000.0 if (i % 12) == 0 else 50.0
    ku_lep, _ = trade_size_kurtosis_series(bars_lept, win=TSK_WIN, vol_floor=VOL_FLOOR)
    lep_m = float(np.nanmean(ku_lep[warm:]))
    if not (np.isfinite(lep_m) and lep_m > 2.0):
        raise RuntimeError(f"leptokurtic sizes must yield high TSK excess kurt got {lep_m}")

    # ≠ TSS |skew|: leptokurtic path — both elevated but not identical.
    from a6research.trade_size_skew_htf_strats_v1 import (
        trade_size_skew_series as _tss_series,
    )

    tss_lep, _ = _tss_series(bars_lept, win=24, vol_floor=VOL_FLOOR)
    tss_lm = float(np.nanmean(tss_lep[warm:]))
    if abs(tss_lm - lep_m) < 0.5:
        raise RuntimeError(
            f"TSK excess kurt must not collapse to TSS |skew| got kurt={lep_m} skew={tss_lm}"
        )
    if np.allclose(
        np.nan_to_num(ku_lep[warm:], nan=0.0),
        np.nan_to_num(tss_lep[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to TSS |skew| path")

    # ≠ TSD CV: alternating path — CV high、kurt negative.
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series as _tsd_series,
    )

    tsd_alt, _ = _tsd_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    tsd_am = float(np.nanmean(tsd_alt[warm:]))
    if not (np.isfinite(tsd_am) and tsd_am > 0.5):
        raise RuntimeError(f"TSD CV on alternating must stay high got {tsd_am}")
    if np.allclose(
        np.nan_to_num(ku_alt[warm:], nan=0.0),
        np.nan_to_num(tsd_alt[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to TSD CV path")

    # ≠ TS mean: leptokurtic path — TS≈ level, kurtosis scale-free.
    from a6research.trade_size_htf_strats_v1 import trade_size_series as _ts_series

    ts_lep, _ = _ts_series(bars_lept, win=24, vol_floor=VOL_FLOOR)
    ts_lm = float(np.nanmean(ts_lep[warm:]))
    if abs(ts_lm - lep_m) < 1.0:
        raise RuntimeError(
            f"TSK excess kurt must not collapse to TS mean got kurt={lep_m} ts={ts_lm}"
        )
    if np.allclose(
        np.nan_to_num(ku_lep[warm:], nan=0.0),
        np.nan_to_num(ts_lep[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to TS mean path")

    lo = warm
    ts_v = np.nan_to_num(ku_small[lo:], nan=0.0)

'''
    text = text[:m_core0] + new_geom_core + text[m_core1:]

    # Fix TD decouple block to reuse leptokurtic path.
    m_td0 = text.find("    # ≠ TD waiting time.")
    m_td1 = text.find("    # Sparse large vs dense small:", m_td0)
    if m_td0 < 0 or m_td1 < 0:
        raise SystemExit("TD decouple markers missing")
    new_td = '''    # ≠ TD waiting time. Reuse leptokurtic path (high kurt; TD≈1).
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    bars_decouple = bars_lept
    ts_d = ku_lep
    td_d, _ = trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    if np.allclose(ts_dv, td_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSK path must not be identical to TD wait path")
    if float(np.max(np.abs(ts_dv - td_dv))) < 1e-5:
        raise RuntimeError("TSK must diverge from TD by >=1e-5 on decoupled synthetic")

'''
    text = text[:m_td0] + new_td + text[m_td1:]

    # Fix sparse/mix var names that may still say sk_ from prior patch leftovers.
    text = text.replace(
        "    sk_s, _ = trade_size_kurtosis_series(bars_sparse, win=TSK_WIN, vol_floor=VOL_FLOOR)\n"
        "    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)\n"
        "    ts_sv = np.nan_to_num(sk_s[lo:], nan=0.0)\n",
        "    ku_s, _ = trade_size_kurtosis_series(bars_sparse, win=TSK_WIN, vol_floor=VOL_FLOOR)\n"
        "    td_s, _ = trade_duration_series(bars_sparse, win=24, vol_floor=VOL_FLOOR)\n"
        "    ts_sv = np.nan_to_num(ku_s[lo:], nan=0.0)\n",
    )
    text = text.replace(
        "    sk_m, _ = trade_size_kurtosis_series(bars_mix, win=TSK_WIN, vol_floor=VOL_FLOOR)\n",
        "    ku_m, _ = trade_size_kurtosis_series(bars_mix, win=TSK_WIN, vol_floor=VOL_FLOOR)\n",
    )
    text = text.replace(
        "    ts_mv = np.nan_to_num(sk_m[lo:], nan=0.0)\n",
        "    ts_mv = np.nan_to_num(ku_m[lo:], nan=0.0)\n",
    )
    # Also handle if still named from skew source after incomplete replace
    text = text.replace(
        "    sk_s, _ = trade_size_kurtosis_series(bars_sparse",
        "    ku_s, _ = trade_size_kurtosis_series(bars_sparse",
    )
    text = text.replace(
        "    ts_sv = np.nan_to_num(sk_s[lo:], nan=0.0)\n",
        "    ts_sv = np.nan_to_num(ku_s[lo:], nan=0.0)\n",
    )

    lts_assert = '''
    # ≠ LTS large-trade volume share (thresholded share ≠ excess kurtosis)
    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_a, _ = large_trade_share_series(bars_lept, win=24, vol_floor=VOL_FLOOR, large_k=1.5)
    if np.allclose(
        np.nan_to_num(ku_lep[lo:], nan=0.0),
        np.nan_to_num(lts_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to LTS share path")

    # ≠ SLTCS signed count net share
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs_a, _ = signed_large_trade_count_share_series(
        bars_lept, win=24, vol_floor=VOL_FLOOR, large_k=1.5
    )
    if np.allclose(
        np.nan_to_num(ku_lep[lo:], nan=0.0),
        np.nan_to_num(sltcs_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to SLTCS count-share path")

    # ≠ TSD again on leptokurtic path (both elevated but not identical)
    tsd_lep, _ = _tsd_series(bars_lept, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(
        np.nan_to_num(ku_lep[lo:], nan=0.0),
        np.nan_to_num(tsd_lep[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to TSD CV on leptokurtic")

    # ≠ TSS again on leptokurtic (already checked mean collapse; path identity)
    if np.allclose(
        np.nan_to_num(ku_lep[lo:], nan=0.0),
        np.nan_to_num(tss_lep[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSK path must not be identical to TSS |skew| on leptokurtic")

'''
    old_lts_start = text.find("    # ≠ LTS large-trade volume share")
    if old_lts_start >= 0:
        old_lts_end = text.find("    # silence unused\n", old_lts_start)
        if old_lts_end < 0:
            raise SystemExit("silence unused missing after LTS block")
        text = text[:old_lts_start] + lts_assert + text[old_lts_end:]
    elif "TSK path must not be identical to LTS share path" not in text:
        text = text.replace(
            "    # silence unused\n    _ = signs_small\n",
            lts_assert + "    # silence unused\n    _ = signs_small\n",
        )

    # Clean leftover skew tokens in comments that confuse readers.
    text = text.replace("uniform-small TSS", "uniform-small TSK")
    text = text.replace("fat-uniform TSS", "fat-uniform TSK")
    text = text.replace("TSS before", "TSK before")
    text = text.replace("TSS path", "TSK path")
    text = text.replace("TSS must", "TSK must")
    # Don't replace TSS |skew| comparison strings that intentionally mention TSS.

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
            "from a6research.trade_size_skew_htf_strats_v1 import",
            "from a6research.trade_size_kurtosis_htf_strats_v1 import",
        ),
        (
            "session_order_token_ortho_base_plus_tss_admitted",
            "session_order_token_ortho_base_plus_tsk_admitted",
        ),
        (
            "trade_size_skew_climax_then_fade",
            "trade_size_kurtosis_climax_then_fade",
        ),
        ("admitted trade-size-skew", "admitted trade-size-kurtosis"),
        (
            "trade-size-skew fade often clusters",
            "trade-size-kurtosis fade often clusters",
        ),
        ("trade-size absolute skewness", "trade-size excess kurtosis"),
        ("TssFade/With/Both", "TskFade/With/Both"),
        ("is_tss_passer", "is_tsk_passer"),
        ('f"tss-{passer', 'f"tsk-{passer'),
        ("H-TSS-", "H-TSK-"),
        ("THICK_EDGE_TSSHTF", "THICK_EDGE_TSKHTF"),
        ("TSSHTF", "TSKHTF"),
        (
            'NEXT_FAMILY = "trade-size-kurtosis-htf"',
            'NEXT_FAMILY = "trade-arrival-intensity-htf"',
        ),
        (
            'FAMILY = "trade-size-skew-htf"',
            'FAMILY = "trade-size-kurtosis-htf"',
        ),
        (
            "thick_edge_trade_size_skew_htf_2026_12_10",
            "thick_edge_trade_size_kurtosis_htf_2026_12_10",
        ),
        ("TSS_WIN", "TSK_WIN"),
        ("tss_win", "tsk_win"),
        ("TssFade", "TskFade"),
        ("TssWith", "TskWith"),
        ("TssBoth", "TskBoth"),
        ("UPSTREAM_TSD", "UPSTREAM_TSS"),
        (
            '    / "thick_edge_trade_size_dispersion_htf_2026_12_10"',
            '    / "thick_edge_trade_size_skew_htf_2026_12_10"',
        ),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    text = re.sub(
        r"(?<!kurtosis_)trade_size_skew_htf",
        "trade_size_kurtosis_htf",
        text,
    )
    text = re.sub(
        r"(?<!kurtosis-)trade-size-skew-htf",
        "trade-size-kurtosis-htf",
        text,
    )
    text = text.replace("TRADE_SIZE_KURTOSIS_KURTOSIS", "TRADE_SIZE_KURTOSIS")
    text = re.sub(
        r"(?<!KURTOSIS_)(?<!SIZE_)TRADE_SIZE_SKEW(?!_KURTOSIS)",
        "TRADE_SIZE_KURTOSIS",
        text,
    )
    text = text.replace("trade-size-kurtosis-kurtosis", "trade-size-kurtosis")
    text = text.replace("trade-size-skew", "trade-size-kurtosis")

    # UPSTREAM_TSS path must stay pointing at skew evidence
    text = text.replace(
        'UPSTREAM_TSS = (\n    REPO_ROOT\n    / "research"\n    / "evidence"\n'
        '    / "thick_edge_trade_size_kurtosis_htf_2026_12_10"\n)',
        'UPSTREAM_TSS = (\n    REPO_ROOT\n    / "research"\n    / "evidence"\n'
        '    / "thick_edge_trade_size_skew_htf_2026_12_10"\n)',
    )
    # Also handle if OUT_DIR and UPSTREAM both got kurtosis name
    text = text.replace(
        '    / "thick_edge_trade_size_kurtosis_htf_2026_12_10"\n)\nUPSTREAM_AR',
        '    / "thick_edge_trade_size_skew_htf_2026_12_10"\n)\nUPSTREAM_AR',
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

    # Honor exhausted prior layers including TSS.
    needle = '"not_trade_size_dispersion": True,'
    flag = (
        '"not_trade_size_dispersion": True,\n'
        '            "not_trade_size_skew": True,\n'
        '            "trade_size_skew_pause_honored": True,'
    )
    if '"not_trade_size_skew"' not in text:
        text = text.replace(needle, flag, 1)
        # scope block may need second hit
        if text.count('"not_trade_size_skew"') < 2:
            text = text.replace(needle, flag, 1)

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-size-kurtosis HTF (excess kurtosis(V|event) + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_size_kurtosis_htf_v1 import main  # noqa: E402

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
        "trade_size_kurtosis_series",
        "TSK_WIN",
        "TskFade",
        "m4 / s^4",
        "assert_trade_size_kurtosis_htf_geometry",
        "uniform-small TSK excess kurt must be ~0",
        "TSK path must not be identical to TSS |skew| path",
        "TSK path must not be identical to TSD CV path",
        "TSK path must not be identical to TS mean path",
        "TSK path must not be identical to LTS share path",
    ):
        print(("ok" if must in t else "MISSING"), "strats", must)
    for must in (
        'FAMILY = "trade-size-kurtosis-htf"',
        'NEXT_FAMILY = "trade-arrival-intensity-htf"',
        "thick_edge_trade_size_kurtosis_htf_2026_12_10",
        "UPSTREAM_TSS",
        "TskFade/With/Both",
        "trade-size-kurtosis",
        "thick_edge_trade_size_skew_htf_2026_12_10",
    ):
        print(("ok" if must in v else "MISSING"), "v1", must)
    for bad in (
        "TRADE_SIZE_KURTOSIS_KURTOSIS",
        "trade-size-kurtosis-kurtosis",
        "TSKSK_WIN",
        "assert_trade_size_kurtosis_kurtosis",
        "TsktskFade",
        "TssFade",
        "TSS_WIN",
        "trade_size_skew_series",
    ):
        in_t = bad in t
        in_v = bad in v and bad not in (
            # allow intentional TSS references in comments/imports/upstream
        )
        # Allow intentional TSS mentions in strats geometry comparisons
        if bad in ("TssFade", "TSS_WIN", "trade_size_skew_series"):
            # these may appear in imports comparing against TSS — OK in strats
            print("allow-ref", bad, "strats" if in_t else "", "v1" if bad in v else "")
        else:
            print(("BAD" if in_t or in_v else "clean"), bad)


if __name__ == "__main__":
    main()
