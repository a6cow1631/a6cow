"""Regenerate quote-arrival-rate-return-crosscorr from TQRRC (QAR × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/trade_quote_ratio_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/trade_quote_ratio_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/quote_arrival_rate_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/quote_arrival_rate_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_quote_arrival_rate_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: quote-arrival-rate-return-crosscorr HTF.

Pure mid-revision count arrival rate QAR=sum(rev_flag)/W × signed mid r lag-1 crosscorr climax→fade.
≠ TQRARC/TQRRC; ≠ TQR climax; ≠ QAR climax; ≠ QARC κ×r; ≠ QRI×{r,|r|};
≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC; ≠ TIDARC/TIDRC;
≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC;
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — quote-arrival-rate-return-crosscorr-htf
Upstream: trade-quote-ratio-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (TQR×{r,|r|} done; claim≈0.2782%/day).
QAR×r lag-1; ≠ TQRARC/TQRRC; ≠ TQR/QAR climax; ≠ QARC; ≠ QRI×{r,|r|}; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def quote_arrival_rate_return_crosscorr_series(
    bars: np.ndarray,
    win: int = QARRC_WIN,
    qar_win: int = QAR_WIN,
    rev_floor: float = REV_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of QAR intensity and signed mid r.

    QAR = sum(rev_flag)/W over qar_win where rev_flag=1{|Δmid|/mid≥REV_FLOOR}
    (QAR_WIN=24; REV_FLOOR=1e-5 a priori). Pure count rate — size discarded.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ QAR climax on rate level; ≠ QARC binary κ×r; ≠ TQR sum(V)/n_rev; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("qarrc win must be >= 4")
    if qar_win < 4:
        raise ValueError("qar_win must be >= 4")

    from a6research.quote_arrival_rate_htf_strats_v1 import (
        quote_arrival_rate_series,
    )

    mid = _mid_series(bars)
    qar, _ = quote_arrival_rate_series(
        bars, win=qar_win, rev_floor=rev_floor
    )
    n = len(mid)
    ret = np.zeros(n, dtype=np.float64)
    for i in range(n):
        if i == 0:
            ret[i] = 0.0
            continue
        m0 = float(mid[i - 1])
        m1 = float(mid[i])
        if not (np.isfinite(m0) and np.isfinite(m1)) or abs(m0) <= EPS:
            ret[i] = 0.0
            continue
        rr = (m1 - m0) / m0
        ret[i] = float(rr) if np.isfinite(rr) else 0.0

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    warm = win + qar_win + 2
    for i in range(warm, n):
        sw = qar[i - win + 1 : i + 1]
        mu_s = 0.0
        mu_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            mu_s += pv
            mu_r += float(ret[i - win + j])
        mu_s /= float(win)
        mu_r /= float(win)
        num = 0.0
        den_s = 0.0
        den_r = 0.0
        for j in range(win):
            pv = float(sw[j]) if np.isfinite(sw[j]) else 0.0
            aa = pv - mu_s
            bb = float(ret[i - win + j]) - mu_r
            num += aa * bb
            den_s += aa * aa
            den_r += bb * bb
        den = (den_s * den_r) ** 0.5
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
    side, j = find_qarrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if qarrc_side(1, "QarrcFade") != -1 or qarrc_side(1, "QarrcWith") != 1:
        raise RuntimeError("sides")
    if not is_qarrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High-QAR blocks: frequent mid revisions + signed drift → QAR co-moves with r.
    # Low-QAR blocks: rare revisions (flat mids). Volume held constant so ≠ TQR.
    # ≠ TQRRC/TQRARC/QARC/QAR climax/Amihud.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        high = ((i // 80) % 2) == 0
        if high:
            # Every-bar revision with signed drift
            m = base + 0.02 * i
            vol = 5000.0  # constant → TQR ~ flat while QAR high
            close = m + 0.02
        else:
            # Rare revisions: hold mid mostly flat within block
            step = i // 40
            m = base + 0.001 * step
            vol = 5000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = quote_arrival_rate_return_crosscorr_series(
        bars_hi, win=QARRC_WIN, qar_win=QAR_WIN, rev_floor=REV_FLOOR
    )
    warm = QARRC_WIN + QAR_WIN + 2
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
    rho_flat, _ = quote_arrival_rate_return_crosscorr_series(
        bars_flat, win=QARRC_WIN, qar_win=QAR_WIN, rev_floor=REV_FLOOR
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.trade_quote_ratio_return_crosscorr_htf_strats_v1 import (
        trade_quote_ratio_return_crosscorr_series,
    )
    from a6research.trade_quote_ratio_abs_return_crosscorr_htf_strats_v1 import (
        trade_quote_ratio_abs_return_crosscorr_series,
    )
    from a6research.quote_arrival_return_crosscorr_htf_strats_v1 import (
        quote_arrival_return_crosscorr_series,
    )
    from a6research.quote_arrival_rate_htf_strats_v1 import (
        quote_arrival_rate_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tqrrc, _ = trade_quote_ratio_return_crosscorr_series(
        bars_hi, win=24, tqr_win=24, rev_floor=REV_FLOOR
    )
    tqrarc, _ = trade_quote_ratio_abs_return_crosscorr_series(
        bars_hi, win=24, tqr_win=24, rev_floor=REV_FLOOR
    )
    qarc, _ = quote_arrival_return_crosscorr_series(
        bars_hi, win=24, rev_floor=REV_FLOOR
    )
    if np.allclose(ah, np.nan_to_num(tqrrc[lo:], nan=0.0)):
        raise RuntimeError("=TQRRC")
    if np.allclose(ah, np.nan_to_num(tqrarc[lo:], nan=0.0)):
        raise RuntimeError("=TQRARC")
    if np.allclose(ah, np.nan_to_num(qarc[lo:], nan=0.0)):
        raise RuntimeError("=QARC")
    d = ah - np.nan_to_num(tqrrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tqrrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TQRRC")
    qar, _ = quote_arrival_rate_series(bars_hi, win=QAR_WIN, rev_floor=REV_FLOOR)
    if np.allclose(ah, np.nan_to_num(qar[lo:], nan=0.0)):
        raise RuntimeError("=QAR climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("trade_quote_ratio_return_crosscorr_htf", "quote_arrival_rate_return_crosscorr_htf"),
    ("trade_quote_ratio_return_crosscorr_series", "quote_arrival_rate_return_crosscorr_series"),
    ("trade-quote-ratio-return-crosscorr", "quote-arrival-rate-return-crosscorr"),
    ("TRADE_QUOTE_RATIO_RETURN_CROSSCORR", "QUOTE_ARRIVAL_RATE_RETURN_CROSSCORR"),
    ("TqrrcFade", "QarrcFade"),
    ("TqrrcWith", "QarrcWith"),
    ("TqrrcBoth", "QarrcBoth"),
    ("is_tqrrc_climax", "is_qarrc_climax"),
    ("find_tqrrc_fade", "find_qarrc_fade"),
    ("tqrrc_side", "qarrc_side"),
    ("tqrrc_win", "qarrc_win"),
    ("TQRRC_WIN", "QARRC_WIN"),
    ("TQRRCHTF", "QARRCHTF"),
    ("THICK_EDGE_TQRRCHTF", "THICK_EDGE_QARRCHTF"),
    ("THICK_EDGE_TQRRC", "THICK_EDGE_QARRC"),
    ("tqr_win", "qar_win"),
    ("TQR_WIN", "QAR_WIN"),
    ("tqrrc-", "qarrc-"),
    ("H-TQRRC-", "H-QARRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# TQR×signed-return lag-1 crosscorr window (a priori).",
        "# QAR×signed-return lag-1 crosscorr window (a priori).",
    )
    # Drop leftover TQR-specific imports in series body (we replace whole series)
    s0 = text.find("def quote_arrival_rate_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_quote_arrival_rate_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_quote_arrival_rate_return_crosscorr_htf(", g_body)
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
            '    "QARRC_WIN",\n'
            '    "QAR_WIN",\n'
            '    "REV_FLOOR",\n'
            '    "assert_quote_arrival_rate_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "quote_arrival_rate_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_qarrc_climax",\n'
            '    "find_qarrc_fade",\n'
            '    "qarrc_side",\n'
            '    "register_quote_arrival_rate_return_crosscorr_htf_runners",\n'
            '    "strat_quote_arrival_rate_return_crosscorr_htf",\n'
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
        "thick_edge_quote_arrival_rate_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ITSARC", "UPSTREAM_TQRARC")
    tv = tv.replace(
        "thick_edge_impact_term_structure_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_trade_quote_ratio_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "quote-arrival-rate-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "quote-arrival-rate-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after quote-arrival-rate-return-crosscorr "\n'
        '    "(TQR×{r,|r|} done; QAR×r this layer): "\n'
        '    "quote-arrival-rate-abs-return-crosscorr-htf — QAR × |r| "\n'
        '    "(!= QARRC; != QAR climax; != QARC; != TQRARC/TQRRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "quote-arrival-rate-return-crosscorr "\n'
        '            "(QARRC=lag-1 centered cross-corr of pure mid-revision "\n'
        '            "count arrival rate QAR=sum(rev_flag)/W and signed mid r; "\n'
        '            "|rho| climax then fade -> QarrcFade/With/Both); "\n'
        '            "!= QAR climax level; != QARC binary kappa x r; "\n'
        '            "!= TQRARC/TQRRC; != TQR climax; != QRI×{r,|r|}; "\n'
        '            "!= ITSARC/ITSRC; != ICXARC/ICXRC; != IASARC/IASRC; "\n'
        '            "!= PTISARC/PTISRC; != TIDARC/TIDRC; != DRARC/DRRC; "\n'
        '            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud |r|/V; != Kyle permanent λ"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_trade_quote_ratio_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_impact_term_structure_abs_return_crosscorr": True,',
            '"not_trade_quote_ratio_abs_return_crosscorr": True,\n'
            '            "trade_quote_ratio_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_trade_quote_ratio_return_crosscorr": True,\n'
            '            "trade_quote_ratio_return_crosscorr_exhausted_honored": True,\n'
            '            "not_impact_term_structure_abs_return_crosscorr": True,',
        )
        if "not_trade_quote_ratio_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"impact_term_structure_abs_return_crosscorr_exhausted_honored": True,',
                '"impact_term_structure_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_trade_quote_ratio_abs_return_crosscorr": True,\n'
                '            "trade_quote_ratio_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_trade_quote_ratio_return_crosscorr": True,\n'
                '            "trade_quote_ratio_return_crosscorr_exhausted_honored": True,',
            )
    if "not_quote_arrival_rate_climax" not in tv:
        tv = tv.replace(
            '"not_trade_quote_ratio_climax": True,',
            '"not_trade_quote_ratio_climax": True,\n'
            '            "not_quote_arrival_rate_climax": True,\n'
            '            "quote_arrival_rate_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_tqrrc_admitted",
        "session_order_token_ortho_base_plus_qarrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_TQRARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_arrival_rate_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_TQRARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_trade_quote_ratio_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "trade_quote_ratio_return_crosscorr_climax_then_fade",
        "quote_arrival_rate_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "trade-quote-ratio-return-crosscorr fade often clusters",
        "quote-arrival-rate-return-crosscorr fade often clusters",
    )
    # Ensure qar_win naming in SPECS (already via REPLS tqr_win→qar_win)
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: quote-arrival-rate-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.quote_arrival_rate_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
