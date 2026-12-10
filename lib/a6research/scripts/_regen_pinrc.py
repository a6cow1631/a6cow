"""Regenerate pin-return-crosscorr from ABRC (EKOP PIN × signed r; keep PIN_WIN/BLOCK)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/absorption_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/absorption_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/pin_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/pin_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_pin_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: pin-return-crosscorr HTF.

EKOP moment PIN (time-block B/S) × signed mid r lag-1 crosscorr climax→fade.
≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ PIN climax (PIN level); ≠ VPIN; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — pin-return-crosscorr-htf
Upstream: absorption-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (absorb×{r,|r|} done).
PIN×r lag-1; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC/KLRC/KLARC/OFIRC/OFIARC; ≠ PIN climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def pin_return_crosscorr_series(
    bars: np.ndarray,
    win: int = PINRC_WIN,
    pin_win: int = PIN_WIN,
    pin_block: int = PIN_BLOCK,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of EKOP moment PIN and signed mid r.

    PIN from pin_ekop_intensity (time-block B/S counts; PIN_WIN/PIN_BLOCK a priori).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ PIN climax on PIN level; ≠ VPIN volume-bucket τ; ≠ ABRC absorption α.
    """
    if win < 4:
        raise ValueError("pinrc win must be >= 4")
    if pin_win < 8:
        raise ValueError("pin_win must be >= 8")
    if pin_block < 2 or pin_win % pin_block != 0:
        raise ValueError("pin_block must divide pin_win and be >= 2")

    from a6research.pin_ekop_htf_strats_v1 import pin_ekop_intensity

    mid = _mid_series(bars)
    pin = pin_ekop_intensity(bars, win=pin_win, block=pin_block)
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
    warm = win + pin_win + 1
    for i in range(warm, n):
        sw = pin[i - win + 1 : i + 1]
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
    side, j = find_pinrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if pinrc_side(1, "PinrcFade") != -1 or pinrc_side(1, "PinrcWith") != 1:
        raise RuntimeError("sides")
    if not is_pinrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 320
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # One-sided buy blocks (close near high) co-moving with mid r → high PIN×r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        toxic = (i // 16) % 2 == 0
        step = 0.40 if toxic else -0.05
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if toxic else level
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = pin_return_crosscorr_series(
        bars_hi, win=PINRC_WIN, pin_win=PIN_WIN, pin_block=PIN_BLOCK
    )
    warm = PINRC_WIN + PIN_WIN + 1
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("warm")
    if float(np.nanmean(np.abs(rho_hi[warm:]))) < 0.015:
        raise RuntimeError("hi |rho|")
    bars_flat = np.zeros(n, dtype=dtype)
    for i in range(n):
        bars_flat["time"][i] = i
        bars_flat["open"][i] = base
        bars_flat["high"][i] = base + half
        bars_flat["low"][i] = base - half
        bars_flat["close"][i] = base
        bars_flat["tick_volume"][i] = 100.0
    rho_flat, _ = pin_return_crosscorr_series(
        bars_flat, win=PINRC_WIN, pin_win=PIN_WIN, pin_block=PIN_BLOCK
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.absorption_return_crosscorr_htf_strats_v1 import (
        absorption_return_crosscorr_series,
    )
    from a6research.absorption_abs_return_crosscorr_htf_strats_v1 import (
        absorption_abs_return_crosscorr_series,
    )
    from a6research.vpin_return_crosscorr_htf_strats_v1 import (
        vpin_return_crosscorr_series,
    )
    from a6research.ofi_return_crosscorr_htf_strats_v1 import (
        ofi_return_crosscorr_series,
    )
    from a6research.pin_ekop_htf_strats_v1 import pin_ekop_intensity
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    abrc, _ = absorption_return_crosscorr_series(bars_hi, win=24, absorb_look=24)
    abarc, _ = absorption_abs_return_crosscorr_series(bars_hi, win=24, absorb_look=24)
    vpirc, _ = vpin_return_crosscorr_series(bars_hi, win=24, bucket_bars=5)
    ofirc, _ = ofi_return_crosscorr_series(bars_hi, win=24, ofi_look=12)
    if np.allclose(ah, np.nan_to_num(abrc[lo:], nan=0.0)):
        raise RuntimeError("=ABRC")
    if np.allclose(ah, np.nan_to_num(abarc[lo:], nan=0.0)):
        raise RuntimeError("=ABARC")
    if np.allclose(ah, np.nan_to_num(vpirc[lo:], nan=0.0)):
        raise RuntimeError("=VPINRC")
    if np.allclose(ah, np.nan_to_num(ofirc[lo:], nan=0.0)):
        raise RuntimeError("=OFIRC")
    d = ah - np.nan_to_num(vpirc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(vpirc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div VPINRC")
    # ≠ PIN climax intensity level
    pin_lv = pin_ekop_intensity(bars_hi, win=PIN_WIN, block=PIN_BLOCK)
    if np.allclose(ah, np.nan_to_num(pin_lv[lo:], nan=0.0)):
        raise RuntimeError("=PIN climax level")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("absorption_return_crosscorr_htf", "pin_return_crosscorr_htf"),
    ("absorption_return_crosscorr_series", "pin_return_crosscorr_series"),
    ("absorption-return-crosscorr", "pin-return-crosscorr"),
    ("ABSORPTION_RETURN_CROSSCORR", "PIN_RETURN_CROSSCORR"),
    ("AbrcFade", "PinrcFade"),
    ("AbrcWith", "PinrcWith"),
    ("AbrcBoth", "PinrcBoth"),
    ("is_abrc_climax", "is_pinrc_climax"),
    ("find_abrc_fade", "find_pinrc_fade"),
    ("abrc_side", "pinrc_side"),
    ("abrc_win", "pinrc_win"),
    ("ABRC_WIN", "PINRC_WIN"),
    ("ABRCHTF", "PINRCHTF"),
    ("THICK_EDGE_ABRCHTF", "THICK_EDGE_PINRCHTF"),
    ("THICK_EDGE_ABRC", "THICK_EDGE_PINRC"),
    ("absorb_look", "pin_block"),
    ("ABSORB_LOOK", "PIN_BLOCK"),
    ("abrc-", "pinrc-"),
    ("H-ABRC-", "H-PINRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Force PIN_BLOCK=4 (was ABSORB_LOOK=24); inject PIN_WIN
    text = text.replace(
        "PINRC_WIN = 24\nPIN_BLOCK = 24\nEPS = 1e-12\n",
        "PINRC_WIN = 24\nPIN_WIN = 24\nPIN_BLOCK = 4\nEPS = 1e-12\n",
    )
    # Fix strat signature / validation that still expects pin_block as absorb look
    text = text.replace(
        'pin_block = int(params.get("pin_block", PIN_BLOCK))\n',
        'pin_block = int(params.get("pin_block", PIN_BLOCK))\n'
        '    pin_win = int(params.get("pin_win", PIN_WIN))\n',
    )
    text = text.replace(
        "if look < 4 or fade_max < 1 or pinrc_win != PINRC_WIN or pin_block != PIN_BLOCK:",
        "if look < 4 or fade_max < 1 or pinrc_win != PINRC_WIN or pin_win != PIN_WIN or pin_block != PIN_BLOCK:",
    )
    # series call inside strat
    text = text.replace(
        "rho, shock_signs = pin_return_crosscorr_series(\n"
        "        bars, win=pinrc_win, pin_block=pin_block\n"
        "    )",
        "rho, shock_signs = pin_return_crosscorr_series(\n"
        "        bars, win=pinrc_win, pin_win=pin_win, pin_block=pin_block\n"
        "    )",
    )
    # Also handle single-line form
    text = text.replace(
        "pin_return_crosscorr_series(bars, win=pinrc_win, pin_block=pin_block)",
        "pin_return_crosscorr_series(bars, win=pinrc_win, pin_win=pin_win, pin_block=pin_block)",
    )
    s0 = text.find("def pin_return_crosscorr_series(")
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_pin_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_pin_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # __all__ should export PIN_WIN
    if '"PIN_WIN"' not in text and "'PIN_WIN'" not in text:
        text = text.replace('"PINRC_WIN",\n', '"PINRC_WIN",\n    "PIN_WIN",\n')
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_absorption_return_crosscorr_htf_2026_12_10",
        "thick_edge_pin_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_VPINARC", "UPSTREAM_ABARC")
    tv = tv.replace(
        "thick_edge_vpin_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace(
        "PINRC_WIN = 24\nPIN_BLOCK = 24\n",
        "PINRC_WIN = 24\nPIN_WIN = 24\nPIN_BLOCK = 4\n",
    )
    tv = tv.replace('"pin_block": 24,', '"pin_block": 4, "pin_win": 24,')
    # Fix imports from strats
    tv = tv.replace(
        "ABSORB_LOOK,",
        "PIN_WIN,\n    PIN_BLOCK,",
    )
    # If still wrong after REPLS:
    tv = tv.replace(
        "from a6research.pin_return_crosscorr_htf_strats_v1 import (\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    PINRC_WIN,\n"
        "    PIN_BLOCK,\n",
        "from a6research.pin_return_crosscorr_htf_strats_v1 import (\n"
        "    CLIMAX_MULT,\n"
        "    FADE_FRAC,\n"
        "    LOOK_H1,\n"
        "    LOOK_H4,\n"
        "    FADE_MAX_H1,\n"
        "    FADE_MAX_H4,\n"
        "    MODE_NAMES,\n"
        "    RETEST_MAX_H1,\n"
        "    RETEST_MAX_H4,\n"
        "    PINRC_WIN,\n"
        "    PIN_WIN,\n"
        "    PIN_BLOCK,\n",
    )
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "pin-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "pin-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after pin-return-crosscorr (absorb×{r,|r|} + PIN×r done): "\n'
        '    "pin-abs-return-crosscorr-htf — lag-1 EKOP PIN × |r| "\n'
        '    "(!= PINRC; != PIN climax; != ABRC/ABARC; != VPINARC/VPINRC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "pin-return-crosscorr "\n'
        '            "(PINRC=lag-1 centered cross-corr of EKOP moment PIN "\n'
        '            "time-block B/S and signed mid r; |rho| climax then fade -> "\n'
        '            "PinrcFade/With/Both); != PIN climax level; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_absorption_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_vpin_abs_return_crosscorr": True,',
            '"not_absorption_abs_return_crosscorr": True,\n'
            '            "absorption_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_absorption_return_crosscorr": True,\n'
            '            "absorption_return_crosscorr_exhausted_honored": True,\n'
            '            "not_pin_climax_level": True,\n'
            '            "not_vpin_abs_return_crosscorr": True,',
        )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_abrc_admitted",
        "session_order_token_ortho_base_plus_pinrc_admitted",
    )
    # Fix UPSTREAM path to AbsARC evidence
    tv = tv.replace(
        'UPSTREAM_ABARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_pin_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_ABARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_absorption_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    # scope fields
    tv = tv.replace('"pin_block": PIN_BLOCK,', '"pin_block": PIN_BLOCK,\n        "pin_win": PIN_WIN,')
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: pin-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.pin_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
