"""Regenerate signed-large-trade-count-share-return-crosscorr from LTCSRC (SLTCS × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/large_trade_count_share_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/large_trade_count_share_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/signed_large_trade_count_share_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/signed_large_trade_count_share_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_signed_large_trade_count_share_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-large-trade-count-share-return-crosscorr HTF.

Signed large-trade count share SLTCS=(n_buy−n_sell)/n(trades) among large × signed mid r lag-1 crosscorr climax→fade.
≠ LTCSARC/LTCSRC; ≠ SLTSARC/SLTSRC; ≠ LTSARC/LTSRC; ≠ TSARC/TSRC;
≠ LTS/SLTS/LTCS/SLTCS climax; ≠ TS/TD climax; ≠ TDARC/TDRC;
≠ trade-size-dispersion/skew/kurtosis; ≠ QDARC/QDRC; ≠ QARARC/QARRC;
≠ TQRARC/TQRRC; ≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC;
≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC;
≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC;
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-large-trade-count-share-return-crosscorr-htf
Upstream: large-trade-count-share-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (LTS/SLTS/LTCS×{r,|r|} done; claim≈0.2782%/day).
SLTCS×r lag-1; ≠ LTCSARC/LTCSRC; ≠ SLTSARC/SLTSRC; ≠ LTSARC/LTSRC; ≠ TSARC/TSRC; ≠ LTS/SLTS/LTCS/SLTCS/TS/TD climax; ≠ TDARC/TDRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def signed_large_trade_count_share_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SLTCSRC_WIN,
    sltcs_win: int = SLTCS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of SLTCS intensity and signed mid r.

    SLTCS = signed large-trade count share over sltcs_win
    (SLTCS_WIN=24; VOL_FLOOR=1.0; LARGE_K=1.5 a priori). Signed dual of LTCS.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ SLTCS climax; ≠ LTCS unsigned×r; ≠ SLTS volume×r; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("sltcsrc win must be >= 4")
    if sltcs_win < 4:
        raise ValueError("sltcs_win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1")

    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )

    mid = _mid_series(bars)
    sltcs, _ = signed_large_trade_count_share_series(
        bars, win=sltcs_win, vol_floor=vol_floor, large_k=large_k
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
    warm = win + sltcs_win + 2
    for i in range(warm, n):
        sw = sltcs[i - win + 1 : i + 1]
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
    side, j = find_sltcsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if sltcsrc_side(1, "SltcsrcFade") != -1 or sltcsrc_side(1, "SltcsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_sltcsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High |SLTCS|: frequent large prints with CLV aligned to signed drift.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        hi = ((i // 80) % 2) == 0
        step = i // 20
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if hi:
            m = base + 0.08 * step * sgn
            vol = 3000.0 if (i % 3) == 0 else 100.0
            close = m + 0.04 * sgn
        else:
            m = base + 0.0005 * i
            vol = 100.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = signed_large_trade_count_share_return_crosscorr_series(
        bars_hi, win=SLTCSRC_WIN, sltcs_win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    warm = SLTCSRC_WIN + SLTCS_WIN + 2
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
    rho_flat, _ = signed_large_trade_count_share_return_crosscorr_series(
        bars_flat, win=SLTCSRC_WIN, sltcs_win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.large_trade_count_share_return_crosscorr_htf_strats_v1 import (
        large_trade_count_share_return_crosscorr_series,
    )
    from a6research.large_trade_count_share_abs_return_crosscorr_htf_strats_v1 import (
        large_trade_count_share_abs_return_crosscorr_series,
    )
    from a6research.signed_large_trade_share_return_crosscorr_htf_strats_v1 import (
        signed_large_trade_share_return_crosscorr_series,
    )
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )
    from a6research.large_trade_count_share_htf_strats_v1 import (
        large_trade_count_share_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ltcsrc, _ = large_trade_count_share_return_crosscorr_series(
        bars_hi, win=24, ltcs_win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ltcsarc, _ = large_trade_count_share_abs_return_crosscorr_series(
        bars_hi, win=24, ltcs_win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    sltsrc, _ = signed_large_trade_share_return_crosscorr_series(
        bars_hi, win=24, slts_win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(ltcsrc[lo:], nan=0.0)):
        raise RuntimeError("=LTCSRC")
    if np.allclose(ah, np.nan_to_num(ltcsarc[lo:], nan=0.0)):
        raise RuntimeError("=LTCSARC")
    if np.allclose(ah, np.nan_to_num(sltsrc[lo:], nan=0.0)):
        raise RuntimeError("=SLTSRC")
    d = ah - np.nan_to_num(ltcsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ltcsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div LTCSRC")
    sltcs, _ = signed_large_trade_count_share_series(
        bars_hi, win=SLTCS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(sltcs[lo:], nan=0.0)):
        raise RuntimeError("=SLTCS climax")
    ltcs, _ = large_trade_count_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(ltcs[lo:], nan=0.0)):
        raise RuntimeError("=LTCS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("large_trade_count_share_return_crosscorr_htf", "signed_large_trade_count_share_return_crosscorr_htf"),
    ("large_trade_count_share_return_crosscorr_series", "signed_large_trade_count_share_return_crosscorr_series"),
    ("large-trade-count-share-return-crosscorr", "signed-large-trade-count-share-return-crosscorr"),
    ("LARGE_TRADE_COUNT_SHARE_RETURN_CROSSCORR", "SIGNED_LARGE_TRADE_COUNT_SHARE_RETURN_CROSSCORR"),
    ("LtcsrcFade", "SltcsrcFade"),
    ("LtcsrcWith", "SltcsrcWith"),
    ("LtcsrcBoth", "SltcsrcBoth"),
    ("is_ltcsrc_climax", "is_sltcsrc_climax"),
    ("find_ltcsrc_fade", "find_sltcsrc_fade"),
    ("ltcsrc_side", "sltcsrc_side"),
    ("ltcsrc_win", "sltcsrc_win"),
    ("LTCSRC_WIN", "SLTCSRC_WIN"),
    ("LTCSRCHTF", "SLTCSRCHTF"),
    ("THICK_EDGE_LTCSRCHTF", "THICK_EDGE_SLTCSRCHTF"),
    ("THICK_EDGE_LTCSRC", "THICK_EDGE_SLTCSRC"),
    ("ltcs_win", "sltcs_win"),
    ("LTCS_WIN", "SLTCS_WIN"),
    ("ltcsrc-", "sltcsrc-"),
    ("H-LTCSRC-", "H-SLTCSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# LTCS×signed-return lag-1 crosscorr window (a priori).",
        "# SLTCS×signed-return lag-1 crosscorr window (a priori).",
    )
    text = text.replace(
        "# Large-trade-count-share rolling window (a priori).",
        "# Signed-large-trade-count-share rolling window (a priori).",
    )
    text = re.sub(r"(LARGE_K = 1\.5\n)+", "LARGE_K = 1.5\n", text)
    if "LARGE_K = 1.5" not in text:
        text = text.replace(
            "SLTCS_WIN = 24\nVOL_FLOOR = 1.0\n",
            "SLTCS_WIN = 24\nVOL_FLOOR = 1.0\nLARGE_K = 1.5\n",
        )
    s0 = text.find("def signed_large_trade_count_share_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_signed_large_trade_count_share_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_large_trade_count_share_return_crosscorr_htf(", g_body)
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
            '    "SLTCSRC_WIN",\n'
            '    "SLTCS_WIN",\n'
            '    "VOL_FLOOR",\n'
            '    "LARGE_K",\n'
            '    "assert_signed_large_trade_count_share_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "signed_large_trade_count_share_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_sltcsrc_climax",\n'
            '    "find_sltcsrc_fade",\n'
            '    "sltcsrc_side",\n'
            '    "register_signed_large_trade_count_share_return_crosscorr_htf_runners",\n'
            '    "strat_signed_large_trade_count_share_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace("UPSTREAM_SLTSARC", "UPSTREAM_LTCSARC")
    tv = tv.replace(
        "thick_edge_signed_large_trade_share_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_large_trade_count_share_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # Guard against signed_signed if any prior insert
    tv = tv.replace(
        "thick_edge_signed_signed_large_trade_count_share_return_crosscorr_htf_2026_12_10",
        "thick_edge_signed_large_trade_count_share_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "signed-large-trade-count-share-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "signed-large-trade-count-share-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after signed-large-trade-count-share-return-crosscorr "\n'
        '    "(LTS/SLTS/LTCS×{r,|r|} done; SLTCS×r this layer; SLTCS climax exhausted): "\n'
        '    "signed-large-trade-count-share-abs-return-crosscorr-htf — SLTCS × |r| "\n'
        '    "(!= SLTCSRC; != LTCSARC/LTCSRC; != SLTSARC/SLTSRC; != LTSARC/LTSRC; "\n'
        '    "!= TSARC/TSRC; != LTS/SLTS/LTCS/SLTCS/TS/TD climax; != TDARC/TDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "signed-large-trade-count-share-return-crosscorr "\n'
        '            "(SLTCSRC=lag-1 centered cross-corr of signed large-trade "\n'
        '            "count share SLTCS and signed mid r; |rho| climax then fade "\n'
        '            "-> SltcsrcFade/With/Both); != SLTCS climax; != LTCS unsigned×r; "\n'
        '            "!= SLTS volume×r; != LTCSARC/LTCSRC; != SLTSARC/SLTSRC; "\n'
        '            "!= LTSARC/LTSRC; != TSARC/TSRC; != TDARC/TDRC; "\n'
        '            "!= QDARC/QDRC; != QARARC/QARRC; != TQRARC/TQRRC; "\n'
        '            "!= ITSARC/ITSRC; != ICXARC/ICXRC; != IASARC/IASRC; "\n'
        '            "!= PTISARC/PTISRC; != TIDARC/TIDRC; != DRARC/DRRC; "\n'
        '            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud |r|/V"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_large_trade_count_share_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_signed_large_trade_share_abs_return_crosscorr": True,',
            '"not_large_trade_count_share_abs_return_crosscorr": True,\n'
            '            "large_trade_count_share_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_large_trade_count_share_return_crosscorr": True,\n'
            '            "large_trade_count_share_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_large_trade_count_share_climax": True,\n'
            '            "signed_large_trade_count_share_climax_exhausted_honored": True,\n'
            '            "not_signed_large_trade_share_abs_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ltcsrc_admitted",
        "session_order_token_ortho_base_plus_sltcsrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_LTCSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_signed_large_trade_count_share_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_LTCSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_large_trade_count_share_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "large_trade_count_share_return_crosscorr_climax_then_fade",
        "signed_large_trade_count_share_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "large-trade-count-share-return-crosscorr fade often clusters",
        "signed-large-trade-count-share-return-crosscorr fade often clusters",
    )
    tv = tv.replace(
        "large-trade-count-share-return lag-1 crosscorr climax→fade",
        "signed-large-trade-count-share-return lag-1 crosscorr climax→fade",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: signed-large-trade-count-share-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.signed_large_trade_count_share_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
