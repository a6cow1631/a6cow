"""One-shot: trade_size_htf_* -> trade_size_dispersion_htf_* (CV=std/mean)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_size_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_size_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "trade_size_dispersion_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "trade_size_dispersion_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_trade_size_dispersion_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-size-dispersion HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-size-htf — conditional *mean* V | trade-event bars
    (here = CV = std(V|event)/mean(V|event); uniform fat→TS high、CV≈0).
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share —
    large-print *share* family (thresholded share ≠ dispersion).
  - ≠ trade-duration-htf — mean inter-trade *waiting time*.
  - ≠ quote-duration / quote-arrival-rate / trade-quote-ratio /
    quote-revision-intensity.
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN / OFI /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY —
    exhausted; this is trade-size *dispersion* (CV) layer.

Mechanism (frozen before any cell result) — trade-size coefficient of variation:
  - Trade activity proxy V_t = tick_volume (FX-safe).
  - Trade-event flag:
      trade_flag_t = 1 if V_t ≥ VOL_FLOOR else 0
    (VOL_FLOOR=1.0 a priori).
  - Rolling CV over TSD_WIN (a priori = 24) on trade-event bars:
      TSD_i = std(V | trade-event in W) / mean(V | trade-event in W)
      need ≥2 events; else NaN. Warm → NaN.
    High CV = mixed thin/fat prints (heterogeneous size); ≠ TS level mean;
    ≠ LTS/SLTS/LTCS/SLTCS thresholded share; ≠ TD wait.
  - Direction d = sign(sum signed_volume over same window among trade bars)
    (s = V·(2·CLV−1)).
  - Climax when TSD[j] ≥ CLIMAX_MULT · mean(TSD[j−LOOK+1 … j]) and TSD[j] > 0
    (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0) — high-dispersion climax.
  - Fade: within FADE_MAX, TSD[i] ≤ FADE_FRAC · climax_TSD
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - TsdFade → −d; TsdWith → +d; TsdBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-size-dispersion-htf

Upstream: signed-large-trade-count-share (SLTCS) 0/24 FAMILY_EXHAUSTED;
quote-timing + trade-wait + size-mean + large-trade-share family
(LTS/SLTS/LTCS/SLTCS) exhausted; claimable session_order maintains
ortho+AR ~0.2565%/day. Still microstructure family.
ENABLE=false; no gate relax.

Mechanism: trade-size *dispersion* CV=std(V|event)/mean(V|event)
on trade-event bars in W; climax on CV then fade -> TsdFade/With/Both.
Not TS mean; not LTS/SLTS/LTCS/SLTCS share; not TD wait;
not QD/QAR/TQR/QRI; not ITS/ICX/IAS/PTIS/TID; not Kyle; not RHL;
not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN/OFI.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after trade-size-"
    "dispersion (quote-timing + trade-wait + size-mean + large-share family + "
    "size-dispersion/CV done): trade-size-skew-htf — skewness of V|event "
    "(!= TSD CV=std/mean; != TS mean; != LTS/SLTS/LTCS/SLTCS share; != TD wait; "
    "!= QD/QAR/TQR/QRI; != ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN/OFI)"
)'''

MECH = '''"mechanism": (
            "trade-size-dispersion "
            "(TSD=CV=std(V|event)/mean(V|event) on trade-event bars in W; "
            ">=CLIMAX_MULT*mean then fade <=FADE_FRAC -> TsdFade/With/Both); "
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
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def trade_size_dispersion_series(
    bars: np.ndarray,
    win: int = TSD_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal trade-size *dispersion* CV = std(V|event) / mean(V|event).

    Returns
    -------
    cv : coefficient of variation on trade-event bars in window; warm / <2 → NaN
    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)
    """
    if win < 4:
        raise ValueError("tsd win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    trade_flag = (vol >= float(vol_floor) - EPS).astype(np.float64)

    cv = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + 2
    for i in range(warm, n):
        start = i - win + 1
        mask = trade_flag[start : i + 1] > 0.5
        n_ev = int(np.sum(mask))
        if n_ev < 2:
            cv[i] = np.nan
            shock_signs[i] = 0
            continue
        vv = vol[start : i + 1][mask]
        mu = float(np.mean(vv))
        if not np.isfinite(mu) or mu <= EPS:
            cv[i] = np.nan
            shock_signs[i] = 0
            continue
        sd = float(np.std(vv, ddof=0))
        if not np.isfinite(sd):
            cv[i] = np.nan
            shock_signs[i] = 0
            continue
        cv[i] = sd / mu
        s_sum = float(np.nansum(signed[start : i + 1][mask]))
        if abs(s_sum) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if s_sum > 0 else -1
    return cv, shock_signs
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
        ('MODE_NAMES = ("TsFade", "TsWith", "TsBoth")',
         'MODE_NAMES = ("TsdFade", "TsdWith", "TsdBoth")'),
        ("# Conditional mean trade-size window / volume event floor.",
         "# Trade-size dispersion (CV) window / volume event floor."),
        ("TS_WIN = 24", "TSD_WIN = 24"),
        ("trade_size_htf", "trade_size_dispersion_htf"),
        ("trade_size_series", "trade_size_dispersion_series"),
        ("assert_trade_size_htf_geometry", "assert_trade_size_dispersion_htf_geometry"),
        ("register_trade_size_htf_runners", "register_trade_size_dispersion_htf_runners"),
        ("strat_trade_size_htf", "strat_trade_size_dispersion_htf"),
        ("is_ts_climax", "is_tsd_climax"),
        ("find_ts_fade", "find_tsd_fade"),
        ("ts_side", "tsd_side"),
        ('"TsWith"', '"TsdWith"'),
        ('"TsFade"', '"TsdFade"'),
        ('"TsBoth"', '"TsdBoth"'),
        ("TsFade", "TsdFade"),
        ("TsWith", "TsdWith"),
        ("TsBoth", "TsdBoth"),
        ("ts win", "tsd win"),
        ("TS_WIN", "TSD_WIN"),
        ("ts_win", "tsd_win"),
        ('"TRADE_SIZE_HTF"', '"TRADE_SIZE_DISPERSION_HTF"'),
        ('"trade_size_htf"', '"trade_size_dispersion_htf"'),
        ('"TS_WIN"', '"TSD_WIN"'),
        ("expected ts fade", "expected tsd fade"),
        ("ts climax", "tsd climax"),
        ("ts fade", "tsd fade"),
        ("large-size regime", "high-dispersion regime"),
        ("Causal conditional mean trade *size* (mean V | trade-event bars).",
         "Causal trade-size *dispersion* CV = std(V|event) / mean(V|event)."),
        (
            "size : mean V on trade-event bars in window; warm / empty → NaN\n"
            "    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)",
            "cv : coefficient of variation on trade-event bars in window; warm / <2 → NaN\n"
            "    shock_signs : sign(sum signed volume) among trade-event bars at i (0 if none)",
        ),
        ("uniform-small TS", "uniform-small TSD"),
        ("fat-print TS", "fat-uniform TSD"),
        ("TS before", "TSD before"),
        ("TS path", "TSD path"),
        ("TS must", "TSD must"),
        ("TS≈", "TSD≈"),
        ("TS≫", "TSD≫"),
        ("TS ", "TSD "),
        (" TS", " TSD"),
        ("(TS)", "(TSD)"),
        ("reason=\"TRADE_SIZE_HTF\"", 'reason="TRADE_SIZE_DISPERSION_HTF"'),
        ('reason="TRADE_SIZE_HTF"', 'reason="TRADE_SIZE_DISPERSION_HTF"'),
    ]
    text = _replace_pairs(text, pairs)

    # Replace series function body with CV formula.
    start = text.find("def trade_size_dispersion_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Patch geometry asserts for CV semantics + ≠ TS / ≠ LTS family.
    m_core0 = text.find("    sz_small, signs_small = trade_size_dispersion_series(")
    if m_core0 < 0:
        m_core0 = text.find("    cv_small, signs_small = trade_size_dispersion_series(")
    m_core1 = text.find("    # ≠ TD waiting time.", m_core0)
    if m_core0 < 0 or m_core1 < 0:
        raise SystemExit("geometry core markers missing after rename")
    new_geom_core = '''    cv_small, signs_small = trade_size_dispersion_series(
        bars_small, win=TSD_WIN, vol_floor=VOL_FLOOR
    )
    warm = TSD_WIN + 2
    if np.any(np.isfinite(cv_small[:warm])):
        raise RuntimeError("TSD before warm must be NaN")
    small_m = float(np.nanmean(cv_small[warm:]))
    if not (np.isfinite(small_m) and small_m < 1e-9):
        raise RuntimeError(f"uniform-small TSD CV must be ~0 got {small_m}")

    # Fat *uniform* prints: volume 8000 every bar → CV still ≈ 0 (≠ TS level).
    bars_fat = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_fat["time"][i] = i
        bars_fat["open"][i] = m
        bars_fat["high"][i] = m + half
        bars_fat["low"][i] = m - half
        bars_fat["close"][i] = m + 0.02
        bars_fat["tick_volume"][i] = 8000.0
    cv_fat, _ = trade_size_dispersion_series(bars_fat, win=TSD_WIN, vol_floor=VOL_FLOOR)
    fat_m = float(np.nanmean(cv_fat[warm:]))
    if not (np.isfinite(fat_m) and fat_m < 1e-9):
        raise RuntimeError(
            f"fat-uniform TSD CV must stay ~0 (≠ TS level) got {fat_m}"
        )

    # Alternating thin/fat → high CV (dispersion climax fuel).
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + 0.02
        bars_alt["tick_volume"][i] = 50.0 if (i % 2) == 0 else 5000.0
    cv_alt, _ = trade_size_dispersion_series(bars_alt, win=TSD_WIN, vol_floor=VOL_FLOOR)
    alt_m = float(np.nanmean(cv_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m > 0.5):
        raise RuntimeError(f"alternating sizes must yield high TSD CV got {alt_m}")

    # ≠ TS mean: same alternating path — TS≈2525 level, CV≈0.97 scale-free.
    from a6research.trade_size_htf_strats_v1 import trade_size_series as _ts_series

    ts_alt, _ = _ts_series(bars_alt, win=24, vol_floor=VOL_FLOOR)
    ts_am = float(np.nanmean(ts_alt[warm:]))
    if abs(ts_am - alt_m) < 1.0:
        raise RuntimeError(
            f"TSD CV must not collapse to TS mean got cv={alt_m} ts={ts_am}"
        )
    if np.allclose(
        np.nan_to_num(cv_alt[warm:], nan=0.0),
        np.nan_to_num(ts_alt[warm:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSD path must not be identical to TS mean path")

    lo = warm
    ts_v = np.nan_to_num(cv_small[lo:], nan=0.0)

'''
    text = text[:m_core0] + new_geom_core + text[m_core1:]

    # Fix TD decouple block to reuse alternating path.
    m_td0 = text.find("    # ≠ TD waiting time.")
    m_td1 = text.find("    # Sparse large vs dense small:", m_td0)
    if m_td0 < 0 or m_td1 < 0:
        raise SystemExit("TD decouple markers missing")
    new_td = '''    # ≠ TD waiting time. Reuse alternating path (high CV; TD≈1).
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series

    bars_decouple = bars_alt
    ts_d = cv_alt
    td_d, _ = trade_duration_series(bars_decouple, win=24, vol_floor=VOL_FLOOR)
    ts_dv = np.nan_to_num(ts_d[lo:], nan=0.0)
    td_dv = np.nan_to_num(td_d[lo:], nan=0.0)
    if np.allclose(ts_dv, td_dv, rtol=1e-6, atol=1e-9):
        raise RuntimeError("TSD path must not be identical to TD wait path")
    if float(np.max(np.abs(ts_dv - td_dv))) < 1e-5:
        raise RuntimeError("TSD must diverge from TD by >=1e-5 on decoupled synthetic")

'''
    text = text[:m_td0] + new_td + text[m_td1:]

    # Add ≠ LTS share assert before silence unused
    lts_assert = '''
    # ≠ LTS large-trade volume share (thresholded share ≠ CV)
    from a6research.large_trade_share_htf_strats_v1 import large_trade_share_series

    lts_a, _ = large_trade_share_series(bars_alt, win=24, vol_floor=VOL_FLOOR, large_k=1.5)
    if np.allclose(
        np.nan_to_num(cv_alt[lo:], nan=0.0),
        np.nan_to_num(lts_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSD path must not be identical to LTS share path")

    # ≠ SLTCS signed count net share
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    sltcs_a, _ = signed_large_trade_count_share_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR, large_k=1.5
    )
    if np.allclose(
        np.nan_to_num(cv_alt[lo:], nan=0.0),
        np.nan_to_num(sltcs_a[lo:], nan=0.0),
        rtol=1e-6,
        atol=1e-9,
    ):
        raise RuntimeError("TSD path must not be identical to SLTCS count-share path")

'''
    if "TSD path must not be identical to LTS share path" not in text:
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
            "from a6research.trade_size_htf_strats_v1 import",
            "from a6research.trade_size_dispersion_htf_strats_v1 import",
        ),
        (
            "session_order_token_ortho_base_plus_ts_admitted",
            "session_order_token_ortho_base_plus_tsd_admitted",
        ),
        (
            "trade_size_climax_then_fade",
            "trade_size_dispersion_climax_then_fade",
        ),
        ("admitted trade-size", "admitted trade-size-dispersion"),
        (
            "trade-size fade often clusters",
            "trade-size-dispersion fade often clusters",
        ),
        ("conditional mean trade size", "trade-size dispersion CV"),
        ("TsFade/With/Both", "TsdFade/With/Both"),
        ("is_ts_passer", "is_tsd_passer"),
        ('f"ts-{passer', 'f"tsd-{passer'),
        ("H-TS-", "H-TSD-"),
        ("THICK_EDGE_TSHTF", "THICK_EDGE_TSDHTF"),
        ("TSHTF", "TSDHTF"),
        (
            'NEXT_FAMILY = "large-trade-share-htf"',
            'NEXT_FAMILY = "trade-size-skew-htf"',
        ),
        (
            'FAMILY = "trade-size-htf"',
            'FAMILY = "trade-size-dispersion-htf"',
        ),
        (
            "thick_edge_trade_size_htf_2026_12_10",
            "thick_edge_trade_size_dispersion_htf_2026_12_10",
        ),
        ("TS_WIN", "TSD_WIN"),
        ("ts_win", "tsd_win"),
        ("TsFade", "TsdFade"),
        ("TsWith", "TsdWith"),
        ("TsBoth", "TsdBoth"),
        ("UPSTREAM_TD", "UPSTREAM_SLTCS"),
        (
            '    / "thick_edge_trade_duration_htf_2026_12_10"',
            '    / "thick_edge_signed_large_trade_count_share_htf_2026_12_10"',
        ),
    ]
    for a, b in exact:
        text = text.replace(a, b)

    # Remaining module / family renames (avoid double-dispersion).
    text = re.sub(
        r"(?<!dispersion_)trade_size_htf",
        "trade_size_dispersion_htf",
        text,
    )
    text = re.sub(
        r"(?<!dispersion-)trade-size-htf",
        "trade-size-dispersion-htf",
        text,
    )
    # Fix TRADE_SIZE → TRADE_SIZE_DISPERSION carefully
    text = text.replace("TRADE_SIZE_DISPERSION_DISPERSION", "TRADE_SIZE_DISPERSION")
    text = re.sub(
        r"(?<!DISPERSION_)(?<!SIZE_)TRADE_SIZE(?!_DISPERSION)",
        "TRADE_SIZE_DISPERSION",
        text,
    )
    # trade-size token (non-dispersion) in comments may remain; force key ones.
    text = text.replace(
        "trade-size-dispersion-dispersion",
        "trade-size-dispersion",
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

    # Honor exhausted prior layers.
    needle = '"not_trade_duration": True,'
    flag = (
        '"not_trade_duration": True,\n'
        '            "not_trade_size": True,\n'
        '            "not_large_trade_share": True,\n'
        '            "not_signed_large_trade_share": True,\n'
        '            "not_large_trade_count_share": True,\n'
        '            "not_signed_large_trade_count_share": True,\n'
        '            "trade_size_pause_honored": True,\n'
        '            "large_trade_share_family_exhausted_honored": True,'
    )
    if '"not_signed_large_trade_count_share"' not in text:
        text = text.replace(needle, flag, 1)
        # Also in book redline block if duplicated
        if text.count('"not_trade_duration": True,') > 1 and text.count(
            '"not_signed_large_trade_count_share"'
        ) < 2:
            text = text.replace(needle, flag, 1)

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: trade-size-dispersion HTF (CV std/mean + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.trade_size_dispersion_htf_v1 import main  # noqa: E402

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
        "trade_size_dispersion_series",
        "TSD_WIN",
        "TsdFade",
        "std(V|event)",
        "assert_trade_size_dispersion_htf_geometry",
        "uniform-small TSD CV must be ~0",
        "TSD path must not be identical to TS mean path",
        "TSD path must not be identical to LTS share path",
    ):
        print(("ok" if must in t else "MISSING"), "strats", must)
    for must in (
        'FAMILY = "trade-size-dispersion-htf"',
        'NEXT_FAMILY = "trade-size-skew-htf"',
        "thick_edge_trade_size_dispersion_htf_2026_12_10",
        "UPSTREAM_SLTCS",
        "TsdFade/With/Both",
        "trade-size-dispersion",
    ):
        print(("ok" if must in v else "MISSING"), "v1", must)
    for bad in (
        "TRADE_SIZE_DISPERSION_DISPERSION",
        "trade-size-dispersion-dispersion",
        "TSDSD_WIN",
        "assert_trade_size_dispersion_dispersion",
        "TsdtsdFade",
    ):
        print(("BAD" if bad in t or bad in v else "clean"), bad)


if __name__ == "__main__":
    main()
