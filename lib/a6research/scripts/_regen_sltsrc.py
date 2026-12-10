"""Regenerate signed-large-trade-share-return-crosscorr from LTSRC (SLTS × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/large_trade_share_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/large_trade_share_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/signed_large_trade_share_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/signed_large_trade_share_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_signed_large_trade_share_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-large-trade-share-return-crosscorr HTF.

Signed large-trade volume share SLTS=sum(sV|V≥k·μ)/sum(V) × signed mid r lag-1 crosscorr climax→fade.
≠ LTSARC/LTSRC; ≠ TSARC/TSRC; ≠ LTS/SLTS climax; ≠ TS climax; ≠ TD climax; ≠ TDARC/TDRC;
≠ trade-size-dispersion/skew/kurtosis; ≠ QDARC/QDRC; ≠ QARARC/QARRC;
≠ TQRARC/TQRRC; ≠ ITSARC/ITSRC; ≠ ICXARC/ICXRC; ≠ IASARC/IASRC; ≠ PTISARC/PTISRC;
≠ TIDARC/TIDRC; ≠ DRARC/DRRC; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC;
≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC;
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-large-trade-share-return-crosscorr-htf
Upstream: large-trade-share-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (LTS×{r,|r|} done; claim≈0.2782%/day).
SLTS×r lag-1; ≠ LTSARC/LTSRC; ≠ TSARC/TSRC; ≠ LTS/SLTS/TS/TD climax; ≠ TDARC/TDRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def signed_large_trade_share_return_crosscorr_series(
    bars: np.ndarray,
    win: int = SLTSRC_WIN,
    slts_win: int = SLTS_WIN,
    vol_floor: float = VOL_FLOOR,
    large_k: float = LARGE_K,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of SLTS intensity and signed mid r.

    SLTS = sum(signed_V | V≥large_k·μ) / sum(V) on trade-event bars over slts_win
    (SLTS_WIN=24; VOL_FLOOR=1.0; LARGE_K=1.5 a priori). Signed dual of LTS share.
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ SLTS climax on share level; ≠ LTS unsigned×r; ≠ TS mean×r; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("sltsrc win must be >= 4")
    if slts_win < 4:
        raise ValueError("slts_win must be >= 4")
    if large_k <= 1.0 + EPS:
        raise ValueError("large_k must be > 1")

    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    mid = _mid_series(bars)
    slts, _ = signed_large_trade_share_series(
        bars, win=slts_win, vol_floor=vol_floor, large_k=large_k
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
    warm = win + slts_win + 2
    for i in range(warm, n):
        sw = slts[i - win + 1 : i + 1]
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
    side, j = find_sltsrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if sltsrc_side(1, "SltsrcFade") != -1 or sltsrc_side(1, "SltsrcWith") != 1:
        raise RuntimeError("sides")
    if not is_sltsrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High |SLTS| blocks: sparse fat buy/sell prints co-move with signed drift.
    # Low |SLTS|: uniform small. Signed share ≠ unsigned LTS ranking.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        hi_share = ((i // 80) % 2) == 0
        step = i // 20
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if hi_share:
            m = base + 0.08 * step * sgn
            vol = 8000.0 if (i % 12) == 0 else 100.0
            # CLV extreme toward sgn so signed_V aligns with drift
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
    rho_hi, _ = signed_large_trade_share_return_crosscorr_series(
        bars_hi, win=SLTSRC_WIN, slts_win=SLTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    warm = SLTSRC_WIN + SLTS_WIN + 2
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
    rho_flat, _ = signed_large_trade_share_return_crosscorr_series(
        bars_flat, win=SLTSRC_WIN, slts_win=SLTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.large_trade_share_return_crosscorr_htf_strats_v1 import (
        large_trade_share_return_crosscorr_series,
    )
    from a6research.large_trade_share_abs_return_crosscorr_htf_strats_v1 import (
        large_trade_share_abs_return_crosscorr_series,
    )
    from a6research.trade_size_return_crosscorr_htf_strats_v1 import (
        trade_size_return_crosscorr_series,
    )
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )
    from a6research.large_trade_share_htf_strats_v1 import (
        large_trade_share_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ltsrc, _ = large_trade_share_return_crosscorr_series(
        bars_hi, win=24, lts_win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    ltsarc, _ = large_trade_share_abs_return_crosscorr_series(
        bars_hi, win=24, lts_win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    tsrc, _ = trade_size_return_crosscorr_series(
        bars_hi, win=24, ts_win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(ah, np.nan_to_num(ltsrc[lo:], nan=0.0)):
        raise RuntimeError("=LTSRC")
    if np.allclose(ah, np.nan_to_num(ltsarc[lo:], nan=0.0)):
        raise RuntimeError("=LTSARC")
    if np.allclose(ah, np.nan_to_num(tsrc[lo:], nan=0.0)):
        raise RuntimeError("=TSRC")
    d = ah - np.nan_to_num(ltsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(ltsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div LTSRC")
    slts, _ = signed_large_trade_share_series(
        bars_hi, win=SLTS_WIN, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(slts[lo:], nan=0.0)):
        raise RuntimeError("=SLTS climax")
    lts, _ = large_trade_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR, large_k=LARGE_K
    )
    if np.allclose(ah, np.nan_to_num(lts[lo:], nan=0.0)):
        raise RuntimeError("=LTS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("large_trade_share_return_crosscorr_htf", "signed_large_trade_share_return_crosscorr_htf"),
    ("large_trade_share_return_crosscorr_series", "signed_large_trade_share_return_crosscorr_series"),
    ("large-trade-share-return-crosscorr", "signed-large-trade-share-return-crosscorr"),
    ("LARGE_TRADE_SHARE_RETURN_CROSSCORR", "SIGNED_LARGE_TRADE_SHARE_RETURN_CROSSCORR"),
    ("LtsrcFade", "SltsrcFade"),
    ("LtsrcWith", "SltsrcWith"),
    ("LtsrcBoth", "SltsrcBoth"),
    ("is_ltsrc_climax", "is_sltsrc_climax"),
    ("find_ltsrc_fade", "find_sltsrc_fade"),
    ("ltsrc_side", "sltsrc_side"),
    ("ltsrc_win", "sltsrc_win"),
    ("LTSRC_WIN", "SLTSRC_WIN"),
    ("LTSRCHTF", "SLTSRCHTF"),
    ("THICK_EDGE_LTSRCHTF", "THICK_EDGE_SLTSRCHTF"),
    ("THICK_EDGE_LTSRC", "THICK_EDGE_SLTSRC"),
    ("lts_win", "slts_win"),
    ("LTS_WIN", "SLTS_WIN"),
    ("ltsrc-", "sltsrc-"),
    ("H-LTSRC-", "H-SLTSRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# LTS×signed-return lag-1 crosscorr window (a priori).",
        "# SLTS×signed-return lag-1 crosscorr window (a priori).",
    )
    text = text.replace(
        "# Large-trade-share rolling window (a priori).",
        "# Signed-large-trade-share rolling window (a priori).",
    )
    # Fix LARGE_K injection after LTS→SLTS rename
    text = text.replace(
        "SLTS_WIN = 24\nVOL_FLOOR = 1.0\n",
        "SLTS_WIN = 24\nVOL_FLOOR = 1.0\nLARGE_K = 1.5\n",
    )
    # Deduplicate if already present from source
    text = re.sub(
        r"(LARGE_K = 1\.5\n)+",
        "LARGE_K = 1.5\n",
        text,
    )
    s0 = text.find("def signed_large_trade_share_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_signed_large_trade_share_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_large_trade_share_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Do not rewrite geom's intentional LTS climax import; series body already
    # imports signed_large_trade_share_series directly.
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
            '    "SLTSRC_WIN",\n'
            '    "SLTS_WIN",\n'
            '    "VOL_FLOOR",\n'
            '    "LARGE_K",\n'
            '    "assert_signed_large_trade_share_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "signed_large_trade_share_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_sltsrc_climax",\n'
            '    "find_sltsrc_fade",\n'
            '    "sltsrc_side",\n'
            '    "register_signed_large_trade_share_return_crosscorr_htf_runners",\n'
            '    "strat_signed_large_trade_share_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace("UPSTREAM_TSARC", "UPSTREAM_LTSARC")
    tv = tv.replace(
        "thick_edge_trade_size_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_large_trade_share_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # After REPLS, OUT_DIR becomes thick_edge_signed_large_... (from
    # thick_edge_large_... → thick_edge_signed_large_...). Avoid a prior
    # explicit signed_ insert that would yield signed_signed_.
    tv = tv.replace(
        "thick_edge_signed_signed_large_trade_share_return_crosscorr_htf_2026_12_10",
        "thick_edge_signed_large_trade_share_return_crosscorr_htf_2026_12_10",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "signed-large-trade-share-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "signed-large-trade-share-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after signed-large-trade-share-return-crosscorr "\n'
        '    "(LTS×{r,|r|} done; SLTS×r this layer; LTS/SLTS climax already exhausted): "\n'
        '    "signed-large-trade-share-abs-return-crosscorr-htf — SLTS × |r| "\n'
        '    "(!= SLTSRC; != LTSARC/LTSRC; != TSARC/TSRC; != LTS/SLTS/TS/TD climax; "\n'
        '    "!= TDARC/TDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "signed-large-trade-share-return-crosscorr "\n'
        '            "(SLTSRC=lag-1 centered cross-corr of signed large-trade "\n'
        '            "volume share SLTS=sum(sV|V>=k*mu)/sum(V) and signed mid r; "\n'
        '            "|rho| climax then fade -> SltsrcFade/With/Both); != SLTS climax; "\n'
        '            "!= LTS unsigned×r; != LTSARC/LTSRC; != TSARC/TSRC; != TDARC/TDRC; "\n'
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
    if "not_large_trade_share_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_trade_size_abs_return_crosscorr": True,',
            '"not_large_trade_share_abs_return_crosscorr": True,\n'
            '            "large_trade_share_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_large_trade_share_return_crosscorr": True,\n'
            '            "large_trade_share_return_crosscorr_exhausted_honored": True,\n'
            '            "not_signed_large_trade_share_climax": True,\n'
            '            "signed_large_trade_share_climax_exhausted_honored": True,\n'
            '            "not_trade_size_abs_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ltsrc_admitted",
        "session_order_token_ortho_base_plus_sltsrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_LTSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_signed_large_trade_share_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_LTSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_large_trade_share_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "large_trade_share_return_crosscorr_climax_then_fade",
        "signed_large_trade_share_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "large-trade-share-return-crosscorr fade often clusters",
        "signed-large-trade-share-return-crosscorr fade often clusters",
    )
    tv = tv.replace(
        "large-trade-share-return lag-1 crosscorr climax→fade",
        "signed-large-trade-share-return lag-1 crosscorr climax→fade",
    )
    # Fix import: LTS_WIN → SLTS_WIN already done; ensure LARGE_K present
    if "LARGE_K," not in tv.split("from a6research.signed_large_trade_share_return_crosscorr_htf_strats_v1 import")[1][:800]:
        tv = tv.replace(
            "    VOL_FLOOR,\n",
            "    VOL_FLOOR,\n    LARGE_K,\n",
            1,
        )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: signed-large-trade-share-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.signed_large_trade_share_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
