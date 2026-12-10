"""Regenerate depth-replenishment-abs-return-crosscorr from DRRC (DR × |r|)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/depth_replenishment_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/depth_replenishment_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/depth_replenishment_abs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/depth_replenishment_abs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_depth_replenishment_abs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: depth-replenishment-abs-return-crosscorr HTF.

Volume/depth refill half-life (DR) × abs mid |r| lag-1 crosscorr climax→fade.
≠ DRRC (DR×r); ≠ DR climax; ≠ RHARC/RHRC; ≠ QSARC/QSRC; ≠ ESRSARC/ESRSRC;
≠ MRARC/MRRC; ≠ HSARC/HSRC; ≠ HGARC/HGRC; ≠ GHRC/GHARC; ≠ PINRC/PINARC;
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ Amihud;
≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — depth-replenishment-abs-return-crosscorr-htf
Upstream: depth-replenishment-return-crosscorr 0/24 FAMILY_EXHAUSTED (DR×r done).
DR×|r| lag-1; ≠ DRRC; ≠ DR climax; ≠ RHARC/RHRC; ≠ Amihud.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def depth_replenishment_abs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = DRARC_WIN,
    dr_win: int = DR_WIN,
    dr_max: int = DR_MAX_H1,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of DR intensity and abs mid |r|.

    DR = rolling mean of completed volume/depth half-refill HL after thin-book
    shocks (DR_WIN=24; DR_MAX H1=12/H4=6 a priori).
    |r|[i]=|(M[i]−M[i−1])/M[i−1]|. Crosscorr window = win (a priori 24).
    ≠ DRRC (signed r); ≠ DR climax on intensity level; ≠ RHL; ≠ Amihud.
    """
    if win < 4:
        raise ValueError("drarc win must be >= 4")
    if dr_win < 4:
        raise ValueError("dr_win must be >= 4")
    if dr_max < 1:
        raise ValueError("dr_max must be >= 1")

    from a6research.depth_replenishment_htf_strats_v1 import (
        depth_replenishment_series,
    )

    mid = _mid_series(bars)
    dr, _ = depth_replenishment_series(bars, win=dr_win, dr_max=dr_max)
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
    warm = win + dr_win + dr_max + 1
    for i in range(warm, n):
        sw = dr[i - win + 1 : i + 1]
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
    side, j = find_drarc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if drarc_side(1, "DrarcFade") != -1 or drarc_side(1, "DrarcWith") != 1:
        raise RuntimeError("sides")
    if not is_drarc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # Alternating slow/fast volume-refill blocks with |mid moves| → DR co-moves with |r|
    bars_hi = np.zeros(n, dtype=dtype)
    mid = float(base)
    for i in range(n):
        slow = ((i // 48) % 2) == 0
        sign = 1.0 if slow else -1.0
        phase = i % 16
        shock = phase == 4
        if slow:
            thin_tail = 0 <= (phase - 4) <= 10
        else:
            thin_tail = 0 <= (phase - 4) <= 1
        thin = shock or thin_tail
        step = ((0.45 if shock else 0.08) if thin else 0.01) * sign
        mid = mid + step
        half = 0.35 if shock else 0.08
        vol = 5.0 if thin else 6000.0
        bars_hi["time"][i] = i
        bars_hi["open"][i] = mid
        bars_hi["high"][i] = mid + half
        bars_hi["low"][i] = mid - half
        bars_hi["close"][i] = mid + half * 0.6 * sign
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = depth_replenishment_abs_return_crosscorr_series(
        bars_hi, win=DRARC_WIN, dr_win=DR_WIN, dr_max=DR_MAX_H1
    )
    warm = DRARC_WIN + DR_WIN + DR_MAX_H1 + 1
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
    rho_flat, _ = depth_replenishment_abs_return_crosscorr_series(
        bars_flat, win=DRARC_WIN, dr_win=DR_WIN, dr_max=DR_MAX_H1
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.depth_replenishment_return_crosscorr_htf_strats_v1 import (
        depth_replenishment_return_crosscorr_series,
    )
    from a6research.resilience_half_life_abs_return_crosscorr_htf_strats_v1 import (
        resilience_half_life_abs_return_crosscorr_series,
    )
    from a6research.depth_replenishment_htf_strats_v1 import (
        depth_replenishment_series,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    drrc, _ = depth_replenishment_return_crosscorr_series(
        bars_hi, win=24, dr_win=24, dr_max=12
    )
    rharc, _ = resilience_half_life_abs_return_crosscorr_series(
        bars_hi, win=24, rhl_win=24, rhl_max=12, look=24
    )
    if np.allclose(ah, np.nan_to_num(drrc[lo:], nan=0.0)):
        raise RuntimeError("=DRRC")
    if np.allclose(ah, np.nan_to_num(rharc[lo:], nan=0.0)):
        raise RuntimeError("=RHARC")
    d = ah - np.nan_to_num(drrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(drrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div DRRC")
    dr, _ = depth_replenishment_series(bars_hi, win=DR_WIN, dr_max=DR_MAX_H1)
    if np.allclose(ah, np.nan_to_num(dr[lo:], nan=0.0)):
        raise RuntimeError("=DR climax")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("depth_replenishment_return_crosscorr_htf", "depth_replenishment_abs_return_crosscorr_htf"),
    ("depth_replenishment_return_crosscorr_series", "depth_replenishment_abs_return_crosscorr_series"),
    ("depth-replenishment-return-crosscorr", "depth-replenishment-abs-return-crosscorr"),
    ("DEPTH_REPLENISHMENT_RETURN_CROSSCORR", "DEPTH_REPLENISHMENT_ABS_RETURN_CROSSCORR"),
    ("DrrcFade", "DrarcFade"),
    ("DrrcWith", "DrarcWith"),
    ("DrrcBoth", "DrarcBoth"),
    ("is_drrc_climax", "is_drarc_climax"),
    ("find_drrc_fade", "find_drarc_fade"),
    ("drrc_side", "drarc_side"),
    ("drrc_win", "drarc_win"),
    ("DRRC_WIN", "DRARC_WIN"),
    ("DRRCHTF", "DRARCHTF"),
    ("THICK_EDGE_DRRCHTF", "THICK_EDGE_DRARCHTF"),
    ("THICK_EDGE_DRRC", "THICK_EDGE_DRARC"),
    ("drrc-", "drarc-"),
    ("H-DRRC-", "H-DRARC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    text = text.replace(
        "# DR×signed-return lag-1 crosscorr window (a priori).",
        "# DR×abs-return lag-1 crosscorr window (a priori).",
    )
    s0 = text.find("def depth_replenishment_abs_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_depth_replenishment_abs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_depth_replenishment_abs_return_crosscorr_htf(", g_body)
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
            '    "DRARC_WIN",\n'
            '    "DR_WIN",\n'
            '    "DR_MAX_H1",\n'
            '    "DR_MAX_H4",\n'
            '    "assert_depth_replenishment_abs_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "depth_replenishment_abs_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_drarc_climax",\n'
            '    "find_drarc_fade",\n'
            '    "drarc_side",\n'
            '    "register_depth_replenishment_abs_return_crosscorr_htf_runners",\n'
            '    "strat_depth_replenishment_abs_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_depth_replenishment_return_crosscorr_htf_2026_12_10",
        "thick_edge_depth_replenishment_abs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_RHARC", "UPSTREAM_DRRC")
    tv = tv.replace(
        "thick_edge_resilience_half_life_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_depth_replenishment_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "depth-replenishment-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "temp-impact-decay-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after depth-replenishment-abs-return-crosscorr "\n'
        '    "(DR×{r,|r|} done): "\n'
        '    "temp-impact-decay-return-crosscorr-htf — temporary mid displacement "\n'
        '    "decay × r (!= DRARC; != DRRC; != DR climax; != TID climax; != Amihud)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "depth-replenishment-abs-return-crosscorr "\n'
        '            "(DRARC=lag-1 centered cross-corr of volume/depth refill "\n'
        '            "half-life intensity DR and abs mid |r|; |rho| climax then fade -> "\n'
        '            "DrarcFade/With/Both); != DRRC DR×r; != DR climax level; "\n'
        '            "!= RHARC/RHRC; != QSARC/QSRC; != ESRSARC/ESRSRC; "\n'
        '            "!= MRARC/MRRC; != HSARC/HSRC; != HGARC/HGRC; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud |r|/V"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_depth_replenishment_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_resilience_half_life_abs_return_crosscorr": True,',
            '"not_depth_replenishment_return_crosscorr": True,\n'
            '            "depth_replenishment_return_crosscorr_exhausted_honored": True,\n'
            '            "not_resilience_half_life_abs_return_crosscorr": True,',
        )
        if "not_depth_replenishment_return_crosscorr" not in tv:
            tv = tv.replace(
                '"resilience_half_life_abs_return_crosscorr_exhausted_honored": True,',
                '"resilience_half_life_abs_return_crosscorr_exhausted_honored": True,\n'
                '            "not_depth_replenishment_return_crosscorr": True,\n'
                '            "depth_replenishment_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_drrc_admitted",
        "session_order_token_ortho_base_plus_drarc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_DRRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_depth_replenishment_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_DRRC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_depth_replenishment_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    tv = tv.replace(
        "depth_replenishment_return_crosscorr_climax_then_fade",
        "depth_replenishment_abs_return_crosscorr_climax_then_fade",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: depth-replenishment-abs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.depth_replenishment_abs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
