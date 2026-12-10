"""Regenerate trade-quote-ratio-abs-return-crosscorr from TQRRC (TQR × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/trade_quote_ratio_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/trade_quote_ratio_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/trade_quote_ratio_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/trade_quote_ratio_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_trade_quote_ratio_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: trade-quote-ratio-abs-return-crosscorr HTF.

Trade/quote activity ratio TQR=sum(V)/max(n_rev,ε) × abs mid |r| lag-1 crosscorr climax→fade.
≠ TQRRC (TQR×r); ≠ TQR climax; ≠ QRI climax; ≠ ITSARC/ITSRC; ≠ QRI×{r,|r|};
≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC; ≠ DRARC/DRRC;
≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC;
≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC;
≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ Kyle permanent λ; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — trade-quote-ratio-abs-return-crosscorr-htf
Upstream: trade-quote-ratio-return-crosscorr 0/24 FAMILY_EXHAUSTED (TQR×r done; claim≈0.2782%/day).
TQR×|r| lag-1; ≠ TQRRC; ≠ TQR climax; ≠ ITSARC/ITSRC; ≠ QRI×{r,|r|}; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def trade_quote_ratio_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = TQRARC_WIN,
    tqr_win: int = TQR_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of TQR intensity and abs mid |r|.

    TQR = sum(V) / max(count(|Δmid|/mid ≥ REV_FLOOR), ε) over tqr_win
    (TQR_WIN=24; REV_FLOOR=1e-5 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ TQRRC (signed r); ≠ TQR climax on intensity level; ≠ QRI size ι; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("tqrarc win must be >= 4")
    if tqr_win < 4:
        raise ValueError("tqr_win must be >= 4")

    from a6research.trade_quote_ratio_htf_strats_v1 import (
        trade_quote_ratio_series,
    )

    mid = _mid_series(bars)
    tqr, _ = trade_quote_ratio_series(
        bars, win=tqr_win, rev_floor=rev_floor
    )
    n = len(mid)
    aabs = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            aabs[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            aabs[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        aabs[i] = abs(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + tqr_win + 2
    for i in range(warm, n):
        sw = tqr[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_a += float(aabs[i - win + j])
        mu_s /= float(win)
        mu_a /= float(win)
        num = 0.0
        den_s = 0.0
        den_a = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
            bb = float(aabs[i - win + j]) - mu_a
            num += aa * bb
            den_s += aa * aa
            den_a += bb * bb
        den = (den_s * den_a) ** 0.5
        if den <= EPS:
            rr = 0.0
        else:
            rr = float(num / den)
            if not np.isfinite(rr):
                rr = 0.0
            rr = max(-1.0, min(1.0, rr))
        rho[i] = rr
        shock_signs[i] = 0 if abs(rr) <= EPS else (1 if rr > 0 else -1)
    return rho, shock_signs
'''

GEOM = '''
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_tqrarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if tqrarc_side(1, "TqrarcFade") != -1 or tqrarc_side(1, "TqrarcWith") != 1:
        raise RuntimeError("sides")
    if not is_tqrarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High-TQR blocks: rare mid revisions + high volume + alternating large |moves|
    # → TQR co-moves with |r| but signed r cancels. Low-TQR: every-bar tiny steps.
    # ≠ TQRRC/ITSARC/ITSRC/QRI/Amihud/TQR climax.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        high = ((i // 80) % 2) == 0
        if high:
            step = i // 8
            # Alternating signed drift of large magnitude → |r| high, signed-r weak.
            sgn = 1.0 if ((i // 8) % 2) == 0 else -1.0
            m = base + 0.02 * step * sgn + 0.001 * (i % 80)
            vol = 12000.0 if (i % 8) == 0 else 8000.0
            close = m + 0.02 * sgn
        else:
            m = base + 0.0002 * i
            vol = 2000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = trade_quote_ratio_abs_return_crosscorr_series(
        bars_hi, win=TQRARC_WIN, tqr_win=TQR_WIN, rev_floor=REV_FLOOR
    )
    warm = TQRARC_WIN + TQR_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.010:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 1000.0
        bars_flat["real_volume"][i] = 1000.0
    rho_flat, _ = trade_quote_ratio_abs_return_crosscorr_series(
        bars_flat, win=TQRARC_WIN, tqr_win=TQR_WIN, rev_floor=REV_FLOOR
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.trade_quote_ratio_return_crosscorr_htf_strats_v1 import (
        trade_quote_ratio_return_crosscorr_series,
    )
    from a6research.impact_term_structure_return_crosscorr_htf_strats_v1 import (
        impact_term_structure_return_crosscorr_series,
    )
    from a6research.impact_term_structure_abs_return_crosscorr_htf_strats_v1 import (
        impact_term_structure_abs_return_crosscorr_series,
    )
    from a6research.trade_quote_ratio_htf_strats_v1 import (
        trade_quote_ratio_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tqrrc, _ = trade_quote_ratio_return_crosscorr_series(
        bars_hi, win=24, tqr_win=TQR_WIN, rev_floor=REV_FLOOR
    )
    itsrc, _ = impact_term_structure_return_crosscorr_series(
        bars_hi, win=24, its_win=24, h_short=4, h_long=12
    )
    itsarc, _ = impact_term_structure_abs_return_crosscorr_series(
        bars_hi, win=24, its_win=24, h_short=4, h_long=12
    )
    if np.allclose(ah, np.nan_to_num(tqrrc[lo:], nan=0.0)):
        raise RuntimeError("=TQRRC")
    if np.allclose(ah, np.nan_to_num(itsrc[lo:], nan=0.0)):
        raise RuntimeError("=ITSRC")
    if np.allclose(ah, np.nan_to_num(itsarc[lo:], nan=0.0)):
        raise RuntimeError("=ITSARC")
    d = ah - np.nan_to_num(tqrrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tqrrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TQRRC")
    tqr, _ = trade_quote_ratio_series(bars_hi, win=TQR_WIN, rev_floor=REV_FLOOR)
    if np.allclose(ah, np.nan_to_num(tqr[lo:], nan=0.0)):
        raise RuntimeError("=TQR climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("trade_quote_ratio_return_crosscorr_htf", "trade_quote_ratio_abs_return_crosscorr_htf"),
    ("trade_quote_ratio_return_crosscorr_series", "trade_quote_ratio_abs_return_crosscorr_series"),
    ("trade-quote-ratio-return-crosscorr", "trade-quote-ratio-abs-return-crosscorr"),
    ("TRADE_QUOTE_RATIO_RETURN_CROSSCORR", "TRADE_QUOTE_RATIO_ABS_RETURN_CROSSCORR"),
    ("TqrrcFade", "TqrarcFade"),
    ("TqrrcWith", "TqrarcWith"),
    ("TqrrcBoth", "TqrarcBoth"),
    ("is_tqrrc_climax", "is_tqrarc_climax"),
    ("find_tqrrc_fade", "find_tqrarc_fade"),
    ("tqrrc_side", "tqrarc_side"),
    ("tqrrc_win", "tqrarc_win"),
    ("TQRRC_WIN", "TQRARC_WIN"),
    ("TQRRCHTF", "TQRARCHTF"),
    ("THICK_EDGE_TQRRCHTF", "THICK_EDGE_TQRARCHTF"),
    ("THICK_EDGE_TQRRC", "THICK_EDGE_TQRARC"),
    ("tqrrc-", "tqrarc-"),
    ("H-TQRRC-", "H-TQRARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# TQR×signed-return lag-1 crosscorr window (a priori).",
        "# TQR×abs-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def trade_quote_ratio_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_trade_quote_ratio_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_trade_quote_ratio_abs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    all0 = text.find("__all__ = [")
    if all0 >= 0:
        all1 = text.find("]", all0)
        text = (
            text[:all0]
            + "__all__ = [\n"
            '    "CLIMAX_MULT",\n'
            '    "FADE_FRAC",\n'
            '    "LOOK_H1",\n'
            '    "LOOK_H4",\n'
            '    "FADE_MAX_H1",\n'
            '    "FADE_MAX_H4",\n'
            '    "MODE_NAMES",\n'
            '    "RETEST_MAX_H1",\n'
            '    "RETEST_MAX_H4",\n'
            '    "TQRARC_WIN",\n'
            '    "TQR_WIN",\n'
            '    "REV_FLOOR",\n'
            '    "assert_trade_quote_ratio_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "trade_quote_ratio_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_tqrarc_climax",\n'
            '    "find_tqrarc_fade",\n'
            '    "tqrarc_side",\n'
            '    "register_trade_quote_ratio_abs_return_crosscorr_htf_runners",\n'
            '    "strat_trade_quote_ratio_abs_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_trade_quote_ratio_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_quote_ratio_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ITSARC", "UPSTREAM_TQRRC")
    tv = tv.replace(
        "thick_edge_impact_term_structure_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_quote_ratio_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "trade-quote-ratio-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-arrival-rate-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after trade-quote-ratio-abs-return-crosscorr "\n'
        '    "(TQR×{r,|r|} done): "\n'
        '    "quote-arrival-rate-return-crosscorr-htf — QAR × r "\n'
        '    "(!= TQRARC; != TQRRC; != TQR climax; != QRI×{r,|r|}; != QARC; != Amihud). "\n'
        '    "Verify QAR×{r,|r|} not already exhausted before opening."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "trade-quote-ratio-abs-return-crosscorr "\n'
        '            "(TQRARC=lag-1 centered cross-corr of Hasbrouck-style "\n'
        '            "trade/quote activity ratio TQR=sum(V)/max(n_rev,eps) and "\n'
        '            "abs mid |r|; |rho| climax then fade -> TqrarcFade/With/Both); "\n'
        '            "!= TQRRC TQR×r; != TQR climax level; != ITSARC/ITSRC; "\n'
        '            "!= ITS climax; != QRI climax; != QRI×{r,|r|}; != ICXARC/ICXRC; "\n'
        '            "!= IASARC/IASRC; != PTISARC/PTISRC; != TIDARC/TIDRC; "\n'
        '            "!= DRARC/DRRC; != RHARC/RHRC; != QSARC/QSRC; "\n'
        '            "!= ESRSARC/ESRSRC; != MRARC/MRRC; != HSARC/HSRC; "\n'
        '            "!= HGARC/HGRC; != GHRC/GHARC; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; "\n'
        '            "!= OFIRC/OFIARC; != Amihud |r|/V; != Kyle permanent λ"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_trade_quote_ratio_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_impact_term_structure_abs_return_crosscorr": True,',
            '"not_trade_quote_ratio_return_crosscorr": True,\n'
            '            "trade_quote_ratio_return_crosscorr_exhausted_honored": True,\n'
            '            "not_impact_term_structure_abs_return_crosscorr": True,',
        )
        if "not_trade_quote_ratio_return_crosscorr" not in tv:
            tv = tv.replace(
                '"impact_term_structure_abs_return_crosscorr_exhausted_honored": True,',
                '"impact_term_structure_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_trade_quote_ratio_return_crosscorr": True,\n'
                '            "trade_quote_ratio_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_tqrrc_admitted",
        "session_order_token_ortho_base_plus_tqrarc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_TQRRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_quote_ratio_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_TQRRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_quote_ratio_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "trade_quote_ratio_return_crosscorr_climax_then_fade",
        "trade_quote_ratio_abs_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "trade-quote-ratio-return-crosscorr fade often clusters",
        "trade-quote-ratio-abs-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: trade-quote-ratio-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.trade_quote_ratio_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
