"""Regenerate amihud-return-crosscorr from Kyle×r (Amihud ILLIQ × signed mid r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/kyle_lambda_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/amihud_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/amihud_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_amihud_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: amihud-return-crosscorr HTF.

Amihud (2002) ILLIQ=mean(|r|/V) × signed mid r lag-1 crosscorr climax→fade.
≠ Amihud climax (level ILLIQ fade); ≠ KLRC/KLARC; ≠ OFIRC/OFIARC; ≠ VPIRC/VPINARC;
≠ ABRC/ABARC; ≠ PINRC/PINARC; ≠ GHRC/GHARC; ≠ Roll/CS/Pastor climax;
≠ LTS/SLTS/LTCS/SLTCS×{r,|r|}; ≠ TSD/TSS/TSK; ≠ arrival/volume-sign lattices;
≠ quote-revision/spread lattices; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — amihud-return-crosscorr-htf
Upstream: signed-large-trade-count-share-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED
(LTS/SLTS/LTCS/SLTCS×{r,|r|} done; TSD/TSS/TSK paused; claim≈0.2782%/day).
Amihud ILLIQ × r lag-1; ≠ Amihud climax; ≠ Kyle/OFI/VPIN/absorb/PIN/GH; ≠ share/size-moment.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def amihud_return_crosscorr_series(
    bars: np.ndarray,
    win: int = AMIHUDRC_WIN,
    amihud_win: int = AMIHUD_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Amihud ILLIQ and signed mid r.

    ILLIQ = mean(|r|/V) over amihud_win (AMIHUD_WIN=12 a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ Amihud climax on ILLIQ level; ≠ Kyle λ=|ΔP|/|Σs|; ≠ Amihud |r|/V alone.
    """
    if win < 4:
        raise ValueError("amihudrc win must be >= 4")
    if amihud_win < 1:
        raise ValueError("amihud_win must be >= 1")

    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    mid = _mid_series(bars)
    illiq = amihud_illiquidity(bars, win=amihud_win)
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
    warm = win + amihud_win + 1
    for i in range(warm, n):
        sw = illiq[i - win + 1 : i + 1]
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
    side, j = find_amihudrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if amihudrc_side(1, "AmihudrcFade") != -1 or amihudrc_side(1, "AmihudrcWith") != 1:
        raise RuntimeError("sides")
    if not is_amihudrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 600
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    # High ILLIQ: large |moves| on thin volume; low ILLIQ: tiny steps on thick volume.
    bars_hi = np.zeros(n, dtype=dtype)
    half = 0.05
    for i in range(n):
        hi = ((i // 80) % 2) == 0
        step = i // 20
        sgn = 1.0 if (step % 2) == 0 else -1.0
        if hi:
            m = base + 0.08 * step * sgn
            vol = 80.0
            close = m + 0.04 * sgn
        else:
            m = base + 0.0005 * i
            vol = 5000.0
            close = m
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        bars_hi["close"][i] = close
        bars_hi["tick_volume"][i] = vol
        bars_hi["real_volume"][i] = vol
    rho_hi, _ = amihud_return_crosscorr_series(
        bars_hi, win=AMIHUDRC_WIN, amihud_win=AMIHUD_WIN
    )
    warm = AMIHUDRC_WIN + AMIHUD_WIN + 1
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
    rho_flat, _ = amihud_return_crosscorr_series(
        bars_flat, win=AMIHUDRC_WIN, amihud_win=AMIHUD_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity
    from a6research.kyle_lambda_return_crosscorr_htf_strats_v1 import (
        kyle_lambda_return_crosscorr_series,
    )
    from a6research.unsigned_volume_return_crosscorr_htf_strats_v1 import (
        unsigned_volume_return_crosscorr_series,
    )

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    illiq = amihud_illiquidity(bars_hi, win=AMIHUD_WIN)
    if np.allclose(ah, np.nan_to_num(illiq[lo:], nan=0.0)):
        raise RuntimeError("=Amihud climax")
    klrc, _ = kyle_lambda_return_crosscorr_series(bars_hi, win=24, impact_win=4)
    if np.allclose(ah, np.nan_to_num(klrc[lo:], nan=0.0)):
        raise RuntimeError("=KLRC")
    uvrc, _ = unsigned_volume_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(uvrc[lo:], nan=0.0)):
        raise RuntimeError("=UVRC")
    d = ah - np.nan_to_num(klrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(klrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div KLRC")
'''

REPLS = [
    ("kyle_lambda_return_crosscorr_htf", "amihud_return_crosscorr_htf"),
    ("kyle_lambda_return_crosscorr_series", "amihud_return_crosscorr_series"),
    ("kyle-lambda-return-crosscorr", "amihud-return-crosscorr"),
    ("KYLE_LAMBDA_RETURN_CROSSCORR", "AMIHUD_RETURN_CROSSCORR"),
    ("KlrcFade", "AmihudrcFade"),
    ("KlrcWith", "AmihudrcWith"),
    ("KlrcBoth", "AmihudrcBoth"),
    ("is_klrc_climax", "is_amihudrc_climax"),
    ("find_klrc_fade", "find_amihudrc_fade"),
    ("klrc_side", "amihudrc_side"),
    ("klrc_win", "amihudrc_win"),
    ("impact_win", "amihud_win"),
    ("KLRC_WIN", "AMIHUDRC_WIN"),
    ("IMPACT_WIN", "AMIHUD_WIN"),
    ("KLRCHTF", "AMIHUDRCHTF"),
    ("THICK_EDGE_KLRCHTF", "THICK_EDGE_AMIHUDRCHTF"),
    ("THICK_EDGE_KLRC", "THICK_EDGE_AMIHUDRC"),
    ("klrc-", "amihudrc-"),
    ("H-KLRC-", "H-AMIHUDRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Drop Kyle-specific imports that REPLS may have mangled awkwardly.
    text = text.replace(
        "from a6research.order_flow_imbalance_htf_strats_v1 import signed_volume_series\n",
        "",
    )
    text = text.replace(
        "# Relative-effective-spread×signed-return lag-1 crosscorr window.\n",
        "# Amihud ILLIQ×signed-return lag-1 crosscorr window (a priori).\n",
    )
    # Ensure AMIHUD_WIN default is 12 (Amihud climax a priori), not IMPACT_WIN=4.
    text = text.replace("AMIHUD_WIN = 4\n", "AMIHUD_WIN = 12\n")
    if "AMIHUD_WIN = 12" not in text:
        text = text.replace(
            "AMIHUDRC_WIN = 24\n",
            "AMIHUDRC_WIN = 24\nAMIHUD_WIN = 12\n",
        )
    s0 = text.find("def amihud_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0 if s0 >= 0 else 0)
    if s0 < 0:
        s0 = s1
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_amihud_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_amihud_return_crosscorr_htf(", g_body)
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
            '    "AMIHUDRC_WIN",\n'
            '    "AMIHUD_WIN",\n'
            '    "assert_amihud_return_crosscorr_htf_geometry",\n'
            '    "bind_wave2_helpers",\n'
            '    "amihud_return_crosscorr_series",\n'
            '    "bounce_signs",\n'
            '    "is_amihudrc_climax",\n'
            '    "find_amihudrc_fade",\n'
            '    "amihudrc_side",\n'
            '    "register_amihud_return_crosscorr_htf_runners",\n'
            '    "strat_amihud_return_crosscorr_htf",\n'
            "]"
            + text[all1 + 1 :]
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "amihud-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "amihud-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after amihud-return-crosscorr "\n'
        '    "(LTS/SLTS/LTCS/SLTCS×{r,|r|} done; TSD/TSS/TSK paused; Amihud climax exhausted): "\n'
        '    "amihud-abs-return-crosscorr-htf — Amihud ILLIQ × |r| "\n'
        '    "(!= AMIHUDRC; != Amihud climax; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '    "!= share/size-moment/arrival/volume-sign/quote-revision/spread lattices)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "amihud-return-crosscorr "\n'
        '            "(AMIHUDRC=lag-1 centered cross-corr of Amihud ILLIQ=mean(|r|/V) "\n'
        '            "and signed mid r; |rho| climax then fade -> AmihudrcFade/With/Both); "\n'
        '            "!= Amihud climax level-ILLIQ fade; != Kyle λ×r; != OFI/VPIN/absorb/PIN/GH; "\n'
        '            "!= LTS/SLTS/LTCS/SLTCS×{r,|r|}; != TSD/TSS/TSK; != arrival/volume-sign; "\n'
        '            "!= quote-revision/spread lattices; != Roll/CS/Pastor climax"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    # Upstream evidence: SLTCSARC
    tv = re.sub(
        r'UPSTREAM_\w+ = \(\s*REPO_ROOT\s*/ "research"\s*/ "evidence"\s*/ "[^"]+"\s*\)',
        (
            "UPSTREAM_SLTCSARC = (\n"
            '    REPO_ROOT\n'
            '    / "research"\n'
            '    / "evidence"\n'
            '    / "thick_edge_signed_large_trade_count_share_abs_return_crosscorr_htf_2026_12_10"\n'
            ")"
        ),
        tv,
        count=1,
        flags=re.S,
    )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_klrc_admitted",
        "session_order_token_ortho_base_plus_amihudrc_admitted",
    )
    tv = tv.replace(
        "kyle_lambda_return_crosscorr_climax_then_fade",
        "amihud_return_crosscorr_climax_then_fade",
    )
    # Fix OUT_DIR if double-prefixed
    tv = tv.replace(
        "thick_edge_amihud_amihud_return_crosscorr_htf_2026_12_10",
        "thick_edge_amihud_return_crosscorr_htf_2026_12_10",
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: amihud-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.amihud_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
