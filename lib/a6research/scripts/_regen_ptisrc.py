"""Regenerate perm-temp-impact-share-return-crosscorr from TIDRC (PTIS × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/temp_impact_decay_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/temp_impact_decay_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/perm_temp_impact_share_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/perm_temp_impact_share_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_perm_temp_impact_share_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: perm-temp-impact-share-return-crosscorr HTF.

Permanent/temp impact share (PTIS) × signed mid r lag-1 crosscorr climax→fade.
≠ TIDARC/TIDRC; ≠ TID climax; ≠ PTIS climax; ≠ DRARC/DRRC; ≠ RHARC/RHRC;
≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC;
≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC;
≠ OFIRC/OFIARC; ≠ Amihud; ≠ Kyle permanent λ; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — perm-temp-impact-share-return-crosscorr-htf
Upstream: temp-impact-decay-abs-return-crosscorr 1/24 PASS_BELOW_0P61 (TID×{r,|r|} done).
PTIS×r lag-1; ≠ TIDARC/TIDRC; ≠ PTIS climax; ≠ TID climax; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def perm_temp_impact_share_return_crosscorr_series(
    bars: np.ndarray,
    win: int = PTISRC_WIN,
    ptis_win: int = PTIS_WIN,
    perm_h: int = PERM_H_H1,
    shock_mult: float = SHOCK_MULT,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of PTIS intensity and signed mid r.

    PTIS = rolling mean of completed permanent residual shares after
    signed-volume shocks (PTIS_WIN=24; PERM_H H1=12/H4=6 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ PTIS climax on intensity level; ≠ TID HL; ≠ DR; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("ptisrc win must be >= 4")
    if ptis_win < 4:
        raise ValueError("ptis_win must be >= 4")
    if perm_h < 1:
        raise ValueError("perm_h must be >= 1")

    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )

    mid = _mid_series(bars)
    ptis, _ = perm_temp_impact_share_series(
        bars, win=ptis_win, perm_h=perm_h, shock_mult=shock_mult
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
    warm = win + ptis_win + perm_h + 1
    for i in range(warm, n):
        sw = ptis[i - win + 1 : i + 1]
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
    side, j = find_ptisrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if ptisrc_side(1, "PtisrcFade") != -1 or ptisrc_side(1, "PtisrcWith") != 1:
        raise RuntimeError("sides")
    if not is_ptisrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating permanent-sticky vs temp-fade blocks co-move with signed mid r
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        sticky = ((i // 48) % 2) == 0
        sign = 1.0 if sticky else -1.0
        phase = i % 16
        shock = phase == 4
        if sticky:
            # permanent: mid jumps and stays displaced through PERM_H
            hold = 0 <= (phase - 4) <= 12
            step = (0.80 if shock else (0.0 if hold else 0.01)) * sign
            mid = mid + step
            half = 0.12
            vol = 8000.0 if shock else 1200.0
            close = mid + half * 0.85 * sign if shock else mid + half * 0.1 * sign
        else:
            # temp-fade: jump then full revert within PERM_H
            if shock:
                mid = mid + 0.80 * sign
                half = 0.12
                vol = 8000.0
                close = mid + half * 0.85 * sign
            elif 5 <= phase <= 15:
                # linear-ish revert toward pre-shock
                mid = mid - (0.80 / 11.0) * sign
                half = 0.10
                vol = 1200.0
                close = mid
            else:
                mid = mid + 0.01 * sign
                half = 0.08
                vol = 1200.0
                close = mid
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = perm_temp_impact_share_return_crosscorr_series(
        bars_hi, win=PTISRC_WIN, ptis_win=PTIS_WIN, perm_h=PERM_H_H1
    )
    warm = PTISRC_WIN + PTIS_WIN + PERM_H_H1 + 1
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
    rho_flat, _ = perm_temp_impact_share_return_crosscorr_series(
        bars_flat, win=PTISRC_WIN, ptis_win=PTIS_WIN, perm_h=PERM_H_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.temp_impact_decay_return_crosscorr_htf_strats_v1 import (
        temp_impact_decay_return_crosscorr_series,
    )
    from a6research.temp_impact_decay_abs_return_crosscorr_htf_strats_v1 import (
        temp_impact_decay_abs_return_crosscorr_series,
    )
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    tidrc, _ = temp_impact_decay_return_crosscorr_series(
        bars_hi, win=24, tid_win=24, tid_max=12
    )
    tidarc, _ = temp_impact_decay_abs_return_crosscorr_series(
        bars_hi, win=24, tid_win=24, tid_max=12
    )
    if np.allclose(ah, np.nan_to_num(tidrc[lo:], nan=0.0)):
        raise RuntimeError("=TIDRC")
    if np.allclose(ah, np.nan_to_num(tidarc[lo:], nan=0.0)):
        raise RuntimeError("=TIDARC")
    d = ah - np.nan_to_num(tidrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tidrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TIDRC")
    ptis, _ = perm_temp_impact_share_series(
        bars_hi, win=PTIS_WIN, perm_h=PERM_H_H1
    )
    if np.allclose(ah, np.nan_to_num(ptis[lo:], nan=0.0)):
        raise RuntimeError("=PTIS climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("temp_impact_decay_return_crosscorr_htf", "perm_temp_impact_share_return_crosscorr_htf"),
    ("temp_impact_decay_return_crosscorr_series", "perm_temp_impact_share_return_crosscorr_series"),
    ("temp-impact-decay-return-crosscorr", "perm-temp-impact-share-return-crosscorr"),
    ("TEMP_IMPACT_DECAY_RETURN_CROSSCORR", "PERM_TEMP_IMPACT_SHARE_RETURN_CROSSCORR"),
    ("TidrcFade", "PtisrcFade"),
    ("TidrcWith", "PtisrcWith"),
    ("TidrcBoth", "PtisrcBoth"),
    ("is_tidrc_climax", "is_ptisrc_climax"),
    ("find_tidrc_fade", "find_ptisrc_fade"),
    ("tidrc_side", "ptisrc_side"),
    ("tidrc_win", "ptisrc_win"),
    ("TIDRC_WIN", "PTISRC_WIN"),
    ("TIDRCHTF", "PTISRCHTF"),
    ("THICK_EDGE_TIDRCHTF", "THICK_EDGE_PTISRCHTF"),
    ("THICK_EDGE_TIDRC", "THICK_EDGE_PTISRC"),
    ("tid_win", "ptis_win"),
    ("TID_WIN", "PTIS_WIN"),
    ("tid_max", "perm_h"),
    ("TID_MAX_H1", "PERM_H_H1"),
    ("TID_MAX_H4", "PERM_H_H4"),
    ("tidrc-", "ptisrc-"),
    ("H-TIDRC-", "H-PTISRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # After replace, TID constants become PTIS/PERM; inject SHOCK_MULT if missing
    if "SHOCK_MULT" not in text.split("MODE_NAMES", 1)[0] + text[
        text.find("MODE_NAMES") : text.find("MODE_NAMES") + 400
    ]:
        text = text.replace(
            "PERM_H_H4 = 6\n",
            "PERM_H_H4 = 6\nSHOCK_MULT = 2.0\n",
            1,
        )
    text = text.replace(
        "# TID×signed-return lag-1 crosscorr window (a priori).",
        "# PTIS×signed-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def perm_temp_impact_share_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_perm_temp_impact_share_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_perm_temp_impact_share_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Fix strat param validation: shock_mult optional; ensure series call passes shock_mult
    text = text.replace(
        "bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h\n",
        "bars, win=ptisrc_win, ptis_win=ptis_win, perm_h=perm_h, shock_mult=SHOCK_MULT\n",
    )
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
            '    "PTISRC_WIN",\n'
            '    "PTIS_WIN",\n'
            '    "PERM_H_H1",\n'
            '    "PERM_H_H4",\n'
            '    "SHOCK_MULT",\n'
            '    "assert_perm_temp_impact_share_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "perm_temp_impact_share_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_ptisrc_climax",\n'
            '    "find_ptisrc_fade",\n'
            '    "ptisrc_side",\n'
            '    "register_perm_temp_impact_share_return_crosscorr_htf_runners",\n'
            '    "strat_perm_temp_impact_share_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_temp_impact_decay_return_crosscorr_htf_2026_12_10",
        "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_DRARC", "UPSTREAM_TIDARC")
    tv = tv.replace(
        "thick_edge_depth_replenishment_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_temp_impact_decay_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # Import SHOCK_MULT in v1 if needed
    if "SHOCK_MULT" not in tv.split("FAMILY", 1)[0]:
        tv = tv.replace(
            "PERM_H_H4,\n",
            "PERM_H_H4,\n    SHOCK_MULT,\n",
            1,
        )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "perm-temp-impact-share-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "perm-temp-impact-share-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after perm-temp-impact-share-return-crosscorr "\n'
        '    "(TID×{r,|r|} done; PTIS×r this layer): "\n'
        '    "perm-temp-impact-share-abs-return-crosscorr-htf — PTIS × |r| "\n'
        '    "(!= PTISRC; != PTIS climax; != TIDARC/TIDRC; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "perm-temp-impact-share-return-crosscorr "\n'
        '            "(PTISRC=lag-1 centered cross-corr of permanent/temp impact "\n'
        '            "share intensity PTIS and signed mid r; |rho| climax then fade -> "\n'
        '            "PtisrcFade/With/Both); != PTIS climax level; != TIDARC/TIDRC; "\n'
        '            "!= TID climax; != DRARC/DRRC; != RHARC/RHRC; != QSARC/QSRC; "\n'
        '            "!= ESRSARC/ESRSRC; != MRARC/MRRC; != HSARC/HSRC; "\n'
        '            "!= HGARC/HGRC; != GHRC/GHARC; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; "\n'
        '            "!= OFIRC/OFIARC; != Amihud |r|/V; != Kyle permanent λ"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_temp_impact_decay_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_temp_impact_decay_return_crosscorr": True,',
            '"not_temp_impact_decay_abs_return_crosscorr": True,\n'
            '            "temp_impact_decay_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_temp_impact_decay_return_crosscorr": True,',
        )
        if "not_temp_impact_decay_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"temp_impact_decay_return_crosscorr_exhausted_honored": True,',
                '"temp_impact_decay_return_crosscorr_exhausted_honored": True,\n'
                '            "not_temp_impact_decay_abs_return_crosscorr": True,\n'
                '            "temp_impact_decay_abs_return_crosscorr_exhausted_honored": True,',
            )
    if "not_perm_temp_impact_share_climax" not in tv:
        tv = tv.replace(
            '"not_temp_impact_decay_climax": True,',
            '"not_temp_impact_decay_climax": True,\n'
            '            "not_perm_temp_impact_share_climax": True,\n'
            '            "perm_temp_impact_share_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_tidrc_admitted",
        "session_order_token_ortho_base_plus_ptisrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_TIDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_perm_temp_impact_share_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_TIDARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_temp_impact_decay_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "temp_impact_decay_return_crosscorr_climax_then_fade",
        "perm_temp_impact_share_return_crosscorr_climax_then_fade",
    )
    tv = tv.replace(
        "temp-impact-decay-return-crosscorr fade often clusters",
        "perm-temp-impact-share-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: perm-temp-impact-share-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.perm_temp_impact_share_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
