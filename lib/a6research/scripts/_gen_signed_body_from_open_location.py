"""One-shot: generate signed_body_trend_htf_* from open-location templates.

Geometry change: SB=(C−O)/(H−L) ∈ [-1,1] instead of OL=(O−L)/(H−L) ∈ [0,1].
Dual-band HI/LO/FADE kept (signed around 0). ≠ |C−O| body-dominance.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRAT = REPO / "lib" / "a6research" / "open_location_trend_htf_strats_v1.py"
DST_STRAT = REPO / "lib" / "a6research" / "signed_body_trend_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "open_location_trend_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "signed_body_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_open_location_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_signed_body_trend_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_ol_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_sb_freq.py"


def transform_strats(text: str) -> str:
    repls = [
        ("open_location_trend_htf", "signed_body_trend_htf"),
        ("open-location-trend-htf", "signed-body-trend-htf"),
        ("Open Location Trend", "Signed Body Trend"),
        ("open-location trend", "signed-body trend"),
        ("Open-location", "Signed-body"),
        ("OPEN_LOCATION_TREND_HTF", "SIGNED_BODY_TREND_HTF"),
        ("OlWith", "SbWith"),
        ("OlFade", "SbFade"),
        ("OlBoth", "SbBoth"),
        ("OL_HI", "SB_HI"),
        ("OL_LO", "SB_LO"),
        ("OL_FADE_HI", "SB_FADE_HI"),
        ("OL_FADE_LO", "SB_FADE_LO"),
        ("OL_LOOK", "SB_LOOK"),
        ("OL_MIN_H1", "SB_MIN_H1"),
        ("OL_MIN_H4", "SB_MIN_H4"),
        ("ol_hi", "sb_hi"),
        ("ol_lo", "sb_lo"),
        ("ol_fade_hi", "sb_fade_hi"),
        ("ol_fade_lo", "sb_fade_lo"),
        ("ol_look", "sb_look"),
        ("ol_min", "sb_min"),
        ("ol_streak", "sb_streak"),
        ("mean_ol", "mean_sb"),
        ("bar_ol", "bar_sb"),
        ("raw_ol", "raw_sb"),
        ("mol", "msb"),
        ("OL", "SB"),
        ("ol", "sb"),
        ("Open Location Value", "Signed Body"),
        ("(O − L) / (H − L)", "(C − O) / (H − L)"),
        ("(O−L)/(H−L)", "(C−O)/(H−L)"),
        ("opens near highs", "closes above opens (bull body)"),
        ("open mid-range", "near-zero body"),
        ("mid-range open", "near-zero body"),
        ("Skewed-SB WITH: close beyond", "Skewed-SB WITH: close beyond"),
        (
            "≠ close-location-trend / wick-asymmetry / body-dominance / path-efficiency-trend",
            "≠ open-location-trend / close-location-trend / wick-asymmetry / body-dominance |C−O| / path-efficiency-trend",
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Core geometry: (C−O)/(H−L) — needs open AND close
    text = text.replace(
        "def bar_sb(open_: np.ndarray, high: np.ndarray, low: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Signed Body: (C−O)/(H−L) ∈ [-1,1]; NaN if range≤0."""\n'
        "    o = np.asarray(open_, dtype=np.float64)\n"
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(o), np.nan, dtype=np.float64)\n"
        "    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & (rng > 0)\n"
        "    out[ok] = (o[ok] - lo[ok]) / rng[ok]\n"
        "    return out\n",
        "def bar_sb(open_: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Signed Body: (C−O)/(H−L) ∈ [-1,1]; NaN if range≤0. ≠ |C−O| BD."""\n'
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
        "    return out\n",
    )
    # If docstring still says Open Location after partial rename path:
    text = text.replace(
        "def bar_sb(open_: np.ndarray, high: np.ndarray, low: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Open Location Value: (C−O)/(H−L) ∈ [0,1]; NaN if range≤0."""\n'
        "    o = np.asarray(open_, dtype=np.float64)\n"
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(o), np.nan, dtype=np.float64)\n"
        "    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & (rng > 0)\n"
        "    out[ok] = (o[ok] - lo[ok]) / rng[ok]\n"
        "    return out\n",
        "def bar_sb(open_: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Signed Body: (C−O)/(H−L) ∈ [-1,1]; NaN if range≤0. ≠ |C−O| BD."""\n'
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
        "    return out\n",
    )

    # Docstring range note
    text = text.replace(
        "  - Per-bar SB = (C − O) / (H − L) ∈ [0, 1] (NaN if H≤L). ≠ CLV=(C−L)/(H−L).\n",
        "  - Per-bar SB = (C − O) / (H − L) ∈ [-1, 1] (NaN if H≤L). ≠ |C−O| BD; ≠ OL; ≠ CLV.\n",
    )
    text = text.replace(
        "  - Per-bar SB = (C − O) / (H − L) ∈ [0, 1] (NaN if H≤L). ≠ CLV=(C−O)/(H−L).\n",
        "  - Per-bar SB = (C − O) / (H − L) ∈ [-1, 1] (NaN if H≤L). ≠ |C−O| BD; ≠ OL; ≠ CLV.\n",
    )

    # Assert geometry: bull body → SB≈+0.8; bear → −0.8; doji → ~0
    text = text.replace(
        "    # Synthetic: closes above opens (bull body) → SB≈0.9\n"
        "    open_ = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    sb = bar_sb(open_, high, low)\n",
        "    # Synthetic: bull bodies → SB≈+0.8\n"
        "    open_ = np.array([1.01, 1.11, 1.21, 1.31, 1.41, 1.51], dtype=np.float64)\n"
        "    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    sb = bar_sb(open_, high, low, close)\n",
    )
    text = text.replace(
        "    # Synthetic: closes above opens (bull body) → SB≈1\n"
        "    open_ = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    sb = bar_sb(open_, high, low)\n",
        "    # Synthetic: bull bodies → SB≈+0.8\n"
        "    open_ = np.array([1.01, 1.11, 1.21, 1.31, 1.41, 1.51], dtype=np.float64)\n"
        "    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    sb = bar_sb(open_, high, low, close)\n",
    )
    # Fallback if comment still OL-flavored after rename of ≈0.9
    if "bar_sb(open_, high, low)\n" in text and "bar_sb(open_, high, low, close)" not in text:
        text = text.replace(
            "    sb = bar_sb(open_, high, low)\n",
            "    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
            "    sb = bar_sb(open_, high, low, close)\n",
        )

    text = text.replace(
        "    if not np.allclose(sb, 0.9, atol=1e-9):\n"
        '        raise RuntimeError(f"SB near-high failed: {sb}")\n'
        "    m = mean_sb_series(sb, look=3)\n"
        "    if not (np.isfinite(m[4]) and abs(float(m[4]) - 0.9) < 1e-9):\n"
        '        raise RuntimeError(f"mean SB failed: {m[4]}")\n'
        "    if sb_direction(0.90, SB_HI, SB_LO) != 1:\n"
        '        raise RuntimeError("high SB must be bull")\n'
        "    if sb_direction(0.10, SB_HI, SB_LO) != -1:\n"
        '        raise RuntimeError("low SB must be bear")\n'
        "    if sb_direction(0.50, SB_HI, SB_LO) != 0:\n"
        '        raise RuntimeError("mid SB must be neutral")\n'
        "    if not is_skewed(0.70, SB_HI, SB_LO):\n"
        '        raise RuntimeError("SB≥HI must count as skewed")\n'
        "    if is_skewed(0.50, SB_HI, SB_LO):\n"
        '        raise RuntimeError("mid SB must not count as skewed")\n'
        "    if not is_collapsed(0.40, 1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("bull arm + SB≤FADE_LO must collapse")\n'
        "    if not is_collapsed(0.60, -1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("bear arm + SB≥FADE_HI must collapse")\n'
        "    if is_collapsed(0.70, 1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("still-bull SB must not collapse")\n',
        "    if not np.allclose(sb, 0.8, atol=1e-9):\n"
        '        raise RuntimeError(f"bull SB failed: {sb}")\n'
        "    m = mean_sb_series(sb, look=3)\n"
        "    if not (np.isfinite(m[4]) and abs(float(m[4]) - 0.8) < 1e-9):\n"
        '        raise RuntimeError(f"mean SB failed: {m[4]}")\n'
        "    # Bear bodies → SB≈−0.8\n"
        "    open_b = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    close_b = np.array([1.01, 1.11, 1.21, 1.31, 1.41, 1.51], dtype=np.float64)\n"
        "    sb_b = bar_sb(open_b, high, low, close_b)\n"
        "    if not np.allclose(sb_b, -0.8, atol=1e-9):\n"
        '        raise RuntimeError(f"bear SB failed: {sb_b}")\n'
        "    # Prove ≠ |C−O| BD: signed keeps direction; abs would lose sign\n"
        "    if float(np.mean(np.abs(sb_b))) <= 0:\n"
        '        raise RuntimeError("abs body must be positive")\n'
        "    if sb_direction(0.40, SB_HI, SB_LO) != 1:\n"
        '        raise RuntimeError("high +SB must be bull")\n'
        "    if sb_direction(-0.40, SB_HI, SB_LO) != -1:\n"
        '        raise RuntimeError("low −SB must be bear")\n'
        "    if sb_direction(0.0, SB_HI, SB_LO) != 0:\n"
        '        raise RuntimeError("zero SB must be neutral")\n'
        "    if not is_skewed(0.40, SB_HI, SB_LO):\n"
        '        raise RuntimeError("SB≥HI must count as skewed")\n'
        "    if is_skewed(0.0, SB_HI, SB_LO):\n"
        '        raise RuntimeError("zero SB must not count as skewed")\n'
        "    if not is_collapsed(-0.05, 1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("bull arm + SB≤FADE_LO must collapse")\n'
        "    if not is_collapsed(0.05, -1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("bear arm + SB≥FADE_HI must collapse")\n'
        "    if is_collapsed(0.40, 1, SB_FADE_HI, SB_FADE_LO):\n"
        '        raise RuntimeError("still-bull SB must not collapse")\n',
    )

    # Mid doji assert block from OL mid open
    text = text.replace(
        "    mid_o = np.array([1.05], dtype=np.float64)\n"
        "    mid_h = np.array([1.10], dtype=np.float64)\n"
        "    mid_l = np.array([1.00], dtype=np.float64)\n"
        "    mid = bar_sb(mid_o, mid_h, mid_l)\n",
        "    mid_o = np.array([1.05], dtype=np.float64)\n"
        "    mid_c = np.array([1.05], dtype=np.float64)\n"
        "    mid_h = np.array([1.10], dtype=np.float64)\n"
        "    mid_l = np.array([1.00], dtype=np.float64)\n"
        "    mid = bar_sb(mid_o, mid_h, mid_l, mid_c)\n",
    )

    # Strategy call site
    text = text.replace(
        '    raw_sb = bar_sb(bars["open"], bars["high"], bars["low"])\n',
        '    raw_sb = bar_sb(bars["open"], bars["high"], bars["low"], bars["close"])\n',
    )

    # Prove ≠ OL / BD
    text = text.replace(
        "    # Prove ≠ close-location CLV: open mid-range → OL=0.5 even if close≠mid.\n"
        "    # Prove ≠ path-efficiency / wick-asymmetry / body-dominance — geometry uses OL only.\n"
        "    # Bar with open mid-range → OL=0.5 regardless of prior path.\n",
        "    # Prove ≠ open-location OL / close-location CLV / |C−O| BD — geometry uses signed (C−O)/(H−L).\n"
        "    # Doji (C=O) → SB=0 even if open/close location in range is extreme.\n",
    )
    text = text.replace(
        "    # Prove ≠ close-location CLV: open mid-range → SB=0.5 even if close≠mid.\n"
        "    # Prove ≠ path-efficiency / wick-asymmetry / body-dominance — geometry uses SB only.\n"
        "    # Bar with open mid-range → SB=0.5 regardless of prior path.\n",
        "    # Prove ≠ open-location OL / close-location CLV / |C−O| BD — geometry uses signed (C−O)/(H−L).\n"
        "    # Doji (C=O) → SB=0 even if open/close location in range is extreme.\n",
    )

    # Locked constants: signed dual-band placeholders (probe may refine)
    # After rename OL_HI=0.65 etc became SB_HI=0.65 — wrong for signed ∈[-1,1].
    text = text.replace(
        "# SB_HI/LO locked from structural frequency on EURUSD H1 look=8\n"
        "# (p90≈0.6515 / p10≈0.3616 → HI=0.65 LO=0.36 reachable streak). NOT OOS-tuned.\n"
        "SB_HI = 0.65\n"
        "SB_LO = 0.36\n"
        "SB_FADE_HI = 0.55\n"
        "SB_FADE_LO = 0.45\n",
        "# SB_HI/LO locked from structural frequency on EURUSD H1 look=8\n"
        "# (signed body; placeholders until probe freezes). NOT OOS-tuned.\n"
        "SB_HI = 0.35\n"
        "SB_LO = -0.35\n"
        "SB_FADE_HI = 0.10\n"
        "SB_FADE_LO = -0.10\n",
    )

    # Frozen assert constants at end of geometry assert
    text = text.replace(
        "    if abs(SB_HI - 0.65) > 1e-12:\n",
        "    if abs(SB_HI - 0.35) > 1e-12:\n",
    )
    text = text.replace(
        "    if abs(SB_LO - 0.36) > 1e-12:\n",
        "    if abs(SB_LO - (-0.35)) > 1e-12:\n",
    )
    text = text.replace(
        "    if abs(SB_FADE_HI - 0.55) > 1e-12:\n",
        "    if abs(SB_FADE_HI - 0.10) > 1e-12:\n",
    )
    text = text.replace(
        "    if abs(SB_FADE_LO - 0.45) > 1e-12:\n",
        "    if abs(SB_FADE_LO - (-0.10)) > 1e-12:\n",
    )

    if "False,  # open_location\n" not in text:
        text = text.replace(
            "        False,  # close_location\n"
            "        False,  # body_dominance\n"
            "        False,  # wick_asymmetry\n"
            "        False,  # volatility_compression\n",
            "        False,  # open_location\n"
            "        False,  # close_location\n"
            "        False,  # body_dominance_abs\n"
            "        False,  # wick_asymmetry\n"
            "        False,  # path_efficiency\n"
            "        False,  # volatility_compression\n",
        )

    return text


def transform_v1(text: str) -> str:
    repls = [
        ("open_location_trend_htf", "signed_body_trend_htf"),
        ("open-location-trend-htf", "signed-body-trend-htf"),
        ("OPEN_LOCATION_TREND_HTF", "SIGNED_BODY_TREND_HTF"),
        ("Open Location Trend", "Signed Body Trend"),
        ("open location trend", "signed body trend"),
        ("OlWith", "SbWith"),
        ("OlFade", "SbFade"),
        ("OlBoth", "SbBoth"),
        ("OPENLOCHTF", "SIGNEDBODYHTF"),
        ("THICK_EDGE_OPEN_LOCATION_TREND", "THICK_EDGE_SIGNED_BODY_TREND"),
        ("thick_edge_open_location_trend", "thick_edge_signed_body_trend"),
        ("uses_open_location_trend", "uses_signed_body_trend"),
        ("uses_open_location", "uses_signed_body"),
        ("uses_mean_ol", "uses_mean_sb"),
        ("assert_open_location_trend_htf_geometry", "assert_signed_body_trend_htf_geometry"),
        ("register_open_location_trend_htf_runners", "register_signed_body_trend_htf_runners"),
        ("open_location_value_trend", "signed_body_value_trend"),
        ("Open-location OL Trend HTF", "Signed-body (C−O)/(H−L) Trend HTF"),
        ("mean_ol_skew_with_fade", "mean_sb_skew_with_fade"),
        ("OL_HI", "SB_HI"),
        ("OL_LO", "SB_LO"),
        ("OL_FADE_HI", "SB_FADE_HI"),
        ("OL_FADE_LO", "SB_FADE_LO"),
        ("OL_LOOK", "SB_LOOK"),
        ("OL_MIN_H1", "SB_MIN_H1"),
        ("OL_MIN_H4", "SB_MIN_H4"),
        ("ol_hi", "sb_hi"),
        ("ol_lo", "sb_lo"),
        ("ol_fade_hi", "sb_fade_hi"),
        ("ol_fade_lo", "sb_fade_lo"),
        ("ol_look", "sb_look"),
        ("ol_min_bars", "sb_min_bars"),
        ("Omin", "Smin"),
        ("mean-OL", "mean-SB"),
        ("SMA((O−L)/(H−L)", "SMA((C−O)/(H−L)"),
        ("SMA(OL,", "SMA(SB,"),
        ("OlMin", "SbMin"),
        ("OlHi", "SbHi"),
        ("OlLo", "SbLo"),
        ("OlLook", "SbLook"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after signed-body — shortest unused candle-microstructure layer
    text = text.replace(
        'NEXT_FAMILY = "signed-body-trend-htf"',
        'NEXT_FAMILY = "range-return-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "signed-body-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "range-return-trend-htf"',
    )

    if "OPEN_LOCATION_EXHAUSTED" not in text:
        text = text.replace(
            "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this open-location\n",
            "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this signed-body\n"
            "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this signed-body\n",
        )
        if "OPEN_LOCATION_EXHAUSTED" not in text:
            text = text.replace(
                "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this signed-body\n",
                "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this signed-body\n"
                "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this signed-body\n",
            )
            if "OPEN_LOCATION_EXHAUSTED" not in text:
                text = text.replace(
                    "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this open-location\n"
                    "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this open-location\n",
                    "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this signed (C−O)/(H−L)\n"
                    "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this signed-body\n"
                    "OPEN_LOCATION_EXHAUSTED = True  # (O−L)/(H−L); ≠ this signed-body\n",
                )

    # Fix BD comment after rename path
    text = text.replace(
        "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this open-location\n",
        "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this signed (C−O)/(H−L)\n",
    )
    text = text.replace(
        "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV (C−L)/(H−L); ≠ this open-location\n",
        "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV (C−L)/(H−L); ≠ this signed-body\n",
    )
    text = text.replace(
        "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-OL\n",
        "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-SB\n",
    )
    text = text.replace(
        "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-SB\n",
        "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-SB\n",
    )

    if '"open_location_exhausted"' not in text:
        text = text.replace(
            '"wick_asymmetry_exhausted": WICK_ASYMMETRY_EXHAUSTED,',
            '"wick_asymmetry_exhausted": WICK_ASYMMETRY_EXHAUSTED,\n'
            '        "open_location_exhausted": OPEN_LOCATION_EXHAUSTED,',
        )
    if '"open_location_exhausted_honored"' not in text:
        text = text.replace(
            '"wick_asymmetry_exhausted_honored": WICK_ASYMMETRY_EXHAUSTED,',
            '"wick_asymmetry_exhausted_honored": WICK_ASYMMETRY_EXHAUSTED,\n'
            '            "open_location_exhausted_honored": OPEN_LOCATION_EXHAUSTED,',
        )
    if '"not_open_location"' not in text:
        text = text.replace(
            '"not_wick_asymmetry": True,',
            '"not_wick_asymmetry": True,\n'
            '            "not_open_location": True,\n'
            '            "not_abs_body_dominance": True,',
        )

    text = text.replace(
        "# THIS FAMILY = mean Open-Location (O−L)/(H−L) skew → locked BOX break/fade — distinct from CLV/BD/WA/PE.\n",
        "# THIS FAMILY = mean Signed-Body (C−O)/(H−L) skew → locked BOX break/fade — ≠ |C−O| BD / OL / CLV / WA / PE.\n",
    )
    text = text.replace(
        "# Prior wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
        "# Prior open-location / wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
    )

    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location / body-dominance / wick-asymmetry variants\n",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location / body-dominance / wick-asymmetry / open-location variants\n",
    )

    # Declared knobs docstring (signed)
    text = text.replace(
        "  Family: signed-body-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; SbMin=4; Box=12; FadeMax=6; OlHi=0.65; OlLo=0.36; FadeHi=0.55; FadeLo=0.45; OlLook=8; ext_min=0.20·ATR; mode∈{SbFade,SbWith,SbBoth})\n"
        "       H4 (TS=18; RT=18; SbMin=3; Box=6; FadeMax=3; same OlHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-SB=SMA((C−O)/(H−L),8) ≥0.65/≤0.36 × SbMin → lock dir+BOX → EXT WITH / mid-band collapse FADE\n"
        "         (≠ close-location CLV; ≠ wick-asymmetry; ≠ body-dominance; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  Family: signed-body-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; SbMin=4; Box=12; FadeMax=6; SbHi=0.35; SbLo=-0.35; FadeHi=0.10; FadeLo=-0.10; SbLook=8; ext_min=0.20·ATR; mode∈{SbFade,SbWith,SbBoth})\n"
        "       H4 (TS=18; RT=18; SbMin=3; Box=6; FadeMax=3; same SbHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-SB=SMA((C−O)/(H−L),8) ≥0.35/≤-0.35 × SbMin → lock dir+BOX → EXT WITH / near-zero collapse FADE\n"
        "         (≠ |C−O| body-dominance; ≠ open-location OL; ≠ close-location CLV; ≠ wick-asymmetry; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )
    # Also catch if OlHi already remapped partially
    text = text.replace(
        "  TF: H1 (TS=48; RT=48; SbMin=4; Box=12; FadeMax=6; SbHi=0.65; SbLo=0.36; FadeHi=0.55; FadeLo=0.45; SbLook=8; ext_min=0.20·ATR; mode∈{SbFade,SbWith,SbBoth})\n"
        "       H4 (TS=18; RT=18; SbMin=3; Box=6; FadeMax=3; same SbHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-SB=SMA((C−O)/(H−L),8) ≥0.65/≤0.36 × SbMin → lock dir+BOX → EXT WITH / mid-band collapse FADE\n"
        "         (≠ close-location CLV; ≠ wick-asymmetry; ≠ body-dominance; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  TF: H1 (TS=48; RT=48; SbMin=4; Box=12; FadeMax=6; SbHi=0.35; SbLo=-0.35; FadeHi=0.10; FadeLo=-0.10; SbLook=8; ext_min=0.20·ATR; mode∈{SbFade,SbWith,SbBoth})\n"
        "       H4 (TS=18; RT=18; SbMin=3; Box=6; FadeMax=3; same SbHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-SB=SMA((C−O)/(H−L),8) ≥0.35/≤-0.35 × SbMin → lock dir+BOX → EXT WITH / near-zero collapse FADE\n"
        "         (≠ |C−O| body-dominance; ≠ open-location OL; ≠ close-location CLV; ≠ wick-asymmetry; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    text = text.replace(
        "本族耗盡 → 下一非 open-location＝signed-body-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 signed-body＝range-return-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 signed-body＝signed-body-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 signed-body＝range-return-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（signed-body-trend-htf；",
        "（range-return-trend-htf；",
    )
    text = text.replace(
        "（range-return-trend-htf；signed body (C−O)/(H−L) 延續；≠ open-location OL；≠ body-dominance |C−O|；≠ close-location CLV；≠ wick-asymmetry；≠ path-efficiency",
        "（range-return-trend-htf；(C−C_prev)/(H−L) range-return 延續；≠ signed-body (C−O)；≠ OL／CLV／BD／WA／PE",
    )
    text = text.replace(
        "（range-return-trend-htf；signed body (C−O)/(H−L) 延續；",
        "（range-return-trend-htf；(C−C_prev)/(H−L) range-return 延續；",
    )

    text = text.replace(
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "body-dominance-trend-htf (FAMILY_EXHAUSTED); "
        "wick-asymmetry-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "body-dominance-trend-htf (FAMILY_EXHAUSTED); "
        "wick-asymmetry-trend-htf (FAMILY_EXHAUSTED); "
        "open-location-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    text = text.replace(
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location＝`",
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location／非 signed-body＝`",
    )

    # Header declare — signed numbers
    text = text.replace(
        '            f"Signed Body Trend HTF: mean-SB=SMA((C−O)/(H−L),{SB_LOOK}) ≥{SB_HI}/≤{SB_LO} for SB_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (SbWith) / "\n'
        '            f"mid-band collapse ≤{SB_FADE_LO}/≥{SB_FADE_HI} FADE (SbFade) / SbBoth; "\n',
        '            f"Signed Body Trend HTF: mean-SB=SMA((C−O)/(H−L),{SB_LOOK}) ≥{SB_HI}/≤{SB_LO} for SB_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (SbWith) / "\n'
        '            f"near-zero collapse ≤{SB_FADE_LO}/≥{SB_FADE_HI} FADE (SbFade) / SbBoth; "\n',
    )

    text = text.replace(
        "mean-SB (SMA((C−O)/(H−L),{SB_LOOK})≥{SB_HI}/≤{SB_LO} ×{spec['sb_min_bars']}) → box{spec['box_n']} WITH / mid-band collapse FADE ",
        "mean-SB (SMA((C−O)/(H−L),{SB_LOOK})≥{SB_HI}/≤{SB_LO} ×{spec['sb_min_bars']}) → box{spec['box_n']} WITH / near-zero collapse FADE ",
    )

    # TF_SPECS defaults if still positive LO from OL
    text = text.replace('"sb_hi": SB_HI,', '"sb_hi": SB_HI,')  # noop keep
    return text


def transform_runner(text: str) -> str:
    text = text.replace("open_location_trend_htf", "signed_body_trend_htf")
    text = text.replace("Open Location Trend", "Signed Body Trend")
    text = text.replace("OlFade / OlWith", "SbFade / SbWith")
    text = text.replace("Open Location", "Signed Body")
    if "open_location_exhausted" not in text:
        text = text.replace(
            '                "wick_asymmetry_exhausted": summary.get("wick_asymmetry_exhausted"),\n',
            '                "wick_asymmetry_exhausted": summary.get("wick_asymmetry_exhausted"),\n'
            '                "open_location_exhausted": summary.get("open_location_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = text.replace("open_location_trend_htf", "signed_body_trend_htf")
    text = text.replace("mean-OL", "mean-SB")
    text = text.replace("mean-SB", "mean-SB")
    text = text.replace("OL_HI", "SB_HI")
    text = text.replace("OL_LO", "SB_LO")
    text = text.replace("OL_LOOK", "SB_LOOK")
    text = text.replace("OL_MIN_H1", "SB_MIN_H1")
    text = text.replace("bar_ol", "bar_sb")
    text = text.replace("ol_direction", "sb_direction")
    text = text.replace("mean_ol_series", "mean_sb_series")
    text = text.replace("mean_ol_finite", "mean_sb_finite")
    text = text.replace(
        'ol = bar_sb(h1["open"], h1["high"], h1["low"])',
        'sb = bar_sb(h1["open"], h1["high"], h1["low"], h1["close"])',
    )
    text = text.replace(
        "m = mean_sb_series(ol, SB_LOOK)",
        "m = mean_sb_series(sb, SB_LOOK)",
    )
    text = text.replace(
        'print(f"symbol={sym} H1 n={len(h1)} mean_sb_finite={len(finite)}")',
        'print(f"symbol={sym} H1 n={len(h1)} mean_sb_finite={len(finite)}")\n'
        '    print(f"|mean| p90={float(np.quantile(np.abs(finite), 0.90)):.4f} '
        'p10_signed={float(np.quantile(finite, 0.10)):.4f} '
        'p90_signed={float(np.quantile(finite, 0.90)):.4f}")',
    )
    # Also try abs-mean arms helper print already there via HI/LO
    text = text.replace(
        "dirs2 = np.array([sb_direction(float(x), 0.70, 0.30) for x in m], dtype=np.int8)",
        "dirs2 = np.array([sb_direction(float(x), 0.45, -0.45) for x in m], dtype=np.int8)",
    )
    text = text.replace(
        'print(f"strict 0.70/0.30 arms_at_min={arms2}")',
        'print(f"strict ±0.45 arms_at_min={arms2}")',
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

    bad_strat = [
        t
        for t in ("OL_HI", "bar_ol", "OlWith", "mean_ol", "ol_hi", 'bar_sb(bars["open"], bars["high"], bars["low"])\n')
        if t in strat
    ]
    bad_v1 = [t for t in ("OL_HI", "OlWith", "signed-body-trend-htf", "OPENLOCHTF") if t in v1 and t != "signed-body-trend-htf"]
    # NEXT should be range-return; FAMILY name may still contain signed-body
    if bad_strat:
        print("WARNING strat leftovers:", bad_strat)
    if 'NEXT_FAMILY = "range-return-trend-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not range-return")
    if "OPEN_LOCATION_EXHAUSTED" not in v1:
        print("WARNING: OPEN_LOCATION_EXHAUSTED missing")
    if 'bars["close"]' not in strat:
        print("WARNING: strat may not pass close to bar_sb")
    if "def bar_sb(open_: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray)" not in strat:
        print("WARNING: bar_sb signature missing close")


if __name__ == "__main__":
    main()
