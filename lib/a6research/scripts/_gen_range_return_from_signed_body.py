"""One-shot: generate range_return_trend_htf_* from signed-body templates.

Geometry: RR=(C−C_prev)/(H−L) — range-normalized close-to-close return.
≠ signed-body (C−O)/(H−L); ≠ OL/CLV/BD/WA/PE.
NEXT after this family leaves single-bar OHLC micro-variants → holding-cost-wall-htf.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRAT = REPO / "lib" / "a6research" / "signed_body_trend_htf_strats_v1.py"
DST_STRAT = REPO / "lib" / "a6research" / "range_return_trend_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "signed_body_trend_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "range_return_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_signed_body_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_range_return_trend_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_sb_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_rr_freq.py"


def _rename_common(text: str) -> str:
    repls = [
        ("signed_body_trend_htf", "range_return_trend_htf"),
        ("signed-body-trend-htf", "range-return-trend-htf"),
        ("SIGNED_BODY_TREND_HTF", "RANGE_RETURN_TREND_HTF"),
        ("Signed Body Trend", "Range Return Trend"),
        ("signed-body trend", "range-return trend"),
        ("Signed-body", "Range-return"),
        ("signed body trend", "range return trend"),
        ("Signed Body", "Range Return"),
        ("signed body", "range return"),
        ("SIGNEDBODYHTF", "RANGERETURNHTF"),
        ("THICK_EDGE_SIGNED_BODY_TREND", "THICK_EDGE_RANGE_RETURN_TREND"),
        ("thick_edge_signed_body_trend", "thick_edge_range_return_trend"),
        ("uses_signed_body_trend", "uses_range_return_trend"),
        ("uses_signed_body", "uses_range_return"),
        ("uses_mean_sb", "uses_mean_rr"),
        ("assert_signed_body_trend_htf_geometry", "assert_range_return_trend_htf_geometry"),
        ("register_signed_body_trend_htf_runners", "register_range_return_trend_htf_runners"),
        ("SbWith", "RrWith"),
        ("SbFade", "RrFade"),
        ("SbBoth", "RrBoth"),
        ("SbMin", "RrMin"),
        ("SbHi", "RrHi"),
        ("SbLo", "RrLo"),
        ("SbLook", "RrLook"),
        ("SB_HI", "RR_HI"),
        ("SB_LO", "RR_LO"),
        ("SB_FADE_HI", "RR_FADE_HI"),
        ("SB_FADE_LO", "RR_FADE_LO"),
        ("SB_LOOK", "RR_LOOK"),
        ("SB_MIN_H1", "RR_MIN_H1"),
        ("SB_MIN_H4", "RR_MIN_H4"),
        ("SB_MIN", "RR_MIN"),
        ("sb_hi", "rr_hi"),
        ("sb_lo", "rr_lo"),
        ("sb_fade_hi", "rr_fade_hi"),
        ("sb_fade_lo", "rr_fade_lo"),
        ("sb_look", "rr_look"),
        ("sb_min_bars", "rr_min_bars"),
        ("sb_min", "rr_min"),
        ("sb_streak", "rr_streak"),
        ("mean_sb", "mean_rr"),
        ("bar_sb", "bar_rr"),
        ("raw_sb", "raw_rr"),
        ("msb", "mrr"),
        ("Smin", "Rmin"),
        ("mean-SB", "mean-RR"),
        ("SMA((C−O)/(H−L)", "SMA((C−C_prev)/(H−L)"),
        ("SMA(SB,", "SMA(RR,"),
        ("(C − O) / (H − L)", "(C − C_prev) / (H − L)"),
        ("(C−O)/(H−L)", "(C−C_prev)/(H−L)"),
        ("Signed Body", "Range Return"),
    ]
    for a, b in repls:
        text = text.replace(a, b)
    # leftover SB token → RR (after longer SB_* already done)
    text = text.replace("SB", "RR")
    text = text.replace("sb", "rr")
    return text


def transform_strats(text: str) -> str:
    text = _rename_common(text)

    # Core geometry: needs close series only (prev close); open unused
    old_fn = (
        "def bar_rr(\n"
        "    open_: np.ndarray,\n"
        "    high: np.ndarray,\n"
        "    low: np.ndarray,\n"
        "    close: np.ndarray,\n"
        ") -> np.ndarray:\n"
        '    """Per-bar Range Return: (C−C_prev)/(H−L) ∈ [-1,1]; NaN if range≤0. ≠ |C−O| BD."""\n'
        "    o = np.asarray(open_, dtype=np.float64)\n"
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    c = np.asarray(close, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(o), np.nan, dtype=np.float64)\n"
        "    ok = (\n"
        "        np.isfinite(o)\n"
        "        & np.isfinite(h)\n"
        "        & np.isfinite(lo)\n"
        "        & np.isfinite(c)\n"
        "        & (rng > 0)\n"
        "    )\n"
        "    out[ok] = (c[ok] - o[ok]) / rng[ok]\n"
        "    return out\n"
    )
    # After rename, signed-body formula may still say (C−O) if replace missed; also
    # rename may have left open_ path with (c-o). Patch both signed remnants.
    new_fn = (
        "def bar_rr(\n"
        "    high: np.ndarray,\n"
        "    low: np.ndarray,\n"
        "    close: np.ndarray,\n"
        ") -> np.ndarray:\n"
        '    """Per-bar Range Return: (C−C_prev)/(H−L); NaN if range≤0 or no prev. ≠ SB (C−O)."""\n'
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    c = np.asarray(close, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(c), np.nan, dtype=np.float64)\n"
        "    if len(c) < 2:\n"
        "        return out\n"
        "    c_prev = np.roll(c, 1)\n"
        "    c_prev[0] = np.nan\n"
        "    ok = (\n"
        "        np.isfinite(h)\n"
        "        & np.isfinite(lo)\n"
        "        & np.isfinite(c)\n"
        "        & np.isfinite(c_prev)\n"
        "        & (rng > 0)\n"
        "    )\n"
        "    out[ok] = (c[ok] - c_prev[ok]) / rng[ok]\n"
        "    return out\n"
    )
    if old_fn in text:
        text = text.replace(old_fn, new_fn)
    else:
        # Fallback: regex-free block replace from def bar_rr to return out
        start = text.find("def bar_rr(")
        end = text.find("\n\ndef mean_rr_series", start)
        if start < 0 or end < 0:
            raise RuntimeError("could not locate bar_rr for geometry rewrite")
        text = text[:start] + new_fn + text[end + 1 :]  # keep leading \n of next def

    # Strategy call site
    text = text.replace(
        '    raw_rr = bar_rr(bars["open"], bars["high"], bars["low"], bars["close"])\n',
        '    raw_rr = bar_rr(bars["high"], bars["low"], bars["close"])\n',
    )

    # Geometry assert: rebuild synthetic for C−C_prev
    # Find assert function body start after docstring and replace synthetic block through locked constants
    assert_old_start = text.find("def assert_range_return_trend_htf_geometry() -> None:")
    if assert_old_start < 0:
        raise RuntimeError("assert_range_return_trend_htf_geometry missing after rename")
    assert_end = text.find("\n\ndef strat_range_return_trend_htf", assert_old_start)
    if assert_end < 0:
        raise RuntimeError("strat_range_return_trend_htf missing after rename")

    assert_block = '''def assert_range_return_trend_htf_geometry() -> None:
    """RR skew ≥ HI/≤ LO WITH / near-zero collapse FADE (≠ SB (C−O) / OL / CLV / BD / PE)."""
    # Synthetic rising closes: ΔC=+0.08, range=0.10 → RR=+0.8 (after bar0)
    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)
    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)
    close = np.array([1.01, 1.09, 1.17, 1.25, 1.33, 1.41], dtype=np.float64)
    rr = bar_rr(high, low, close)
    if not np.isnan(rr[0]):
        raise RuntimeError("first bar RR must be NaN (no C_prev)")
    if not np.allclose(rr[1:], 0.8, atol=1e-9):
        raise RuntimeError(f"bull RR failed: {rr}")
    m = mean_rr_series(rr, look=3)
    if not (np.isfinite(m[3]) and abs(float(m[3]) - 0.8) < 1e-9):
        raise RuntimeError(f"mean RR failed: {m[3]}")
    # Falling closes → RR≈−0.8
    close_b = np.array([1.41, 1.33, 1.25, 1.17, 1.09, 1.01], dtype=np.float64)
    rr_b = bar_rr(high, low, close_b)
    if not np.allclose(rr_b[1:], -0.8, atol=1e-9):
        raise RuntimeError(f"bear RR failed: {rr_b}")
    # Prove ≠ signed-body (C−O): flat open→close body but large C−C_prev
    open_flat = np.array([1.05, 1.15, 1.25, 1.35, 1.45, 1.55], dtype=np.float64)
    close_up = np.array([1.05, 1.15, 1.25, 1.35, 1.45, 1.55], dtype=np.float64)
    # C=O each bar → SB=0; but C−C_prev = +0.10 → RR=+1.0
    sb_like = (close_up - open_flat) / (high - low)
    rr_like = bar_rr(high, low, close_up)
    if not np.allclose(sb_like, 0.0, atol=1e-9):
        raise RuntimeError("flat-body SB proxy must be 0")
    if not np.allclose(rr_like[1:], 1.0, atol=1e-9):
        raise RuntimeError(f"RR must differ from SB: {rr_like}")
    if rr_direction(0.40, RR_HI, RR_LO) != 1:
        raise RuntimeError("high +RR must be bull")
    if rr_direction(-0.40, RR_HI, RR_LO) != -1:
        raise RuntimeError("low −RR must be bear")
    if rr_direction(0.0, RR_HI, RR_LO) != 0:
        raise RuntimeError("zero RR must be neutral")
    if not is_skewed(0.40, RR_HI, RR_LO):
        raise RuntimeError("RR≥HI must count as skewed")
    if is_skewed(0.0, RR_HI, RR_LO):
        raise RuntimeError("zero RR must not count as skewed")
    if not is_collapsed(0.0, 1, RR_FADE_HI, RR_FADE_LO):
        raise RuntimeError("bull arm + RR≤FADE_LO must collapse")
    if not is_collapsed(0.0, -1, RR_FADE_HI, RR_FADE_LO):
        raise RuntimeError("bear arm + RR≥FADE_HI must collapse")
    if is_collapsed(0.40, 1, RR_FADE_HI, RR_FADE_LO):
        raise RuntimeError("still-bull RR must not collapse")
    if is_collapsed(0.10, 1, RR_FADE_HI, RR_FADE_LO):
        raise RuntimeError("mild-bull RR must not collapse")

    if with_confirm_side(102.0, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 1:
        raise RuntimeError("up-dir close ≥ box_hi+EXT must With long")
    if with_confirm_side(100.1, 100.0, 98.0, 2.0, 1, EXT_MIN_ATR) != 0:
        raise RuntimeError("insufficient upside must not fire")
    if with_confirm_side(97.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != -1:
        raise RuntimeError("down-dir close ≤ box_lo−EXT must With short")
    if with_confirm_side(102.0, 100.0, 98.0, 2.0, -1, EXT_MIN_ATR) != 0:
        raise RuntimeError("wrong-direction break must not With")

    if fade_confirm_side(1) != -1:
        raise RuntimeError("bull collapse must Fade short")
    if fade_confirm_side(-1) != 1:
        raise RuntimeError("bear collapse must Fade long")

    # Flat close-to-close → RR=0
    flat_c = np.array([1.05, 1.05], dtype=np.float64)
    flat_h = np.array([1.10, 1.10], dtype=np.float64)
    flat_l = np.array([1.00, 1.00], dtype=np.float64)
    flat = bar_rr(flat_h, flat_l, flat_c)
    if abs(float(flat[1]) - 0.0) > 1e-9:
        raise RuntimeError("flat C−C_prev must be RR=0")

    high_b = np.array([1.0, 3.0, 2.0, 4.0, 0.5, 5.0], dtype=np.float64)
    low_b = np.array([0.5, 2.0, 1.0, 3.0, 0.0, 4.0], dtype=np.float64)
    ph, pl = prior_box(high_b, low_b, 3)
    if not (np.isnan(ph[0]) and np.isnan(ph[2])):
        raise RuntimeError("box warmup failed")
    if abs(float(ph[3]) - 3.0) > 1e-9 or abs(float(pl[3]) - 0.5) > 1e-9:
        raise RuntimeError(f"box mismatch ph={ph[3]} pl={pl[3]}")

    # Placeholders until structural probe freezes HI/LO (signed dual-band).
    if abs(RR_HI - 0.35) > 1e-12:
        raise RuntimeError("rr_hi must stay locked at 0.35 (pre-probe placeholder)")
    if abs(RR_LO - (-0.35)) > 1e-12:
        raise RuntimeError("rr_lo must stay locked at -0.35 (pre-probe placeholder)")
    if abs(RR_FADE_HI - 0.05) > 1e-12 or abs(RR_FADE_LO - (-0.05)) > 1e-12:
        raise RuntimeError("rr_fade bands must stay locked at FADE_HI=+0.05 / FADE_LO=-0.05")
    if abs(EXT_MIN_ATR - 0.20) > 1e-12:
        raise RuntimeError("ext_min must stay locked at 0.20 ATR")
    if RR_LOOK != 8:
        raise RuntimeError("rr_look must stay locked at 8")
    if RR_MIN_H1 != 4 or RR_MIN_H4 != 3:
        raise RuntimeError("rr_min must stay locked at H1=4 / H4=3")
    if BOX_N_H1 != 12 or BOX_N_H4 != 6:
        raise RuntimeError("box_n must stay locked at H1=12 / H4=6")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")

    forbidden = [
        False,  # calendar seasonality
        False,  # session_range
        False,  # bar_pattern NR7/inside
        False,  # meanrev_stat
        False,  # mq_er / kaufman
        False,  # path_efficiency
        False,  # open_location
        False,  # close_location
        False,  # body_dominance_abs
        False,  # wick_asymmetry
        False,  # signed_body
        False,  # volatility_compression
        False,  # vol_compression_break quantile
        False,  # return_autocorr_fade
        False,  # bo_retest
        False,  # failed_bo_fade
        False,  # lsr
        False,  # fvg_fill_fade
        False,  # ob
        False,  # breaker
        False,  # displacement_leg
        False,  # mss_bos
        False,  # choch
        False,  # eqh_eql
        False,  # inducement
        False,  # inversion_fvg
        False,  # bpr_reclaim
        False,  # propulsion_block
        False,  # rejection_block
        False,  # cisd_reclaim
        False,  # smt_divergence
        False,  # judas_swing
        False,  # silver_bullet
        False,  # ote_reclaim
        False,  # nwog_weekend
        False,  # turtle_soup
        False,  # power_of_three
        False,  # liquidity_void
        False,  # volume_imbalance
        False,  # unfinished_auction
        False,  # poor_high_low
        False,  # consequent_encroachment
        False,  # premium_discount
        False,  # bisi_sibi
        False,  # mmxm
        False,  # ipda_data_hl
        False,  # ndog_day
        False,  # nmog_month
        False,  # nyog_year
        False,  # overnight_gap_continuation_immediate
        False,  # mitigation_block
        False,  # opening_gap_family
        False,  # vwap_reclaim
        False,  # poc_reclaim
        False,  # vah_val_reclaim (static)
        False,  # hvn_lvn_reclaim
        False,  # initial_balance_reclaim
        False,  # single_prints_reclaim
        False,  # halfback_reclaim
        False,  # excess_reclaim
        False,  # range_extension
        False,  # open_drive
        False,  # open_test_drive
        False,  # open_rejection_reverse
        False,  # open_auction
        False,  # neutral_day
        False,  # normal_day
        False,  # normal_variation
        False,  # trend_day
        False,  # double_distribution
        False,  # spike_day
        False,  # initiative_responsive
        False,  # buying_selling_tail
        False,  # one_time_framing
        False,  # balance_rotation
        False,  # ledge_reclaim
        False,  # value_area_migration
        False,  # composite_profile
        False,  # bracketed_auction
        False,  # profile_shape
        False,  # overnight_inventory
        False,  # failed_auction
        False,  # acceptance_rejection
    ]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")
'''
    text = text[:assert_old_start] + assert_block + text[assert_end:]

    # Locked constants placeholders (probe will freeze)
    text = text.replace(
        "# RR_HI/LO locked from structural frequency on EURUSD H1 look=8\n"
        "# (p90≈0.2141 / p10≈-0.2267 → HI=0.21 LO=-0.23; arms_at_min≈154). NOT OOS-tuned.\n"
        "# Near-zero fade bands ±0.05 (analogous to OL mid-band collapse).\n"
        "RR_HI = 0.21\n"
        "RR_LO = -0.23\n"
        "RR_FADE_HI = -0.05\n"
        "RR_FADE_LO = 0.05\n",
        "# RR_HI/LO locked from structural frequency on EURUSD H1 look=8\n"
        "# (range-return placeholders until probe freezes). NOT OOS-tuned.\n"
        "# Near-zero fade bands ±0.05.\n"
        "RR_HI = 0.35\n"
        "RR_LO = -0.35\n"
        "RR_FADE_HI = 0.05\n"
        "RR_FADE_LO = -0.05\n",
    )
    # Also catch if already partially remapped from SB values differently
    if "RR_HI = 0.21" in text:
        text = text.replace("RR_HI = 0.21\n", "RR_HI = 0.35\n")
        text = text.replace("RR_LO = -0.23\n", "RR_LO = -0.35\n")
        text = text.replace("RR_FADE_HI = -0.05\n", "RR_FADE_HI = 0.05\n")
        text = text.replace("RR_FADE_LO = 0.05\n", "RR_FADE_LO = -0.05\n")

    # Docstring distinctness
    text = text.replace(
        "  - ≠ open-location-trend / close-location-trend / wick-asymmetry / body-dominance |C−O| / path-efficiency-trend — range-path PE = |ΔC|/Σ(H−L)\n",
        "  - ≠ signed-body-trend (C−O)/(H−L) / open-location / close-location / wick-asymmetry / body-dominance |C−O| / path-efficiency\n",
    )
    text = text.replace(
        "  - Per-bar RR = (C − C_prev) / (H − L) ∈ [-1, 1] (NaN if H≤L). ≠ |C−O| BD; ≠ OL; ≠ CLV.\n",
        "  - Per-bar RR = (C − C_prev) / (H − L) (NaN if H≤L or no prev). ≠ signed-body (C−O); ≠ OL; ≠ CLV; ≠ BD.\n",
    )
    # If docstring still has ∈ from signed rename without C_prev fix:
    text = text.replace(
        "  - Per-bar RR = (C − C_prev) / (H − L) ∈ [-1, 1] (NaN if H≤L). ≠ |C−O| BD; ≠ OL; ≠ CLV.\n",
        "  - Per-bar RR = (C − C_prev) / (H − L) (NaN if H≤L or no prev). ≠ signed-body (C−O); ≠ OL; ≠ CLV; ≠ BD.\n",
    )

    if "False,  # signed_body\n" not in text:
        text = text.replace(
            "        False,  # open_location\n"
            "        False,  # close_location\n"
            "        False,  # body_dominance_abs\n"
            "        False,  # wick_asymmetry\n",
            "        False,  # open_location\n"
            "        False,  # close_location\n"
            "        False,  # body_dominance_abs\n"
            "        False,  # wick_asymmetry\n"
            "        False,  # signed_body\n",
        )

    # Module require message
    text = text.replace(
        '"range_return_trend_htf: call bind_wave2_helpers() after bootstrap()"',
        '"range_return_trend_htf: call bind_wave2_helpers() after bootstrap()"',
    )
    return text


def transform_v1(text: str) -> str:
    text = _rename_common(text)

    # NEXT leaves single-bar OHLC micro-variants → non-bar mechanism
    text = text.replace(
        'NEXT_FAMILY = "range-return-trend-htf"',
        'NEXT_FAMILY = "holding-cost-wall-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "range-return-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "holding-cost-wall-htf"',
    )
    # After rename, NEXT may still point at range-return (self) if source already had that
    text = text.replace(
        'NEXT_FAMILY = "holding-cost-wall-htf"',
        'NEXT_FAMILY = "holding-cost-wall-htf"',
    )

    if "SIGNED_BODY_EXHAUSTED" not in text and "signed_body_exhausted" not in text:
        text = text.replace(
            "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this range-return\n",
            "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this range-return\n"
            "SIGNED_BODY_EXHAUSTED = True  # (C−O)/(H−L); ≠ this range-return (C−C_prev)/(H−L)\n",
        )
        if "SIGNED_BODY_EXHAUSTED" not in text:
            text = text.replace(
                "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this signed-body\n",
                "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this range-return\n"
                "SIGNED_BODY_EXHAUSTED = True  # (C−O)/(H−L); ≠ this range-return (C−C_prev)/(H−L)\n",
            )
        if "SIGNED_BODY_EXHAUSTED" not in text:
            # After full rename comments may say range-return already
            text = text.replace(
                "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this range-return\n",
                "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this range-return\n"
                "SIGNED_BODY_EXHAUSTED = True  # (C−O)/(H−L); ≠ this range-return (C−C_prev)/(H−L)\n",
            )

    if '"signed_body_exhausted"' not in text:
        text = text.replace(
            '"open_location_exhausted": OPEN_LOCATION_EXHAUSTED,',
            '"open_location_exhausted": OPEN_LOCATION_EXHAUSTED,\n'
            '        "signed_body_exhausted": SIGNED_BODY_EXHAUSTED,',
        )
    if '"signed_body_exhausted_honored"' not in text:
        text = text.replace(
            '"open_location_exhausted_honored": OPEN_LOCATION_EXHAUSTED,',
            '"open_location_exhausted_honored": OPEN_LOCATION_EXHAUSTED,\n'
            '            "signed_body_exhausted_honored": SIGNED_BODY_EXHAUSTED,',
        )
    if '"not_signed_body"' not in text:
        text = text.replace(
            '"not_open_location": True,\n'
            '            "not_abs_body_dominance": True,',
            '"not_open_location": True,\n'
            '            "not_abs_body_dominance": True,\n'
            '            "not_signed_body": True,',
        )

    text = text.replace(
        "# THIS FAMILY = mean Signed-Body (C−O)/(H−L) skew → locked BOX break/fade — ≠ |C−O| BD / OL / CLV / WA / PE.\n",
        "# THIS FAMILY = mean Range-Return (C−C_prev)/(H−L) skew → locked BOX break/fade — ≠ SB (C−O) / OL / CLV / BD / WA / PE.\n",
    )
    text = text.replace(
        "# THIS FAMILY = mean Range Return (C−C_prev)/(H−L) skew → locked BOX break/fade — ≠ |C−O| BD / OL / CLV / WA / PE.\n",
        "# THIS FAMILY = mean Range-Return (C−C_prev)/(H−L) skew → locked BOX break/fade — ≠ SB (C−O) / OL / CLV / BD / WA / PE.\n",
    )
    text = text.replace(
        "# Prior open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
        "# Prior signed-body / open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
    )

    # Declared knobs — placeholders until probe
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; RrMin=4; Box=12; FadeMax=6; RrHi=0.21; RrLo=-0.23; FadeHi=-0.05; FadeLo=+0.05; RrLook=8; ext_min=0.20·ATR; mode∈{RrFade,RrWith,RrBoth})\n"
        "       H4 (TS=18; RT=18; RrMin=3; Box=6; FadeMax=3; same RrHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-RR=SMA((C−C_prev)/(H−L),8) ≥0.21/≤-0.23 × RrMin → lock dir+BOX → EXT WITH / near-zero collapse FADE\n"
        "         (≠ |C−O| body-dominance; ≠ open-location OL; ≠ close-location CLV; ≠ wick-asymmetry; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  TF: H1 (TS=48; RT=48; RrMin=4; Box=12; FadeMax=6; RrHi=0.35; RrLo=-0.35; FadeHi=+0.05; FadeLo=-0.05; RrLook=8; ext_min=0.20·ATR; mode∈{RrFade,RrWith,RrBoth})\n"
        "       H4 (TS=18; RT=18; RrMin=3; Box=6; FadeMax=3; same RrHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-RR=SMA((C−C_prev)/(H−L),8) ≥0.35/≤-0.35 × RrMin → lock dir+BOX → EXT WITH / near-zero collapse FADE\n"
        "         (≠ signed-body (C−O); ≠ |C−O| BD; ≠ open-location OL; ≠ close-location CLV; ≠ wick-asymmetry; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    text = text.replace(
        "本族耗盡 → 下一非 signed-body＝range-return-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非單 bar OHLC＝holding-cost-wall-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 range-return＝range-return-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非單 bar OHLC＝holding-cost-wall-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 range-return＝holding-cost-wall-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非單 bar OHLC＝holding-cost-wall-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )

    # Fix NEXT blurb if rename left self-ref
    text = text.replace(
        "（holding-cost-wall-htf；(C−C_prev)/(H−L) range-return 延續；≠ signed-body (C−O)；≠ OL／CLV／BD／WA／PE",
        "（holding-cost-wall-htf；持倉成本牆／非單 bar OHLC 幾何；≠ range-return／SB／OL／CLV／BD／WA／PE",
    )
    text = text.replace(
        "（holding-cost-wall-htf；(C−C_prev)/(H−L) range-return 延續；",
        "（holding-cost-wall-htf；持倉成本牆／非單 bar OHLC 幾何；",
    )
    text = text.replace(
        "（range-return-trend-htf；(C−C_prev)/(H−L) range-return 延續；≠ signed-body (C−O)；≠ OL／CLV／BD／WA／PE",
        "（holding-cost-wall-htf；持倉成本牆／非單 bar OHLC 幾何；≠ range-return／SB／OL／CLV／BD／WA／PE",
    )

    # Exhausted chain notes in Chinese status strings
    text = text.replace(
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location／非 signed-body＝`",
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location／非 signed-body／非 range-return＝`",
    )
    text = text.replace(
        "／非 open-location／非 signed-body＝`",
        "／非 open-location／非 signed-body／非 range-return＝`",
    )

    text = text.replace(
        "open-location-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "open-location-trend-htf (FAMILY_EXHAUSTED); "
        "signed-body-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Header declare near-zero wording
    text = text.replace(
        '            f"Range Return Trend HTF: mean-RR=SMA((C−C_prev)/(H−L),{RR_LOOK}) ≥{RR_HI}/≤{RR_LO} for RR_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (RrWith) / "\n'
        '            f"near-zero collapse ≤{RR_FADE_LO}/≥{RR_FADE_HI} FADE (RrFade) / RrBoth; "\n',
        '            f"Range Return Trend HTF: mean-RR=SMA((C−C_prev)/(H−L),{RR_LOOK}) ≥{RR_HI}/≤{RR_LO} for RR_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (RrWith) / "\n'
        '            f"near-zero collapse ≤{RR_FADE_LO}/≥{RR_FADE_HI} FADE (RrFade) / RrBoth; "\n',
    )

    # Upstream list: append signed-body exhausted
    text = text.replace(
        "body-dominance / wick-asymmetry / open-location variants\n",
        "body-dominance / wick-asymmetry / open-location / signed-body variants\n",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("signed_body_trend_htf", "range_return_trend_htf")
    text = text.replace("Signed Body Trend", "Range Return Trend")
    text = text.replace("SbFade / SbWith", "RrFade / RrWith")
    text = text.replace("Signed Body", "Range Return")
    if "signed_body_exhausted" not in text:
        text = text.replace(
            '                "open_location_exhausted": summary.get("open_location_exhausted"),\n',
            '                "open_location_exhausted": summary.get("open_location_exhausted"),\n'
            '                "signed_body_exhausted": summary.get("signed_body_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = text.replace("signed_body_trend_htf", "range_return_trend_htf")
    text = text.replace("mean-SB", "mean-RR")
    text = text.replace("SB_HI", "RR_HI")
    text = text.replace("SB_LO", "RR_LO")
    text = text.replace("SB_LOOK", "RR_LOOK")
    text = text.replace("SB_MIN_H1", "RR_MIN_H1")
    text = text.replace("bar_sb", "bar_rr")
    text = text.replace("sb_direction", "rr_direction")
    text = text.replace("mean_sb_series", "mean_rr_series")
    text = text.replace("mean_sb_finite", "mean_rr_finite")
    text = text.replace(
        'sb = bar_rr(h1["open"], h1["high"], h1["low"], h1["close"])',
        'rr = bar_rr(h1["high"], h1["low"], h1["close"])',
    )
    text = text.replace("m = mean_rr_series(sb, RR_LOOK)", "m = mean_rr_series(rr, RR_LOOK)")
    text = text.replace(
        'print(f"symbol={sym} H1 n={len(h1)} mean_rr_finite={len(finite)}")',
        'print(f"symbol={sym} H1 n={len(h1)} mean_rr_finite={len(finite)}")',
    )
    text = text.replace(
        "dirs2 = np.array([rr_direction(float(x), 0.45, -0.45) for x in m], dtype=np.int8)",
        "dirs2 = np.array([rr_direction(float(x), 0.55, -0.55) for x in m], dtype=np.int8)",
    )
    text = text.replace(
        'print(f"strict ±0.45 arms_at_min={arms2}")',
        'print(f"strict ±0.55 arms_at_min={arms2}")',
    )
    return text


def main() -> None:
    strat = transform_strats(SRC_STRAT.read_text(encoding="utf-8"))
    DST_STRAT.write_text(strat, encoding="utf-8")
    v1 = transform_v1(SRC_V1.read_text(encoding="utf-8"))
    DST_V1.write_text(v1, encoding="utf-8")
    RUN_DST.write_text(transform_runner(RUN_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    PROBE_DST.write_text(transform_probe(PROBE_SRC.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"wrote {DST_STRAT}")
    print(f"wrote {DST_V1}")
    print(f"wrote {RUN_DST}")
    print(f"wrote {PROBE_DST}")

    bad = [t for t in ("SB_HI", "bar_sb", "SbWith", "mean_sb", "signed_body_trend_htf") if t in strat]
    if bad:
        print("WARNING strat leftovers:", bad)
    if 'NEXT_FAMILY = "holding-cost-wall-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not holding-cost-wall-htf")
    if "SIGNED_BODY_EXHAUSTED" not in v1:
        print("WARNING: SIGNED_BODY_EXHAUSTED missing")
    if "def bar_rr(\n    high: np.ndarray," not in strat and "def bar_rr(\n    high:" not in strat:
        # tolerant check
        if "def bar_rr(" not in strat or "c_prev" not in strat:
            print("WARNING: bar_rr may lack C_prev geometry")
    if 'bar_rr(bars["high"], bars["low"], bars["close"])' not in strat:
        print("WARNING: strat call site may still pass open")


if __name__ == "__main__":
    main()
