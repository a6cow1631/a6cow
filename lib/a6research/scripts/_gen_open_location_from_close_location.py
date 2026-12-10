"""One-shot: generate open_location_trend_htf_* from close-location templates.

Geometry change: OL=(O−L)/(H−L) instead of CLV=(C−L)/(H−L). Dual-band HI/LO/FADE kept.
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SRC_STRAT = REPO / "lib" / "a6research" / "close_location_trend_htf_strats_v1.py"
DST_STRAT = REPO / "lib" / "a6research" / "open_location_trend_htf_strats_v1.py"
SRC_V1 = REPO / "lib" / "a6research" / "close_location_trend_htf_v1.py"
DST_V1 = REPO / "lib" / "a6research" / "open_location_trend_htf_v1.py"
RUN_SRC = REPO / "lib" / "a6research" / "scripts" / "run_close_location_trend_htf_v1.py"
RUN_DST = REPO / "lib" / "a6research" / "scripts" / "run_open_location_trend_htf_v1.py"
PROBE_SRC = REPO / "lib" / "a6research" / "scripts" / "_probe_clv_freq.py"
PROBE_DST = REPO / "lib" / "a6research" / "scripts" / "_probe_ol_freq.py"


def transform_strats(text: str) -> str:
    repls = [
        ("close_location_trend_htf", "open_location_trend_htf"),
        ("close-location-trend-htf", "open-location-trend-htf"),
        ("Close Location Trend", "Open Location Trend"),
        ("close-location trend", "open-location trend"),
        ("Close-location", "Open-location"),
        ("CLOSE_LOCATION_TREND_HTF", "OPEN_LOCATION_TREND_HTF"),
        ("ClWith", "OlWith"),
        ("ClFade", "OlFade"),
        ("ClBoth", "OlBoth"),
        ("CLV_HI", "OL_HI"),
        ("CLV_LO", "OL_LO"),
        ("CLV_FADE_HI", "OL_FADE_HI"),
        ("CLV_FADE_LO", "OL_FADE_LO"),
        ("CLV_LOOK", "OL_LOOK"),
        ("CLV_MIN_H1", "OL_MIN_H1"),
        ("CLV_MIN_H4", "OL_MIN_H4"),
        ("clv_hi", "ol_hi"),
        ("clv_lo", "ol_lo"),
        ("clv_fade_hi", "ol_fade_hi"),
        ("clv_fade_lo", "ol_fade_lo"),
        ("clv_look", "ol_look"),
        ("clv_min", "ol_min"),
        ("clv_streak", "ol_streak"),
        ("mean_clv", "mean_ol"),
        ("bar_clv", "bar_ol"),
        ("raw_clv", "raw_ol"),
        ("mclv", "mol"),
        ("CLV", "OL"),
        ("clv", "ol"),
        ("Close Location Value", "Open Location Value"),
        ("(C − L) / (H − L)", "(O − L) / (H − L)"),
        ("(C−L)/(H−L)", "(O−L)/(H−L)"),
        ("closes near highs", "opens near highs"),
        ("close mid-range", "open mid-range"),
        ("mid-range close", "mid-range open"),
        ("Skewed-CLV WITH: close beyond", "Skewed-OL WITH: close beyond"),
        ("≠ path-efficiency-trend", "≠ close-location-trend / wick-asymmetry / body-dominance / path-efficiency-trend"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Core geometry: use open array, not close
    text = text.replace(
        "def bar_ol(close: np.ndarray, high: np.ndarray, low: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Open Location Value: (O−L)/(H−L) ∈ [0,1]; NaN if range≤0."""\n'
        "    c = np.asarray(close, dtype=np.float64)\n"
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(c), np.nan, dtype=np.float64)\n"
        "    ok = np.isfinite(c) & np.isfinite(h) & np.isfinite(lo) & (rng > 0)\n"
        "    out[ok] = (c[ok] - lo[ok]) / rng[ok]\n"
        "    return out\n",
        "def bar_ol(open_: np.ndarray, high: np.ndarray, low: np.ndarray) -> np.ndarray:\n"
        '    """Per-bar Open Location Value: (O−L)/(H−L) ∈ [0,1]; NaN if range≤0."""\n'
        "    o = np.asarray(open_, dtype=np.float64)\n"
        "    h = np.asarray(high, dtype=np.float64)\n"
        "    lo = np.asarray(low, dtype=np.float64)\n"
        "    rng = h - lo\n"
        "    out = np.full(len(o), np.nan, dtype=np.float64)\n"
        "    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(lo) & (rng > 0)\n"
        "    out[ok] = (o[ok] - lo[ok]) / rng[ok]\n"
        "    return out\n",
    )

    # Assert geometry synthetic: open near high → OL≈0.9
    text = text.replace(
        "    # Synthetic: opens near highs → OL≈1\n"
        "    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    ol = bar_ol(close, high, low)\n",
        "    # Synthetic: opens near highs → OL≈0.9\n"
        "    open_ = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    ol = bar_ol(open_, high, low)\n",
    )
    # If first replace didn't catch (comment still says closes):
    text = text.replace(
        "    # Synthetic: opens near highs → OL≈1\n"
        "    close = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    ol = bar_ol(close, high, low)\n",
        "    # Synthetic: opens near highs → OL≈0.9\n"
        "    open_ = np.array([1.09, 1.19, 1.29, 1.39, 1.49, 1.59], dtype=np.float64)\n"
        "    high = np.array([1.10, 1.20, 1.30, 1.40, 1.50, 1.60], dtype=np.float64)\n"
        "    low = np.array([1.00, 1.10, 1.20, 1.30, 1.40, 1.50], dtype=np.float64)\n"
        "    ol = bar_ol(open_, high, low)\n",
    )

    text = text.replace(
        "    mid_c = np.array([1.05], dtype=np.float64)\n"
        "    mid_h = np.array([1.10], dtype=np.float64)\n"
        "    mid_l = np.array([1.00], dtype=np.float64)\n"
        "    mid = bar_ol(mid_c, mid_h, mid_l)\n",
        "    mid_o = np.array([1.05], dtype=np.float64)\n"
        "    mid_h = np.array([1.10], dtype=np.float64)\n"
        "    mid_l = np.array([1.00], dtype=np.float64)\n"
        "    mid = bar_ol(mid_o, mid_h, mid_l)\n",
    )

    # Strategy call site: bars["open"]
    text = text.replace(
        '    raw_ol = bar_ol(bars["close"], bars["high"], bars["low"])\n',
        '    raw_ol = bar_ol(bars["open"], bars["high"], bars["low"])\n',
    )

    # Prove ≠ close-location: same OHLC can have different OL vs CLV when O≠C
    if "Prove ≠ close-location" not in text:
        text = text.replace(
            "    # Prove ≠ path-efficiency: same OHLC can have mid OL but high PE\n"
            "    # (large net move / small sum-range) — geometry uses OL only.\n"
            "    # Bar with open mid-range → OL=0.5 regardless of prior path.\n",
            "    # Prove ≠ close-location CLV: open mid-range → OL=0.5 even if close≠mid.\n"
            "    # Prove ≠ path-efficiency / wick-asymmetry / body-dominance — geometry uses OL only.\n"
            "    # Bar with open mid-range → OL=0.5 regardless of prior path.\n",
        )

    # Locked constants stay same numeric values as CLV structural probe baseline;
    # probe may refine before freeze. Keep 0.62/0.38 initially.
    text = text.replace(
        '        False,  # path_efficiency\n'
        '        False,  # volatility_compression\n',
        '        False,  # path_efficiency\n'
        '        False,  # close_location\n'
        '        False,  # body_dominance\n'
        '        False,  # wick_asymmetry\n'
        '        False,  # volatility_compression\n',
    )

    # Docstring mechanism bullets
    text = text.replace(
        "  - Per-bar OL = (O − L) / (H − L) ∈ [0, 1] (NaN if H≤L).\n",
        "  - Per-bar OL = (O − L) / (H − L) ∈ [0, 1] (NaN if H≤L). ≠ CLV=(C−L)/(H−L).\n",
    )

    return text


def transform_v1(text: str) -> str:
    repls = [
        ("close_location_trend_htf", "open_location_trend_htf"),
        ("close-location-trend-htf", "open-location-trend-htf"),
        ("CLOSE_LOCATION_TREND_HTF", "OPEN_LOCATION_TREND_HTF"),
        ("Close Location Trend", "Open Location Trend"),
        ("close location trend", "open location trend"),
        ("ClWith", "OlWith"),
        ("ClFade", "OlFade"),
        ("ClBoth", "OlBoth"),
        ("CLOSELOCHTF", "OPENLOCHTF"),
        ("THICK_EDGE_CLOSE_LOCATION_TREND", "THICK_EDGE_OPEN_LOCATION_TREND"),
        ("thick_edge_close_location_trend", "thick_edge_open_location_trend"),
        ("uses_close_location_trend", "uses_open_location_trend"),
        ("uses_close_location", "uses_open_location"),
        ("uses_mean_clv", "uses_mean_ol"),
        ("assert_close_location_trend_htf_geometry", "assert_open_location_trend_htf_geometry"),
        ("register_close_location_trend_htf_runners", "register_open_location_trend_htf_runners"),
        ("close_location_value_trend", "open_location_value_trend"),
        ("Close-location CLV Trend HTF", "Open-location OL Trend HTF"),
        ("mean_clv_skew_with_fade", "mean_ol_skew_with_fade"),
        ("CLV_HI", "OL_HI"),
        ("CLV_LO", "OL_LO"),
        ("CLV_FADE_HI", "OL_FADE_HI"),
        ("CLV_FADE_LO", "OL_FADE_LO"),
        ("CLV_LOOK", "OL_LOOK"),
        ("CLV_MIN_H1", "OL_MIN_H1"),
        ("CLV_MIN_H4", "OL_MIN_H4"),
        ("clv_hi", "ol_hi"),
        ("clv_lo", "ol_lo"),
        ("clv_fade_hi", "ol_fade_hi"),
        ("clv_fade_lo", "ol_fade_lo"),
        ("clv_look", "ol_look"),
        ("clv_min_bars", "ol_min_bars"),
        ("Cmin", "Omin"),
        ("mean-CLV", "mean-OL"),
        ("SMA((C−L)/(H−L)", "SMA((O−L)/(H−L)"),
        ("SMA(CLV,", "SMA(OL,"),
        ("ClvMin", "OlMin"),
        ("ClvHi", "OlHi"),
        ("ClvLo", "OlLo"),
        ("ClvLook", "OlLook"),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Next family after open-location
    text = text.replace(
        'NEXT_FAMILY = "body-dominance-trend-htf"',
        'NEXT_FAMILY = "signed-body-trend-htf"',
    )
    text = text.replace(
        'NEXT_FAMILY_IF_PASS_BELOW = "body-dominance-trend-htf"',
        'NEXT_FAMILY_IF_PASS_BELOW = "signed-body-trend-htf"',
    )

    # Exhausted flags: add upstream wick/body/close
    if "WICK_ASYMMETRY_EXHAUSTED" not in text:
        text = text.replace(
            "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-OL\n",
            "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-OL\n"
            "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV (C−L)/(H−L); ≠ this open-location\n"
            "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this open-location\n"
            "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this open-location\n",
        )
        # Fallback if PE comment already remapped differently
        if "WICK_ASYMMETRY_EXHAUSTED" not in text:
            text = text.replace(
                "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-CLV\n",
                "PATH_EFFICIENCY_EXHAUSTED = True  # range-path PE; ≠ this mean-OL\n"
                "CLOSE_LOCATION_EXHAUSTED = True  # mean-CLV (C−L)/(H−L); ≠ this open-location\n"
                "BODY_DOMINANCE_EXHAUSTED = True  # |C−O|/(H−L); ≠ this open-location\n"
                "WICK_ASYMMETRY_EXHAUSTED = True  # (UW−LW)/(H−L); ≠ this open-location\n",
            )

    # Summary / scope exhausted keys
    if '"close_location_exhausted"' not in text:
        text = text.replace(
            '"path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,',
            '"path_efficiency_exhausted": PATH_EFFICIENCY_EXHAUSTED,\n'
            '        "close_location_exhausted": CLOSE_LOCATION_EXHAUSTED,\n'
            '        "body_dominance_exhausted": BODY_DOMINANCE_EXHAUSTED,\n'
            '        "wick_asymmetry_exhausted": WICK_ASYMMETRY_EXHAUSTED,',
        )
    if '"close_location_exhausted_honored"' not in text:
        text = text.replace(
            '"path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,',
            '"path_efficiency_exhausted_honored": PATH_EFFICIENCY_EXHAUSTED,\n'
            '            "close_location_exhausted_honored": CLOSE_LOCATION_EXHAUSTED,\n'
            '            "body_dominance_exhausted_honored": BODY_DOMINANCE_EXHAUSTED,\n'
            '            "wick_asymmetry_exhausted_honored": WICK_ASYMMETRY_EXHAUSTED,',
        )

    if '"not_close_location"' not in text:
        text = text.replace(
            '"not_path_efficiency": True,',
            '"not_path_efficiency": True,\n'
            '            "not_close_location": True,\n'
            '            "not_body_dominance": True,\n'
            '            "not_wick_asymmetry": True,',
        )

    # THIS FAMILY comment
    text = text.replace(
        "# THIS FAMILY = mean Open-Location-Value skew → locked BOX break/fade — distinct geometry.\n",
        "# THIS FAMILY = mean Open-Location (O−L)/(H−L) skew → locked BOX break/fade — distinct from CLV/BD/WA/PE.\n",
    )
    text = text.replace(
        "# THIS FAMILY = mean Close-Location-Value skew → locked BOX break/fade — distinct geometry.\n",
        "# THIS FAMILY = mean Open-Location (O−L)/(H−L) skew → locked BOX break/fade — distinct from CLV/BD/WA/PE.\n",
    )
    text = text.replace(
        "# Prior path-efficiency = range-path PE (FAMILY_EXHAUSTED). Prior VCB / vol-compression exhausted.\n",
        "# Prior wick-asymmetry / body-dominance / close-location / path-efficiency / vol-compression = FAMILY_EXHAUSTED.\n",
    )

    # Exclusion list: add upstream exhausted families that were next-after-close-location
    text = text.replace(
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency variants\n",
        "opening-gap / VWAP / POC / VAH-VAL / HVN-LVN / IB / SP / halfback / excess / range-extension / open-drive / open-test-drive / open-rejection-reverse / open-auction / neutral-day / normal-day / normal-variation / trend-day / double-distribution / spike-day / initiative-responsive / buying-selling-tail / one-time-framing / balance-rotation / ledge-reclaim / value-area-migration / composite-profile / bracketed-auction / profile-shape / overnight-inventory / failed-auction / acceptance-rejection / volatility-compression / path-efficiency / close-location / body-dominance / wick-asymmetry variants\n",
    )

    # Docstring declared knobs — keep dual-band OL numbers
    text = text.replace(
        "  Family: open-location-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; PeMin=4; Box=12; FadeMax=6; PeRatio=0.20; OlFade=0.08; PeLook=20; ext_min=0.20·ATR; mode∈{OlFade,OlWith,OlBoth})\n"
        "       H4 (TS=18; RT=18; PeMin=3; Box=6; FadeMax=3; same PeRatio/OlFade/PeLook/ext; same modes)\n"
        "  Setup: range-path PE=|ΔC|/Σ(H−L) ≥0.20 × PeMin → lock dir+BOX → EXT WITH / PE-collapse FADE\n"
        "         (≠ Kaufman ER Σ|ΔC|; ≠ MQ; ≠ vol-compression ATR-ratio; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
        "  Family: open-location-trend-htf\n"
        "  Books: EURUSD; GBPUSD; XAUUSD; XAGUSD (non-oil; M5 cache ∧ a6cost)\n"
        "  TF: H1 (TS=48; RT=48; OlMin=4; Box=12; FadeMax=6; OlHi=0.62; OlLo=0.38; FadeHi=0.55; FadeLo=0.45; OlLook=8; ext_min=0.20·ATR; mode∈{OlFade,OlWith,OlBoth})\n"
        "       H4 (TS=18; RT=18; OlMin=3; Box=6; FadeMax=3; same OlHi/Lo/Fade/Look/ext; same modes)\n"
        "  Setup: mean-OL=SMA((O−L)/(H−L),8) ≥0.62/≤0.38 × OlMin → lock dir+BOX → EXT WITH / mid-band collapse FADE\n"
        "         (≠ close-location CLV; ≠ wick-asymmetry; ≠ body-dominance; ≠ path-efficiency; ≠ Kaufman ER; ≠ MQ; ≠ vol-compression; ≠ VCB; ≠ return-autocorr; ≠ NR7/inside)\n",
    )

    # Narrative next-family prose
    text = text.replace(
        "本族耗盡 → 下一非 close-location＝body-dominance-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 open-location＝signed-body-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "本族耗盡 → 下一非 open-location＝body-dominance-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
        "本族耗盡 → 下一非 open-location＝signed-body-trend-htf；唔假槓桿；唔放寬閘；唔問用戶。",
    )
    text = text.replace(
        "（body-dominance-trend-htf；",
        "（signed-body-trend-htf；",
    )
    # Signed-body description in next prose
    text = text.replace(
        "（signed-body-trend-htf；實體主導 |C−O|/(H−L) 延續；≠ close-location CLV；≠ path-efficiency",
        "（signed-body-trend-htf；signed body (C−O)/(H−L) 延續；≠ open-location OL；≠ body-dominance |C−O|；≠ close-location CLV；≠ wick-asymmetry；≠ path-efficiency",
    )
    text = text.replace(
        "（signed-body-trend-htf；開盤位置 (O−L)/(H−L) 延續；",
        "（signed-body-trend-htf；signed body (C−O)/(H−L) 延續；",
    )

    # Status prior families list
    text = text.replace(
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
        "path-efficiency-trend-htf (FAMILY_EXHAUSTED); "
        "close-location-trend-htf (FAMILY_EXHAUSTED); "
        "body-dominance-trend-htf (FAMILY_EXHAUSTED); "
        "wick-asymmetry-trend-htf (FAMILY_EXHAUSTED); "
        "MP_DAYTYPE_PAUSE; OPENING_GAP_PAUSE",
    )

    # Header declare string
    text = text.replace(
        '            f"Open Location Trend HTF: mean-OL=SMA((O−L)/(H−L),{OL_LOOK}) ≥{OL_HI}/≤{OL_LO} for OL_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (OlWith) / "\n'
        '            f"mid-band collapse ≤{OL_FADE_LO}/≥{OL_FADE_HI} FADE (OlFade) / OlBoth; "\n',
        '            f"Open Location Trend HTF: mean-OL=SMA((O−L)/(H−L),{OL_LOOK}) ≥{OL_HI}/≤{OL_LO} for OL_MIN bars "\n'
        '            f"→ lock dir + BOX_N → EXT_MIN≥{EXT_MIN_ATR}·ATR WITH (OlWith) / "\n'
        '            f"mid-band collapse ≤{OL_FADE_LO}/≥{OL_FADE_HI} FADE (OlFade) / OlBoth; "\n',
    )

    # build_books setup f-string leftovers from PE-era docstring remap in close_location source
    text = text.replace(
        "mean-OL (SMA(OL,{OL_LOOK})≥{OL_HI}/≤{OL_LO} ×{spec['ol_min_bars']}) → box{spec['box_n']} WITH / mid-band collapse FADE ",
        "mean-OL (SMA((O−L)/(H−L),{OL_LOOK})≥{OL_HI}/≤{OL_LO} ×{spec['ol_min_bars']}) → box{spec['box_n']} WITH / mid-band collapse FADE ",
    )

    # Exclusion prose for next-family lines: insert wick/body/close before path-efficiency if missing
    text = text.replace(
        "非 volatility-compression／非 path-efficiency＝`",
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location＝`",
    )
    text = text.replace(
        "非 volatility-compression／非 path-efficiency／非 close-location＝`",
        "非 volatility-compression／非 path-efficiency／非 close-location／非 body-dominance／非 wick-asymmetry／非 open-location＝`",
    )
    # Dedup
    while "／非 open-location／非 open-location" in text:
        text = text.replace("／非 open-location／非 open-location", "／非 open-location")
    while "／非 wick-asymmetry／非 wick-asymmetry" in text:
        text = text.replace("／非 wick-asymmetry／非 wick-asymmetry", "／非 wick-asymmetry")

    # Parenthetical next-family mechanism after open-location exhaust
    text = text.replace(
        "（signed-body-trend-htf；實體主導",
        "（signed-body-trend-htf；signed body (C−O)/(H−L)",
    )

    return text


def transform_runner(text: str) -> str:
    text = text.replace("close_location_trend_htf", "open_location_trend_htf")
    text = text.replace("Close Location Trend", "Open Location Trend")
    text = text.replace("ClFade / ClWith", "OlFade / OlWith")
    text = text.replace("Dalton Close Location", "Open Location")
    # Add upstream exhausted keys in printed summary
    if "wick_asymmetry_exhausted" not in text:
        text = text.replace(
            '                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),\n',
            '                "path_efficiency_exhausted": summary.get("path_efficiency_exhausted"),\n'
            '                "close_location_exhausted": summary.get("close_location_exhausted"),\n'
            '                "body_dominance_exhausted": summary.get("body_dominance_exhausted"),\n'
            '                "wick_asymmetry_exhausted": summary.get("wick_asymmetry_exhausted"),\n',
        )
    return text


def transform_probe(text: str) -> str:
    text = text.replace("close_location_trend_htf", "open_location_trend_htf")
    text = text.replace("mean-CLV", "mean-OL")
    text = text.replace("CLV_HI", "OL_HI")
    text = text.replace("CLV_LO", "OL_LO")
    text = text.replace("CLV_LOOK", "OL_LOOK")
    text = text.replace("CLV_MIN_H1", "OL_MIN_H1")
    text = text.replace("bar_clv", "bar_ol")
    text = text.replace("clv_direction", "ol_direction")
    text = text.replace("mean_clv_series", "mean_ol_series")
    text = text.replace("mean_clv_finite", "mean_ol_finite")
    text = text.replace(
        "clv = bar_ol(h1[\"close\"], h1[\"high\"], h1[\"low\"])",
        "ol = bar_ol(h1[\"open\"], h1[\"high\"], h1[\"low\"])",
    )
    text = text.replace("clv = bar_ol(h1['close'], h1['high'], h1['low'])",
                        "ol = bar_ol(h1['open'], h1['high'], h1['low'])")
    text = text.replace("m = mean_ol_series(clv, OL_LOOK)", "m = mean_ol_series(ol, OL_LOOK)")
    text = text.replace("ol_direction", "ol_direction")  # already from clv_direction→ol if named that way
    # After CLV→OL remap, direction fn is ol_direction only if we remapped clv_direction;
    # strats exports ol_direction after rename from clv_direction.
    text = text.replace(
        "from a6research.open_location_trend_htf_strats_v1 import (  # noqa: E402\n"
        "    OL_HI,\n"
        "    OL_LO,\n"
        "    OL_LOOK,\n"
        "    OL_MIN_H1,\n"
        "    bar_ol,\n"
        "    ol_direction,\n"
        "    mean_ol_series,\n"
        ")",
        "from a6research.open_location_trend_htf_strats_v1 import (  # noqa: E402\n"
        "    OL_HI,\n"
        "    OL_LO,\n"
        "    OL_LOOK,\n"
        "    OL_MIN_H1,\n"
        "    bar_ol,\n"
        "    ol_direction,\n"
        "    mean_ol_series,\n"
        ")",
    )
    # Fix leftover clv var if any
    text = text.replace("m = mean_ol_series(clv, OL_LOOK)", "m = mean_ol_series(ol, OL_LOOK)")
    text = text.replace(
        'clv = bar_ol(h1["close"], h1["high"], h1["low"])\n'
        "    m = mean_ol_series(clv, OL_LOOK)",
        'ol = bar_ol(h1["open"], h1["high"], h1["low"])\n'
        "    m = mean_ol_series(ol, OL_LOOK)",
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

    bad_strat = [t for t in ("CLV_HI", "bar_clv", "ClWith", "mean_clv", "clv_hi", 'bars["close"], bars["high"]') if t in strat]
    bad_v1 = [t for t in ("CLV_HI", "ClWith", "body-dominance-trend-htf", "CLOSELOCHTF") if t in v1]
    if bad_strat:
        print("WARNING strat leftovers:", bad_strat)
    if bad_v1:
        print("WARNING v1 leftovers:", bad_v1)
    if 'NEXT_FAMILY = "signed-body-trend-htf"' not in v1:
        print("WARNING: NEXT_FAMILY not signed-body")
    if "WICK_ASYMMETRY_EXHAUSTED" not in v1:
        print("WARNING: WICK_ASYMMETRY_EXHAUSTED missing")
    if 'bars["open"]' not in strat:
        print("WARNING: strat does not use bars['open']")


if __name__ == "__main__":
    main()
