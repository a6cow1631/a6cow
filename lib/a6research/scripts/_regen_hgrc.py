"""Regenerate hasbrouck-gibbs-return-crosscorr from GHRC (Gibbs latent-q × signed r)."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib/a6research/glosten_harris_return_crosscorr_htf_v1.py"
DST_STRATS = ROOT / "lib/a6research/hasbrouck_gibbs_return_crosscorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib/a6research/hasbrouck_gibbs_return_crosscorr_htf_v1.py"
DST_RUNNER = ROOT / "lib/a6research/scripts/run_hasbrouck_gibbs_return_crosscorr_htf_v1.py"

HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: hasbrouck-gibbs-return-crosscorr HTF.

Hasbrouck (2009) Gibbs posterior mean latent q × signed mid r lag-1 crosscorr climax→fade.
≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPINRC/VPINARC; ≠ KLRC/KLARC; ≠ OFIRC/OFIARC;
≠ Hasbrouck climax (S=2E[|c|] level); ≠ Roll; ≠ Amihud; ≠ paused / fake leverage.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — hasbrouck-gibbs-return-crosscorr-htf
Upstream: glosten-harris-abs-return-crosscorr 0/24 FAMILY_EXHAUSTED (GH×{r,|r|} done).
Gibbs latent-q×r lag-1; ≠ GHRC/GHARC; ≠ PINRC/PINARC; ≠ ABRC/ABARC; ≠ VPIN/Kyle/OFI; ≠ Hasbrouck climax.
ENABLE=false; oil_mass=0; cost×1.5.
"""
'''

SERIES = '''
def hasbrouck_gibbs_latent_q_end(
    r_win: np.ndarray,
    seed: int,
    n_sweeps: int = N_SWEEPS,
    burn: int = BURN,
) -> float:
    """
    Hasbrouck-style Gibbs posterior mean of terminal latent q_T ∈ {±1}.
    Model r_t = c*(q_t - q_{t-1}) + u_t. Returns E[q_T] after burn ∈ [-1,1].
    ≠ half-spread |c|; ≠ Roll closed-form.
    """
    from a6research.hasbrouck_gibbs_htf_strats_v1 import (
        _uniform01,
        _normal01,
        _igamma_draw,
    )

    r = np.asarray(r_win, dtype=np.float64)
    T = int(len(r))
    if T < 8:
        return 0.0
    q = np.empty(T, dtype=np.float64)
    state = int(seed) & 0xFFFFFFFF
    if state == 0:
        state = 1
    for i in range(T):
        u, state = _uniform01(state)
        q[i] = 1.0 if u >= 0.5 else -1.0

    sx = 0.0
    sy = 0.0
    sxy = 0.0
    n_pairs = 0
    for t in range(1, T):
        a = float(r[t])
        b = float(r[t - 1])
        if not (np.isfinite(a) and np.isfinite(b)):
            continue
        sx += a
        sy += b
        sxy += a * b
        n_pairs += 1
    c = 0.0
    if n_pairs >= 4:
        mx = sx / n_pairs
        my = sy / n_pairs
        g1 = sxy / n_pairs - mx * my
        if g1 < 0:
            c = float(np.sqrt(max(-g1, 0.0)))
    var_r = 0.0
    n_fin = 0
    for t in range(T):
        a = float(r[t])
        if np.isfinite(a):
            var_r += a * a
            n_fin += 1
    sig2 = max(var_r / max(n_fin, 1), EPS)
    if c <= EPS:
        c = float(np.sqrt(sig2) * 0.25)

    q_sum = 0.0
    n_keep = 0
    sweeps = max(int(n_sweeps), burn + 2)
    burn_n = max(int(burn), 0)

    for sw in range(sweeps):
        inv_2s = 0.5 / max(sig2, EPS)
        for t in range(T):
            sse_p = 0.0
            sse_m = 0.0
            if t >= 1 and np.isfinite(r[t]):
                qm = q[t - 1]
                e_p = float(r[t]) - c * (1.0 - qm)
                e_m = float(r[t]) - c * (-1.0 - qm)
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            if t + 1 < T and np.isfinite(r[t + 1]):
                qp = q[t + 1]
                e_p = float(r[t + 1]) - c * (qp - 1.0)
                e_m = float(r[t + 1]) - c * (qp - (-1.0))
                sse_p += e_p * e_p
                sse_m += e_m * e_m
            diff = inv_2s * (sse_m - sse_p)
            if diff >= 40:
                p_plus = 1.0
            elif diff <= -40:
                p_plus = 0.0
            else:
                p_plus = 1.0 / (1.0 + np.exp(-diff))
            u, state = _uniform01(state)
            q[t] = 1.0 if u < p_plus else -1.0

        s_rdq = 0.0
        s_dq2 = 0.0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            dq = q[t] - q[t - 1]
            s_rdq += float(r[t]) * dq
            s_dq2 += dq * dq
        if s_dq2 > EPS:
            c_hat = s_rdq / s_dq2
            se = np.sqrt(max(sig2, EPS) / s_dq2)
            z, state = _normal01(state)
            c = float(c_hat + se * z)

        sse = 0.0
        n_e = 0
        for t in range(1, T):
            if not np.isfinite(r[t]):
                continue
            e = float(r[t]) - c * (q[t] - q[t - 1])
            sse += e * e
            n_e += 1
        alpha = 1e-3 + 0.5 * n_e
        beta = 1e-3 + 0.5 * sse
        sig2, state = _igamma_draw(alpha, beta, state)
        sig2 = max(sig2, EPS)

        if sw >= burn_n:
            q_sum += float(q[T - 1])
            n_keep += 1

    if n_keep <= 0:
        return 0.0
    return float(q_sum / n_keep)


def hasbrouck_gibbs_latent_q_series(
    bars: np.ndarray, win: int = GIBBS_WIN
) -> np.ndarray:
    """
    Causal rolling E[q_T | window] from Hasbrouck Gibbs on one-bar returns.
    Index < win → NaN; invalid → 0. ≠ Hasbrouck S=2E[|c|].
    """
    if win < 8:
        raise ValueError("gibbs win must be >= 8")
    from a6research.amihud_illiquidity_htf_strats_v1 import one_bar_delta

    r = one_bar_delta(bars)
    n = len(r)
    out = np.full(n, np.nan, dtype=np.float64)
    for i in range(win, n):
        j0 = i - win + 1
        chunk = []
        for j in range(j0, i + 1):
            v = float(r[j])
            if np.isfinite(v):
                chunk.append(v)
        if len(chunk) < max(win // 2, 8):
            out[i] = 0.0
            continue
        q_hat = hasbrouck_gibbs_latent_q_end(
            np.asarray(chunk, dtype=np.float64),
            seed=(i * 2654435761) & 0xFFFFFFFF,
        )
        out[i] = float(q_hat) if np.isfinite(q_hat) else 0.0
    return out


def hasbrouck_gibbs_return_crosscorr_series(
    bars: np.ndarray,
    win: int = HGRC_WIN,
    gibbs_win: int = GIBBS_WIN,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 centered cross-corr of Gibbs latent E[q] and signed mid r.

    E[q_T] from Hasbrouck Gibbs (GIBBS_WIN a priori 24).
    r[i]=(M[i]−M[i−1])/M[i−1]. Crosscorr window = win (a priori 24).
    ≠ Hasbrouck climax on S level; ≠ GH |λ|; ≠ PIN; ≠ trade-sign.
    """
    if win < 4:
        raise ValueError("hgrc win must be >= 4")
    if gibbs_win < 8:
        raise ValueError("gibbs_win must be >= 8")

    mid = _mid_series(bars)
    qhat = hasbrouck_gibbs_latent_q_series(bars, win=gibbs_win)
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
    warm = win + gibbs_win + 1
    for i in range(warm, n):
        sw = qhat[i - win + 1 : i + 1]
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
    side, j = find_hgrc_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError("fade")
    if hgrc_side(1, "HgrcFade") != -1 or hgrc_side(1, "HgrcWith") != 1:
        raise RuntimeError("sides")
    if not is_hgrc_climax(0.9, 0.2, 2.0):
        raise RuntimeError("climax")
    n = 280
    dtype = np.dtype([
        ("time", "i8"), ("open", "f8"), ("high", "f8"), ("low", "f8"),
        ("close", "f8"), ("tick_volume", "f8"), ("spread", "f8"), ("real_volume", "f8"),
    ])
    base = 100.0
    half = 0.05
    # Alternating buy/sell blocks with co-moving mid r → latent q tracks r
    bars_hi = np.zeros(n, dtype=dtype)
    level = float(base)
    for i in range(n):
        buy = (i // 16) % 2 == 0
        step = 0.45 if buy else -0.45
        level = level + step
        bars_hi["time"][i] = i
        bars_hi["open"][i] = level
        bars_hi["high"][i] = level + half
        bars_hi["low"][i] = level - half
        bars_hi["close"][i] = level + half * 0.95 if buy else level - half * 0.95
        bars_hi["tick_volume"][i] = 100.0
    rho_hi, _ = hasbrouck_gibbs_return_crosscorr_series(
        bars_hi, win=HGRC_WIN, gibbs_win=GIBBS_WIN
    )
    warm = HGRC_WIN + GIBBS_WIN + 1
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
    rho_flat, _ = hasbrouck_gibbs_return_crosscorr_series(
        bars_flat, win=HGRC_WIN, gibbs_win=GIBBS_WIN
    )
    if float(np.nanmean(np.abs(rho_flat[warm:]))) > 0.12:
        raise RuntimeError("flat must be weak")
    from a6research.glosten_harris_return_crosscorr_htf_strats_v1 import (
        glosten_harris_return_crosscorr_series,
    )
    from a6research.glosten_harris_abs_return_crosscorr_htf_strats_v1 import (
        glosten_harris_abs_return_crosscorr_series,
    )
    from a6research.pin_return_crosscorr_htf_strats_v1 import (
        pin_return_crosscorr_series,
    )
    from a6research.trade_sign_return_crosscorr_htf_strats_v1 import (
        trade_sign_return_crosscorr_series,
    )
    from a6research.hasbrouck_gibbs_htf_strats_v1 import hasbrouck_gibbs_spread
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    lo = warm
    ah = np.nan_to_num(rho_hi[lo:], nan=0.0)
    ghrc, _ = glosten_harris_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    gharc, _ = glosten_harris_abs_return_crosscorr_series(bars_hi, win=24, gh_win=24)
    pinrc, _ = pin_return_crosscorr_series(bars_hi, win=24, pin_win=24, pin_block=4)
    tsrc, _ = trade_sign_return_crosscorr_series(bars_hi, win=24)
    if np.allclose(ah, np.nan_to_num(ghrc[lo:], nan=0.0)):
        raise RuntimeError("=GHRC")
    if np.allclose(ah, np.nan_to_num(gharc[lo:], nan=0.0)):
        raise RuntimeError("=GHARC")
    if np.allclose(ah, np.nan_to_num(pinrc[lo:], nan=0.0)):
        raise RuntimeError("=PINRC")
    if np.allclose(ah, np.nan_to_num(tsrc[lo:], nan=0.0)):
        raise RuntimeError("=TSRC")
    d = ah - np.nan_to_num(tsrc[lo:], nan=0.0)
    if float(np.max(np.abs(d))) < 0.03 and abs(
        float(np.nanmean(ah)) - float(np.nanmean(np.nan_to_num(tsrc[lo:], nan=0.0)))
    ) < 0.02:
        raise RuntimeError("div TSRC")
    hg_s = hasbrouck_gibbs_spread(bars_hi, win=GIBBS_WIN)
    if np.allclose(ah, np.nan_to_num(hg_s[lo:], nan=0.0)):
        raise RuntimeError("=Hasbrouck climax S")
    ami = amihud_illiquidity(bars_hi, win=12)
    if np.allclose(ah, np.nan_to_num(ami[lo:], nan=0.0)):
        raise RuntimeError("=Amihud")
'''

REPLS = [
    ("glosten_harris_return_crosscorr_htf", "hasbrouck_gibbs_return_crosscorr_htf"),
    ("glosten_harris_return_crosscorr_series", "hasbrouck_gibbs_return_crosscorr_series"),
    ("glosten-harris-return-crosscorr", "hasbrouck-gibbs-return-crosscorr"),
    ("GLOSTEN_HARRIS_RETURN_CROSSCORR", "HASBROUCK_GIBBS_RETURN_CROSSCORR"),
    ("GhrcFade", "HgrcFade"),
    ("GhrcWith", "HgrcWith"),
    ("GhrcBoth", "HgrcBoth"),
    ("is_ghrc_climax", "is_hgrc_climax"),
    ("find_ghrc_fade", "find_hgrc_fade"),
    ("ghrc_side", "hgrc_side"),
    ("ghrc_win", "hgrc_win"),
    ("GHRC_WIN", "HGRC_WIN"),
    ("GHRCHTF", "HGRCHTF"),
    ("THICK_EDGE_GHRCHTF", "THICK_EDGE_HGRCHTF"),
    ("THICK_EDGE_GHRC", "THICK_EDGE_HGRC"),
    ("gh_win", "gibbs_win"),
    ("GH_WIN", "GIBBS_WIN"),
    ("ghrc-", "hgrc-"),
    ("H-GHRC-", "H-HGRC-"),
]


def main() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    text = HEADER + raw[idx:]
    for a, b in REPLS:
        text = text.replace(a, b)
    # Inject N_SWEEPS/BURN after GIBBS_WIN
    text = text.replace(
        "HGRC_WIN = 24\nGIBBS_WIN = 24\nEPS = 1e-12\n",
        "HGRC_WIN = 24\nGIBBS_WIN = 24\nN_SWEEPS = 24\nBURN = 8\nEPS = 1e-12\n",
    )
    # Remove leftover glosten_harris_lambda_series if still present after rename
    # Replace series block
    s0 = text.find("def glosten_harris_lambda_series(")
    if s0 < 0:
        s0 = text.find("def hasbrouck_gibbs_latent_q_end(")
    if s0 < 0:
        s0 = text.find("def hasbrouck_gibbs_return_crosscorr_series(")
    # If old lambda still there under wrong name after partial replace
    for cand in (
        "def glosten_harris_lambda_series(",
        "def hasbrouck_gibbs_lambda_series(",
        "def hasbrouck_gibbs_return_crosscorr_series(",
    ):
        p = text.find(cand)
        if p >= 0:
            s0 = p
            break
    s1 = text.find("\ndef bounce_signs(", s0)
    text = text[:s0] + SERIES.lstrip("\n") + text[s1:]
    g0 = text.find("def assert_hasbrouck_gibbs_return_crosscorr_htf_geometry() -> None:")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_hasbrouck_gibbs_return_crosscorr_htf(", g_body)
    text = text[:g_body] + GEOM + "\n\n" + text[g1 + 1 :]
    # Fix strat call: was gh_win → gibbs_win
    text = text.replace(
        "hasbrouck_gibbs_return_crosscorr_series(\n"
        "        bars, win=hgrc_win, gibbs_win=gibbs_win\n"
        "    )",
        "hasbrouck_gibbs_return_crosscorr_series(\n"
        "        bars, win=hgrc_win, gibbs_win=gibbs_win\n"
        "    )",
    )
    for name in (
        "hasbrouck_gibbs_latent_q_end",
        "hasbrouck_gibbs_latent_q_series",
        "N_SWEEPS",
        "BURN",
    ):
        if f'"{name}"' not in text:
            text = text.replace(
                '"hasbrouck_gibbs_return_crosscorr_series",',
                f'"{name}",\n    "hasbrouck_gibbs_return_crosscorr_series",'
                if name.startswith("hasbrouck")
                else f'"{name}",\n    "HGRC_WIN",',
            )
    # cleaner __all__ inject
    if '"N_SWEEPS"' not in text:
        text = text.replace('"HGRC_WIN",\n', '"HGRC_WIN",\n    "N_SWEEPS",\n    "BURN",\n')
    if '"hasbrouck_gibbs_latent_q_series"' not in text:
        text = text.replace(
            '"hasbrouck_gibbs_return_crosscorr_series",',
            '"hasbrouck_gibbs_latent_q_end",\n'
            '    "hasbrouck_gibbs_latent_q_series",\n'
            '    "hasbrouck_gibbs_return_crosscorr_series",',
        )
    DST_STRATS.write_text(text, encoding="utf-8")
    print("wrote", DST_STRATS)

    rawv = SRC_V1.read_text(encoding="utf-8")
    idx = rawv.find("from __future__")
    tv = V1_HEADER + rawv[idx:]
    tv = tv.replace(
        "thick_edge_glosten_harris_return_crosscorr_htf_2026_12_10",
        "thick_edge_hasbrouck_gibbs_return_crosscorr_htf_2026_12_10",
    )
    tv = tv.replace("UPSTREAM_PINARC", "UPSTREAM_GHARC")
    tv = tv.replace(
        "thick_edge_pin_abs_return_crosscorr_htf_2026_12_10",
        "thick_edge_glosten_harris_abs_return_crosscorr_htf_2026_12_10",
    )
    head_end = tv.find("from __future__")
    head, body = tv[:head_end], tv[head_end:]
    for a, b in REPLS:
        body = body.replace(a, b)
    tv = head + body
    tv = tv.replace(
        "HGRC_WIN = 24\nGIBBS_WIN = 24\n",
        "HGRC_WIN = 24\nGIBBS_WIN = 24\nN_SWEEPS = 24\nBURN = 8\n",
    )
    # Fix imports — drop GH lambda if present, keep GIBBS_WIN
    tv = re.sub(
        r'FAMILY = "[^"]+"',
        'FAMILY = "hasbrouck-gibbs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    tv = re.sub(
        r'NEXT_FAMILY = "[^"]+"',
        'NEXT_FAMILY = "hasbrouck-gibbs-abs-return-crosscorr-htf"',
        tv,
        count=1,
    )
    n0 = tv.find("NEXT_FAMILY_NOTE = (")
    n1 = tv.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = tv.find("\nSYMBOLS_CANDIDATE", n0)
    note = (
        "NEXT_FAMILY_NOTE = (\n"
        '    "Next after hasbrouck-gibbs-return-crosscorr "\n'
        '    "(GH×{r,|r|} + Gibbs-q×r done): "\n'
        '    "hasbrouck-gibbs-abs-return-crosscorr-htf — lag-1 Gibbs latent-q × |r| "\n'
        '    "(!= HGRC; != Hasbrouck climax; != GHARC/GHRC; != PINARC)."\n'
        ")\n"
    )
    tv = tv[:n0] + note + "\n" + tv[n1:]
    m0 = tv.find('"mechanism": (')
    m1 = tv.find('"higher_moment_jump_pause_honored"', m0)
    mech = (
        '"mechanism": (\n'
        '            "hasbrouck-gibbs-return-crosscorr "\n'
        '            "(HGRC=lag-1 centered cross-corr of Hasbrouck Gibbs latent "\n'
        '            "E[q_T] and signed mid r; |rho| climax then fade -> "\n'
        '            "HgrcFade/With/Both); != Hasbrouck climax S=2E[|c|]; "\n'
        '            "!= GHRC/GHARC; != PINRC/PINARC; != ABRC/ABARC; "\n'
        '            "!= VPINRC/VPINARC; != KLRC/KLARC; != OFIRC/OFIARC; "\n'
        '            "!= Amihud; != Roll"\n'
        "        ),\n"
    )
    tv = tv[:m0] + mech + "\n        " + tv[m1:]
    if "not_glosten_harris_abs_return_crosscorr" not in tv:
        tv = tv.replace(
            '"not_glosten_harris_return_crosscorr": True,',
            '"not_glosten_harris_abs_return_crosscorr": True,\n'
            '            "glosten_harris_abs_return_crosscorr_exhausted_honored": True,\n'
            '            "not_glosten_harris_return_crosscorr": True,',
        )
        if "not_glosten_harris_abs_return_crosscorr" not in tv:
            tv = tv.replace(
                '"glosten_harris_return_crosscorr_exhausted_honored": True,',
                '"glosten_harris_return_crosscorr_exhausted_honored": True,\n'
                '            "not_glosten_harris_abs_return_crosscorr": True,\n'
                '            "glosten_harris_abs_return_crosscorr_exhausted_honored": True,',
            )
    tv = tv.replace(
        "session_order_token_ortho_base_plus_ghrc_admitted",
        "session_order_token_ortho_base_plus_hgrc_admitted",
    )
    tv = tv.replace(
        'UPSTREAM_GHARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_hasbrouck_gibbs_return_crosscorr_htf_2026_12_10"\n'
        ')',
        'UPSTREAM_GHARC = (\n'
        '    REPO_ROOT\n'
        '    / "research"\n'
        '    / "evidence"\n'
        '    / "thick_edge_glosten_harris_abs_return_crosscorr_htf_2026_12_10"\n'
        ')',
    )
    DST_V1.write_text(tv, encoding="utf-8")
    print("wrote", DST_V1)
    DST_RUNNER.write_text(
        '"""CLI: hasbrouck-gibbs-return-crosscorr HTF."""\n'
        "from __future__ import annotations\n"
        "import sys\n"
        "from pathlib import Path\n"
        "ROOT = Path(__file__).resolve().parents[3]\n"
        'sys.path.insert(0, str(ROOT / "lib"))\n'
        "from a6research.hasbrouck_gibbs_return_crosscorr_htf_v1 import main\n"
        'if __name__ == "__main__":\n'
        "    raise SystemExit(main())\n",
        encoding="utf-8",
    )
    print("wrote", DST_RUNNER)
    print("OK")


if __name__ == "__main__":
    main()
