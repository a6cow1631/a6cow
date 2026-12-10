"""Regenerate resilience-half-life-abs-return-crosscorr from RHRC (RHL × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/resilience_half_life_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/resilience_half_life_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/resilience_half_life_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/resilience_half_life_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_resilience_half_life_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: resilience-half-life-abs-return-crosscorr HTF.

HL-range recovery half-life (RHL) × abs mid |r| lag-1 crosscorr climax→fade.
≠ RHRC (RHL×r); ≠ RHL climax; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC; ≠ MRARC/MRRC;
≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC;
≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud; ≠ OU HL;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — resilience-half-life-abs-return-crosscorr-htf
Upstream: resilience-half-life-return-crosscorr 0/24 FAMILY_EXHAUSTED (RHL×r done).
RHL×|r| lag-1; ≠ RHRC; ≠ RHL climax; ≠ QSARC/QSRC; ≠ Amihud; ≠ OU HL.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def resilience_half_life_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = RHARC_WIN,
    rhl_win: int = RHL_WIN,
    rhl_max: int = RHL_MAX_H1,
    look: int = LOOK_H1,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of RHL intensity and abs mid |r|.

    RHL = rolling mean of completed HL-range recovery half-lives after thin-book
    range shocks (RHL_WIN=24; RHL_MAX H1=12/H4=6 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ RHRC (signed r); ≠ RHL climax on intensity level; ≠ QS λ; ≠ Amihud; ≠ OU HL.
    """
    if win < 4:
        raise ValueError("rharc win must be >= 4")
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
    warm = win + rhl_win + rhl_max + 1
    for i in range(warm, n):
        sw = rhl[i - win + 1 : i + 1]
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
    side, j = find_rharc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if rharc_side(1, "RharcFade") != -1 or rharc_side(1, "RharcWith") != 1:
        raise RuntimeError("sides")
    if not is_rharc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating slow/fast RHL blocks with |mid moves| → RHL co-moves with |r|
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
    rho_hi, _ = resilience_half_life_abs_return_crosscorr_series(
        bars_hi, win=RHARC_WIN, rhl_win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    warm = RHARC_WIN + RHL_WIN + RHL_MAX_H1 + 1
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
    rho_flat, _ = resilience_half_life_abs_return_crosscorr_series(
        bars_flat, win=RHARC_WIN, rhl_win=RHL_WIN, rhl_max=RHL_MAX_H1, look=LOOK_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.resilience_half_life_return_crosscorr_htf_strats_v1 import (
        resilience_half_life_return_crosscorr_series,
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
    rhrc, _ = resilience_half_life_return_crosscorr_series(
        bars_hi, win=24, rhl_win=24, rhl_max=12, look=24
    )
    qsarc, _ = quote_slope_abs_return_crosscorr_series(
        bars_hi, win=24, qs_win=24, qs_lag=0
    )
    if np.allclose(ah, np.nan_to_num(rhrc[lo:], nan=0.0)):
        raise RuntimeError("=RHRC")
    if np.allclose(ah, np.nan_to_num(qsarc[lo:], nan=0.0)):
        raise RuntimeError("=QSARC")
    d = ah - np.nan_to_num(rhrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(rhrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div RHRC")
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
    ("resilience_half_life_return_crosscorr_htf", "resilience_half_life_abs_return_crosscorr_htf"),
    ("resilience_half_life_return_crosscorr_series", "resilience_half_life_abs_return_crosscorr_series"),
    ("resilience-half-life-return-crosscorr", "resilience-half-life-abs-return-crosscorr"),
    ("RESILIENCE_HALF_LIFE_RETURN_CROSSCORR", "RESILIENCE_HALF_LIFE_ABS_RETURN_CROSSCORR"),
    ("RhrcFade", "RharcFade"),
    ("RhrcWith", "RharcWith"),
    ("RhrcBoth", "RharcBoth"),
    ("is_rhrc_climax", "is_rharc_climax"),
    ("find_rhrc_fade", "find_rharc_fade"),
    ("rhrc_side", "rharc_side"),
    ("rhrc_win", "rharc_win"),
    ("RHRC_WIN", "RHARC_WIN"),
    ("RHRCHTF", "RHARCHTF"),
    ("THICK_EDGE_RHRCHTF", "THICK_EDGE_RHARCHTF"),
    ("THICK_EDGE_RHRC", "THICK_EDGE_RHARC"),
    ("rhrc-", "rharc-"),
    ("H-RHRC-", "H-RHARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    s0 = text.find("def resilience_half_life_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_resilience_half_life_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_resilience_half_life_abs_return_crosscorr_htf(", g_body)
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
            '    "RHARC_WIN",\n'
            '    "RHL_WIN",\n'
            '    "RHL_MAX_H1",\n'
            '    "RHL_MAX_H4",\n'
            '    "assert_resilience_half_life_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "resilience_half_life_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_rharc_climax",\n'
            '    "find_rharc_fade",\n'
            '    "rharc_side",\n'
            '    "register_resilience_half_life_abs_return_crosscorr_htf_runners",\n'
            '    "strat_resilience_half_life_abs_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_resilience_half_life_return_crosscorr_htf_2026_12_10",
        "thick_edge_resilience_half_life_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_QSARC", "UPSTREAM_RHRC")
    tv = tv.replace(
        "thick_edge_quote_slope_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_resilience_half_life_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "resilience-half-life-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "depth-replenishment-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after resilience-half-life-abs-return-crosscorr "\n'
        '    "(RHL×{r,|r|} done): "\n'
        '    "depth-replenishment-return-crosscorr-htf — volume/depth refill HL × r "\n'
        '    "(!= RHARC; != RHRC; != RHL climax; != DR climax; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "resilience-half-life-abs-return-crosscorr "\n'
        '            "(RHARC=lag-1 centered cross-corr of HL-range recovery "\n'
        '            "half-life intensity RHL and abs mid |r|; |rho| climax then fade -> "\n'
        '            "RharcFade/With/Both); != RHRC RHL×r; != RHL climax level; "\n'
        '            "!= QSARC/QSRC; != ESRSARC/ESRSRC; != MRARC/MRRC; "\n'
        '            "!= HSARC/HSRC; != HGARC/HGRC; != GHRC/GHARC; "\n'
        '            "!= PINRC/PINARC; != ABRC/ABARC; != VPINRC/VPINARC; "\n'
        '            "!= KLRC/KLARC; != OFIRC/OFIARC; != Amihud |r|/V; != OU HL"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_resilience_half_life_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_quote_slope_abs_return_crosscorr": True,',
            '"not_resilience_half_life_return_crosscorr": True,\n'
            '            "resilience_half_life_return_crosscorr_exhausted_honored": True,\n'
            '            "not_quote_slope_abs_return_crosscorr": True,',
        )
        if "not_resilience_half_life_return_crosscorr" not in tv:
            tv = tv.replace(
                '"quote_slope_abs_return_crosscorr_exhausted_honored": True,',
                '"quote_slope_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_resilience_half_life_return_crosscorr": True,\n'
                '            "resilience_half_life_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_rhrc_admitted",
        "session_order_token_ortho_base_plus_rharc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_RHRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_resilience_half_life_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_RHRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_resilience_half_life_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "resilience_half_life_return_crosscorr_climax_then_fade",
        "resilience_half_life_abs_return_crosscorr_climax_then_fade",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: resilience-half-life-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.resilience_half_life_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
