"""Regenerate resilience-half-life-return-crosscorr from QSRC (RHL × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/quote_slope_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/quote_slope_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/resilience_half_life_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/resilience_half_life_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_resilience_half_life_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: resilience-half-life-return-crosscorr HTF.

HL-range recovery half-life (RHL) × signed mid r lag-1 crosscorr climax→fade.
≠ QSARC/QSRC; ≠ QS climax; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC; ≠ HSARC/HSRC;
≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC;
≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ RHL climax level; ≠ Amihud; ≠ MEANREV_STAT OU HL;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — resilience-half-life-return-crosscorr-htf
Upstream: quote-slope-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (QS×{r,|r|} done).
RHL×r lag-1; ≠ QSARC/QSRC; ≠ RHL climax; ≠ Amihud; ≠ OU HL.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def resilience_half_life_return_crosscorr_series(
    bars: np.ndarray,
    win: int = RHRC_WIN,
    rhl_win: int = RHL_WIN,
    rhl_max: int = RHL_MAX_H1,
    look: int = LOOK_H1,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of RHL intensity and signed mid r.

    RHL = rolling mean of completed HL-range recovery half-lives after thin-book
    range shocks (RHL_WIN=24; RHL_MAX H1=12/H4=6 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ RHL climax on intensity level; ≠ QS λ×r; ≠ Amihud |r|/V; ≠ OU price HL.
    """
    if win < 4:
        raise ValueError("rhrc win must be >= 4")
    if rhl_win < 4:
        raise ValueError("rhl_win must be >= 4")
    if rhl_max < 1:
        raise ValueError("rhl_max must be >= 1")
    if look < 4:
        raise ValueError("look must be >= 4")

    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )

    mid = _mid_series(bars)
    rhl, _ = resilience_half_life_series(
        bars, win=rhl_win, rhl_max=rhl_max, look=look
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
    warm = win + rhl_win + rhl_max + 1
    for i in range(warm, n):
        sw = rhl[i - win + 1 : i + 1]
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
    side, j = find_rhrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if rhrc_side(1, "RhrcFade") != -1 or rhrc_side(1, "RhrcWith") != 1:
        raise RuntimeError("sides")
    if not is_rhrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating slow/fast RHL blocks co-move with signed mid r
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        slow = ((i // 48) % 2) == 0
        sign = 1.0 if slow else -1.0
        phase = i % 16
        shock = phase == 4
        elev = (0 <= (phase - 4) <= 10) if slow else (0 <= (phase - 4) <= 1)
        thin = shock or elev
        step = ((0.45 if shock else 0.08) if thin else 0.01) * sign
        mid = mid + step
        half = 1.5 if shock else (0.9 if elev else 0.04)
        vol = 5.0 if thin else 6000.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = mid + half * 0.6 * sign
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = resilience_half_life_return_crosscorr_series(
        bars_hi, win=RHRC_WIN, rhl_win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    warm = RHRC_WIN + RHL_WIN + RHL_MAX_H1 + 1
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
    rho_flat, _ = resilience_half_life_return_crosscorr_series(
        bars_flat, win=RHRC_WIN, rhl_win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.quote_slope_return_crosscorr_htf_strats_v1 import (
        quote_slope_return_crosscorr_series,
    )
    from a6research.quote_slope_abs_return_crosscorr_htf_strats_v1 import (
        quote_slope_abs_return_crosscorr_series,
    )
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    qsrc, _ = quote_slope_return_crosscorr_series(
        bars_hi, win=24, qs_win=24, qs_lag=0
    )
    qsarc, _ = quote_slope_abs_return_crosscorr_series(
        bars_hi, win=24, qs_win=24, qs_lag=0
    )
    if np.allclose(ah, np.nan_to_num(qsrc[lo:], nan=0.0)):
        raise RuntimeError("=QSRC")
    if np.allclose(ah, np.nan_to_num(qsarc[lo:], nan=0.0)):
        raise RuntimeError("=QSARC")
    d = ah - np.nan_to_num(qsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(qsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div QSRC")
    rhl, _ = resilience_half_life_series(
        bars_hi, win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    if np.allclose(ah, np.nan_to_num(rhl[lo:], nan=0.0)):
        raise RuntimeError("=RHL climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("quote_slope_return_crosscorr_htf", "resilience_half_life_return_crosscorr_htf"),
    ("quote_slope_return_crosscorr_series", "resilience_half_life_return_crosscorr_series"),
    ("quote-slope-return-crosscorr", "resilience-half-life-return-crosscorr"),
    ("QUOTE_SLOPE_RETURN_CROSSCORR", "RESILIENCE_HALF_LIFE_RETURN_CROSSCORR"),
    ("QsrcFade", "RhrcFade"),
    ("QsrcWith", "RhrcWith"),
    ("QsrcBoth", "RhrcBoth"),
    ("is_qsrc_climax", "is_rhrc_climax"),
    ("find_qsrc_fade", "find_rhrc_fade"),
    ("qsrc_side", "rhrc_side"),
    ("qsrc_win", "rhrc_win"),
    ("QSRC_WIN", "RHRC_WIN"),
    ("QSRCHTF", "RHRCHTF"),
    ("THICK_EDGE_QSRCHTF", "THICK_EDGE_RHRCHTF"),
    ("THICK_EDGE_QSRC", "THICK_EDGE_RHRC"),
    ("THICK_EDGE_ESRC", "THICK_EDGE_RHRC"),
    ("qs_win", "rhl_win"),
    ("QS_WIN", "RHL_WIN"),
    ("qs_lag", "rhl_max"),
    ("QS_LAG", "RHL_MAX_H1"),
    ("qsrc-", "rhrc-"),
    ("H-QSRC-", "H-RHRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Import RHL constants alongside RHRC_WIN
    text = text.replace(
        "RHRC_WIN = 24\nRHL_WIN = 24\nRHL_MAX_H1 = 0\n",
        "RHRC_WIN = 24\nRHL_WIN = 24\nRHL_MAX_H1 = 12\nRHL_MAX_H4 = 6\n",
    )
    if "RHL_MAX_H1" not in text.split("RHRC_WIN")[0] and "RHL_MAX_H1 =" not in text[:900]:
        text = text.replace(
            "RHRC_WIN = 24\nRHL_WIN = 24\n",
            "RHRC_WIN = 24\nRHL_WIN = 24\nRHL_MAX_H1 = 12\nRHL_MAX_H4 = 6\n",
        )
    # If QS_LAG=0 became RHL_MAX_H1=0, fix it
    text = text.replace("RHL_MAX_H1 = 0\n", "RHL_MAX_H1 = 12\nRHL_MAX_H4 = 6\n")
    s0 = text.find("def resilience_half_life_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_resilience_half_life_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_resilience_half_life_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Strat: accept rhl_max H1 or H4; pass look into series
    text = text.replace(
        "rhl_win = int(params.get(\"rhl_win\", RHL_WIN))\n"
        "    rhl_max = int(params.get(\"rhl_max\", RHL_MAX_H1))\n",
        "rhl_win = int(params.get(\"rhl_win\", RHL_WIN))\n"
        "    rhl_max = int(params.get(\"rhl_max\", RHL_MAX_H1))\n",
    )
    text = text.replace(
        "if look < 4 or fade_max < 1 or rhrc_win != RHRC_WIN or rhl_win != RHL_WIN:\n"
        "        return []\n",
        "if look < 4 or fade_max < 1 or rhrc_win != RHRC_WIN or rhl_win != RHL_WIN:\n"
        "        return []\n"
        "    if rhl_max not in (RHL_MAX_H1, RHL_MAX_H4):\n"
        "        return []\n",
    )
    # Fix series call in strat if still qs-shaped
    old_call = (
        "bars, win=rhrc_win, rhl_win=rhl_win, rhl_max=rhl_max\n"
        "    )"
    )
    if "rhl_max=rhl_max" not in text[text.find("def strat_resilience") :]:
        text = text.replace(
            "bars, win=rhrc_win, rhl_win=rhl_win, rhl_max=rhl_max\n    )",
            "bars, win=rhrc_win, rhl_win=rhl_win, rhl_max=rhl_max, look=look\n    )",
        )
        # After rename, strat may still call with qs-like kwargs that became rhl_*
        text = re.sub(
            r"resilience_half_life_return_crosscorr_series\(\s*"
            r"bars, win=rhrc_win, rhl_win=rhl_win, rhl_max=rhl_max\s*\)",
            "resilience_half_life_return_crosscorr_series(\n"
            "        bars, win=rhrc_win, rhl_win=rhl_win, rhl_max=rhl_max, look=look\n"
            "    )",
            text,
            count=1,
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
            '    "RHRC_WIN",\n'
            '    "RHL_WIN",\n'
            '    "RHL_MAX_H1",\n'
            '    "RHL_MAX_H4",\n'
            '    "assert_resilience_half_life_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "resilience_half_life_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_rhrc_climax",\n'
            '    "find_rhrc_fade",\n'
            '    "rhrc_side",\n'
            '    "register_resilience_half_life_return_crosscorr_htf_runners",\n'
            '    "strat_resilience_half_life_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_quote_slope_return_crosscorr_htf_2026_12_10",
        "thick_edge_resilience_half_life_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_ESRSARC", "UPSTREAM_QSARC")
    tv = tv.replace(
        "thick_edge_espread_rspread_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_quote_slope_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    # Fix RHL_MAX constants in imports / TF
    tv = tv.replace("RHL_MAX_H1 = 0\n", "")
    # Ensure strats imports include RHL_MAX_H4
    tv = tv.replace(
        "RHRC_WIN,\n    RHL_WIN,\n    RHL_MAX_H1,\n",
        "RHRC_WIN,\n    RHL_WIN,\n    RHL_MAX_H1,\n    RHL_MAX_H4,\n",
    )
    if "RHL_MAX_H4," not in tv.split("MODE_NAMES")[0]:
        tv = tv.replace(
            "    RHL_MAX_H1,\n    MODE_NAMES,",
            "    RHL_MAX_H1,\n    RHL_MAX_H4,\n    MODE_NAMES,",
        )
    # TF_SPECS: H1 rhl_max=12, H4 rhl_max=6
    # After rename both TFs may have "rhl_max": RHL_MAX_H1
    # Fix second TF block
    parts = tv.split('"tf": "H4"', 1)
    if len(parts) == 2:
        h4 = parts[1]
        h4 = h4.replace('"rhl_max": RHL_MAX_H1', '"rhl_max": RHL_MAX_H4', 1)
        # also literal 0 from QS_LAG
        h4 = h4.replace('"rhl_max": 0', '"rhl_max": RHL_MAX_H4', 1)
        tv = parts[0] + '"tf": "H4"' + h4
    tv = tv.replace('"rhl_max": 0', '"rhl_max": RHL_MAX_H1')
    # cell_id: include M{rhl_max}
    tv = tv.replace(
        "f\"-I{int(spec['rhl_win'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
        "f\"-I{int(spec['rhl_win'])}\"\n"
        "        f\"-M{int(spec['rhl_max'])}\"\n"
        "        f\"-TS{int(spec['time_stop_bars'])}\"",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "resilience-half-life-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "resilience-half-life-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after resilience-half-life-return-crosscorr "\n'
        '    "(QS×{r,|r|} done; RHL×r this layer): "\n'
        '    "resilience-half-life-abs-return-crosscorr-htf — RHL × |r| "\n'
        '    "(!= RHRC; != RHL climax; != QSARC/QSRC; != Amihud; != OU HL)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "resilience-half-life-return-crosscorr "\n'
        '            "(RHRC=lag-1 centered cross-corr of HL-range recovery "\n'
        '            "half-life intensity RHL and signed mid r; |rho| climax then fade -> "\n'
        '            "RhrcFade/With/Both); != RHL climax level; != QSARC/QSRC; "\n'
        '            "!= ESRSARC/ESRSRC; != MRARC/MRRC; != HSARC/HSRC; "\n'
        '            "!= HGARC/HGRC; != GHRC/GHARC; != PINRC/PINARC; "\n'
        '            "!= ABRC/ABARC; != VPINRC/VPINARC; != KLRC/KLARC; "\n'
        '            "!= OFIRC/OFIARC; != Amihud |r|/V; != OU price HL"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_quote_slope_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_quote_slope_return_crosscorr": True,',
            '"not_quote_slope_abs_return_crosscorr": True,\n'
            '            "quote_slope_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_slope_return_crosscorr": True,',
        )
        if "not_quote_slope_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"quote_slope_return_crosscorr_exhausted_honored": True,',
                '"quote_slope_return_crosscorr_exhausted_honored": True,\n'
                '            "not_quote_slope_abs_return_crosscorr": True,\n'
                '            "quote_slope_abs_return_crosscorr_exhausted_honored": True,',
            )
    # Mark not RHL climax
    if "not_resilience_half_life_climax" not in tv:
        tv = tv.replace(
            '"not_resilience_half_life": True,',
            '"not_resilience_half_life": True,\n'
            '            "not_resilience_half_life_climax": True,\n'
            '            "resilience_half_life_climax_exhausted_honored": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_qsrc_admitted",
        "session_order_token_ortho_base_plus_rhrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_QSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_resilience_half_life_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_QSARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_quote_slope_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "quote_slope_return_crosscorr_climax_then_fade",
        "resilience_half_life_return_crosscorr_climax_then_fade",
    )
    # A priori session comment
    tv = tv.replace(
        "quote-slope-return-crosscorr fade often clusters",
        "resilience-half-life-return-crosscorr fade often clusters",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: resilience-half-life-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.resilience_half_life_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
