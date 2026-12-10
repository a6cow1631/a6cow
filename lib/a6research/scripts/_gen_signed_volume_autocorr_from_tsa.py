"""One-shot: trade_sign_autocorr_htf_* -> signed_volume_autocorr_htf_*
(lag-1 autocorr of signed volume s; ≠ TSA lag-1 autocorr of sign(s)).
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC_STRATS = ROOT / "lib" / "a6research" / "trade_sign_autocorr_htf_strats_v1.py"
SRC_V1 = ROOT / "lib" / "a6research" / "trade_sign_autocorr_htf_v1.py"
DST_STRATS = ROOT / "lib" / "a6research" / "signed_volume_autocorr_htf_strats_v1.py"
DST_V1 = ROOT / "lib" / "a6research" / "signed_volume_autocorr_htf_v1.py"
DST_RUNNER = ROOT / "lib" / "a6research" / "scripts" / "run_signed_volume_autocorr_htf_v1.py"

STRATS_HEADER = '''"""
RESEARCH_ONLY — Thick-edge candidate: signed-volume-autocorr HTF.

Distinct from exhausted / paused / below-target families:
  - ≠ trade-sign-autocorr-htf — lag-1 *autocorr of sign(s)*
    (here = lag-1 *autocorr of signed volume s*; size-weighted).
  - ≠ signed-trade-arrival-intensity-htf — *signed count* rate
    sum(sign(s))/W.
  - ≠ signed-volume-arrival-intensity-htf — *signed volume* throughput
    sum(s)/W (here = *autocorr* of s, not mean throughput).
  - ≠ volume-arrival-intensity-htf — *unsigned* throughput sum(V)/W.
  - ≠ trade-arrival-intensity-htf — pure *unsigned count* arrival rate
    sum(trade_flag)/W.
  - ≠ signed-volume-persistence-htf — same-sign *run length*
    (here = lag-1 sample autocorr of s magnitudes+signs).
  - ≠ trade-size-kurtosis / skew / dispersion / mean — size-moment family.
  - ≠ large-trade-share / signed-large-trade-share /
    large-trade-count-share / signed-large-trade-count-share.
  - ≠ trade-duration-htf — mean inter-trade waiting time.
  - ≠ quote-arrival-rate / quote-duration / trade-quote-ratio /
    quote-revision-intensity — quote-timing family (paused).
  - ≠ relative-volume-thrust — single-bar V / prior LOOK mean.
  - ≠ OFI — signed imbalance *ratio* sum(s)/sum(V).
  - ≠ return-autocorr-fade — lag-1 autocorr of *price returns*
    (here = lag-1 autocorr of *signed volume*).
  - ≠ impact-term-structure / convexity / asymmetry / PTIS / TID.
  - ≠ kyle-lambda / RHL / DR / quote-slope / PIN / ES−RS / Amihud / GH /
    MRR / HS / Gibbs / EDGE / ET / PS / FHT / AR / CS / Roll / VPIN /
    absorption / VDE / paused / fake leverage.
  - ≠ MEANREV_STAT / HIGHER_MOMENT_JUMP — paused.
  - ≠ QUOTE_TIMING / TRADE_DURATION / TRADE_SIZE / LARGE_TRADE_SHARE_FAMILY /
    TRADE_SIZE_DISPERSION / TRADE_SIZE_SKEW / TRADE_SIZE_KURTOSIS /
    TRADE_ARRIVAL_INTENSITY / VOLUME_ARRIVAL_INTENSITY /
    SIGNED_VOLUME_ARRIVAL_INTENSITY / SIGNED_TRADE_ARRIVAL_INTENSITY /
    TRADE_SIGN_AUTOCORR — exhausted; this is *signed-volume lag-1 autocorr*.

Mechanism (frozen before any cell result) — lag-1 autocorr of s
(≠ TSA sign autocorr; ≠ STAI; ≠ SVAI sum(s)/W; ≠ VAI; ≠ TAI; ≠ OFI;
 ≠ SVP run-length; ≠ return autocorr):
  - Per-bar signed volume s = V·(2·CLV−1) (FX-safe via tick_volume).
  - Rolling uncentered lag-1 autocorr (Lillo–Farmer C1/C0) over SVAC_WIN
    (a priori = 24) observations ending at i (W−1 lag pairs):
      ρ = mean(s[k]·s[k−1]) / mean(s[k]²)
    Warm → NaN. Soft-clamp ≈[−1,1]. Uses *size* (≠ TSA which ignores size
    via sign(s)); ≠ SVAI mean(s); ≠ OFI volume-weighted ratio; no size moments.
  - Direction d = sign(ρ) at climax (0 if |ρ|≈0).
  - Climax when |ρ|[j] ≥ CLIMAX_MULT · mean(|ρ|[j−LOOK+1 … j])
    and |ρ|[j] > 0 (LOOK H1=24 / H4=12; CLIMAX_MULT=2.0).
  - Fade: within FADE_MAX, |ρ|[i] ≤ FADE_FRAC · |climax_ρ|
    (FADE_FRAC=0.45; FADE_MAX H1=6 / H4=3); fade bar itself not fresh climax.
  - SvacFade → −d; SvacWith → +d; SvacBoth → Fade preferred.
  - One trade / UTC day. Stop = max(2·ATR, cost floor); take = RR·stop.
  - oil_mass=0; ENABLE=false; no OOS-driven knob pick.
"""
'''

V1_HEADER = '''"""
RESEARCH_ONLY — signed-volume-autocorr-htf

Upstream: trade-sign-autocorr (TSA lag-1 autocorr of sign(s)) 0/24
FAMILY_EXHAUSTED; quote-timing + trade-wait + size-mean + large-share +
size-moments + trade-count-rate + volume-throughput + signed-volume-
throughput + signed-count-rate + sign-autocorr exhausted; claimable
session_order maintains ortho+AR ~0.2565%/day. Still microstructure.
ENABLE=false; no gate relax.

Mechanism: lag-1 autocorr of signed volume s on CLV-signed tick_volume
bars; climax on |ρ| then fade -> SvacFade/With/Both.
Not TSA lag-1 autocorr of sign(s); not STAI sum(sign(s))/W;
not SVAI sum(s)/W; not VAI sum(V)/W; not TAI sum(trade_flag)/W;
not SVP same-sign run; not TSK/TSS/TSD/TS; not LTS/SLTS/LTCS/SLTCS;
not TD wait; not QD/QAR/TQR/QRI; not RVOL; not OFI ratio;
not return-autocorr of prices; not ITS/ICX/IAS/PTIS/TID; not Kyle;
not RHL; not DR; not quote-slope; not PIN/ES-RS/Amihud/VPIN;
not HIGHER_MOMENT_JUMP.

Primary claim = stacked session_order OOS >= 0.61%/day. costx1.5; oil_mass=0.
"""
'''

NEXT_NOTE = '''NEXT_FAMILY_NOTE = (
    "Next shortest non-isomorphic microstructure family after signed-volume-"
    "autocorr (quote-timing + trade-wait + size-mean + large-share + "
    "size-moments + trade-count-rate + volume-throughput + signed-volume-"
    "throughput + signed-count-rate + sign-autocorr + signed-vol-autocorr "
    "done): "
    "unsigned-volume-autocorr-htf — "
    "lag-1 autocorr of unsigned volume V "
    "(!= SVAC lag-1 autocorr of signed s; != TSA lag-1 autocorr of sign(s); "
    "!= SVAI sum(s)/W; != VAI unsigned sum(V)/W; != TAI unsigned count; "
    "!= STAI sum(sign(s))/W; != TSK/TSS/TSD/TS; != LTS/SLTS/LTCS/SLTCS; "
    "!= TD; != QD/QAR/TQR/QRI; != RVOL; != OFI ratio; "
    "!= ITS/ICX/IAS/PTIS/TID; != Kyle; != RHL; != DR; != QS; "
    "!= PIN/ES-RS/Amihud/VPIN)"
)'''

MECH = '''"mechanism": (
            "signed-volume-autocorr "
            "(SVAC=lag-1 autocorr of signed volume s on CLV-signed tick_volume; "
            "|rho|>=CLIMAX_MULT*mean then fade <=FADE_FRAC -> SvacFade/With/Both); "
            "!= TSA lag-1 autocorr of sign(s); "
            "!= STAI signed count sum(sign(s))/W; "
            "!= SVAI signed volume sum(s)/W; "
            "!= VAI unsigned sum(V)/W; "
            "!= TAI sum(trade_flag)/W count rate; "
            "!= SVP same-sign run length; "
            "!= TSK excess kurtosis(V|event); "
            "!= TSS |skew|=|m3/s^3|; "
            "!= TSD CV=std/mean; "
            "!= TS conditional mean V|event; "
            "!= LTS unsigned volume share; != SLTS signed volume net; "
            "!= LTCS unsigned count share; != SLTCS signed count net; "
            "!= TD mean inter-trade wait; "
            "!= QD mean inter-revision wait; != QAR sum(rev_flag)/W quote count; "
            "!= TQR sum(V)/n_rev mix; != QRI |dmid|/mid size intensity; "
            "!= RVOL V/prior-mean thrust; "
            "!= OFI sum(s)/sum(V) bounded ratio; "
            "!= return-autocorr of price returns; "
            "!= ITS short/long pi gap; != ICX curvature; != IAS; != PTIS; != TID HL; "
            "!= Kyle permanent lambda; != resilience HL-range recovery; "
            "!= depth-replenishment volume HL; "
            "!= quote-slope level lambda=((H-L)/mid)/log1p(V); != PIN B/S; != ES-RS; "
            "!= Hasbrouck Gibbs; != EDGE; != ET; != PS gamma; != Amihud |r|/V; != FHT; "
            "!= AR; != CS; != Roll; != VPIN; != absorption; != VDE; "
            "!= OU half-life-zscore; "
            "!= HIGHER_MOMENT_JUMP return skew/kurt; "
            "!= cross-residual iso; then |rho|<=0.45 admit"
        ),'''

SERIES_FN = '''
def signed_volume_autocorr_series(
    bars: np.ndarray,
    win: int = SVAC_WIN,
    vol_floor: float = VOL_FLOOR,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Causal lag-1 sample autocorr of signed volume s = V·(2·CLV−1).

    Returns
    -------
    rho : lag-1 autocorr over W observations ending at i; warm → NaN
    shock_signs : sign(rho) at i (0 if |rho|≈0)
    """
    if win < 4:
        raise ValueError("svac win must be >= 4")

    vol = _volume_series(bars)
    signed, _ = signed_volume_series(bars)
    n = len(vol)
    # vol_floor retained for API parity; SVAC uses all bars' s
    # (zeros / |s|≈0 → contribute 0). Uses size (≠ TSA sign-only).
    _ = float(vol_floor)

    s = np.asarray(signed, dtype=np.float64)
    s = np.nan_to_num(s, nan=0.0)

    rho = np.full(n, np.nan, dtype=np.float64)
    shock_signs = np.zeros(n, dtype=np.int8)
    # Need W observations for W-1 lag pairs; warm = win + 2
    warm = win + 2
    for i in range(warm, n):
        window = s[i - win + 1 : i + 1]
        # Uncentered lag-1 autocorr (Lillo–Farmer C1/C0 on signed volume):
        # ρ = mean(s_t s_{t-1}) / mean(s_t²)
        num = 0.0
        den = 0.0
        n_pairs = 0
        for k in range(1, len(window)):
            a = float(window[k])
            b = float(window[k - 1])
            num += a * b
            den += a * a
            n_pairs += 1
        if n_pairs < 1 or den <= EPS:
            r = 0.0
        else:
            r = float(num / den)
            if not np.isfinite(r):
                r = 0.0
            # Soft-clamp: Cauchy can exceed ±1 when |s| scale drifts
            if r > 1.0:
                r = 1.0
            elif r < -1.0:
                r = -1.0
        rho[i] = r
        if abs(r) <= EPS:
            shock_signs[i] = 0
        else:
            shock_signs[i] = 1 if r > 0 else -1
    return rho, shock_signs
'''

CLIMAX_FADE_BLOCK = '''
def is_svac_climax(lam_i: float, mean_lam: float, climax_mult: float) -> bool:
    """Climax on |ρ| magnitude."""
    if not (np.isfinite(lam_i) and np.isfinite(mean_lam)):
        return False
    mag = abs(float(lam_i))
    if mag <= EPS or mean_lam <= EPS:
        return False
    return mag >= float(climax_mult) * float(mean_lam)


def find_svac_fade(
    intensity: np.ndarray,
    signs: np.ndarray,
    mean_lam: np.ndarray,
    i: int,
    fade_max: int,
    climax_mult: float,
    fade_frac: float,
) -> Tuple[int, int]:
    if i < 1 or fade_max < 1:
        return 0, -1
    lo = max(0, i - fade_max)
    best_j = -1
    best_lam = -1.0
    for j in range(lo, i):
        if int(signs[j]) == 0:
            continue
        if not is_svac_climax(float(intensity[j]), float(mean_lam[j]), climax_mult):
            continue
        lj = abs(float(intensity[j]))
        if lj > best_lam:
            best_lam = lj
            best_j = j
    if best_j < 0 or best_lam <= EPS:
        return 0, -1
    if not np.isfinite(intensity[i]) or abs(float(intensity[i])) > float(fade_frac) * best_lam:
        return 0, -1
    if is_svac_climax(float(intensity[i]), float(mean_lam[i]), climax_mult):
        return 0, -1
    return int(signs[best_j]), int(best_j)


def svac_side(bounce_sign: int, mode: str) -> int:
    if mode not in MODE_NAMES:
        return 0
    if bounce_sign not in (-1, 1):
        return 0
    d = int(bounce_sign)
    if mode == "SvacWith":
        return d
    if mode == "SvacFade":
        return -d
    return -d
'''


def _replace_pairs(text: str, pairs: list[tuple[str, str]]) -> str:
    for a, b in pairs:
        text = text.replace(a, b)
    return text


def gen_strats() -> None:
    raw = SRC_STRATS.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("strats: no future import")
    text = STRATS_HEADER + raw[idx:]

    pairs = [
        ('MODE_NAMES = ("TsaFade", "TsaWith", "TsaBoth")',
         'MODE_NAMES = ("SvacFade", "SvacWith", "SvacBoth")'),
        ("# Trade-sign lag-1 autocorr window / volume event floor.",
         "# Signed-volume lag-1 autocorr window / volume event floor."),
        ("trade_sign_autocorr_htf", "signed_volume_autocorr_htf"),
        ("trade_sign_autocorr_series", "signed_volume_autocorr_series"),
        ("assert_trade_sign_autocorr_htf_geometry",
         "assert_signed_volume_autocorr_htf_geometry"),
        ("register_trade_sign_autocorr_htf_runners",
         "register_signed_volume_autocorr_htf_runners"),
        ("strat_trade_sign_autocorr_htf",
         "strat_signed_volume_autocorr_htf"),
        ("is_tsa_climax", "is_svac_climax"),
        ("find_tsa_fade", "find_svac_fade"),
        ("tsa_side", "svac_side"),
        ('"TsaWith"', '"SvacWith"'),
        ('"TsaFade"', '"SvacFade"'),
        ('"TsaBoth"', '"SvacBoth"'),
        ("TsaFade", "SvacFade"),
        ("TsaWith", "SvacWith"),
        ("TsaBoth", "SvacBoth"),
        ("tsa win", "svac win"),
        ("tsa_win", "svac_win"),
        ('"TRADE_SIGN_AUTOCORR_HTF"',
         '"SIGNED_VOLUME_AUTOCORR_HTF"'),
        ('"trade_sign_autocorr_htf"',
         '"signed_volume_autocorr_htf"'),
        ("expected tsa fade", "expected svac fade"),
        ("tsa climax", "svac climax"),
        ("tsa fade", "svac fade"),
        ("high trade-sign-autocorr regime",
         "high signed-volume-autocorr regime"),
        ('reason="TRADE_SIGN_AUTOCORR_HTF"',
         'reason="SIGNED_VOLUME_AUTOCORR_HTF"'),
    ]
    text = _replace_pairs(text, pairs)
    text = re.sub(r"(?<![A-Za-z])TSA_WIN", "SVAC_WIN", text)
    text = re.sub(r"(?<![A-Za-z_])TSA(?![A-Za-z_])", "SVAC", text)

    # Replace series body.
    start = text.find("def signed_volume_autocorr_series(")
    if start < 0:
        raise SystemExit("series fn missing after rename")
    end = text.find("\ndef bounce_signs(", start)
    if end < 0:
        raise SystemExit("bounce_signs missing")
    text = text[:start] + SERIES_FN.strip() + "\n\n" + text[end + 1 :]

    # Replace climax/fade/side
    c0 = text.find("def is_svac_climax(")
    if c0 < 0:
        raise SystemExit("is_svac_climax missing")
    c1 = text.find("\ndef assert_signed_volume_autocorr_htf_geometry(", c0)
    if c1 < 0:
        raise SystemExit("assert geometry missing")
    text = text[:c0] + CLIMAX_FADE_BLOCK.strip() + "\n\n\n" + text[c1 + 1 :]

    new_geom = '''    # Autocorr toy: climax at i=4 with +0.9 then fade to +0.25.
    intens = np.array([0.2, 0.2, 0.2, 0.2, 0.9, 0.25], dtype=np.float64)
    dp = np.array([1.0, 1.0, 1.0, 1.0, 5.0, 1.5], dtype=np.float64)
    signs = bounce_signs(dp)
    mean_lam = rolling_mean_mag(np.abs(intens), look=4)
    side, j = find_svac_fade(
        intens, signs, mean_lam, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side != 1 or j != 4:
        raise RuntimeError(f"expected svac fade at j=4 sign=+1 got side={side} j={j}")
    if svac_side(1, "SvacFade") != -1:
        raise RuntimeError("SvacFade must fade high signed-volume-autocorr regime")
    if svac_side(1, "SvacWith") != 1:
        raise RuntimeError("SvacWith must follow high signed-volume-autocorr regime")
    if svac_side(1, "SvacBoth") != -1:
        raise RuntimeError("SvacBoth prefers fade")
    # Negative climax also fires.
    intens_neg = np.array([-0.2, -0.2, -0.2, -0.2, -0.9, -0.25], dtype=np.float64)
    signs_neg = bounce_signs(intens_neg)
    mean_neg = rolling_mean_mag(np.abs(intens_neg), look=4)
    side_n, j_n = find_svac_fade(
        intens_neg, signs_neg, mean_neg, i=5, fade_max=3, climax_mult=2.0, fade_frac=0.45
    )
    if side_n != -1 or j_n != 4:
        raise RuntimeError(f"expected neg svac fade j=4 sign=-1 got side={side_n} j={j_n}")
    if not is_svac_climax(0.9, 0.2, 2.0):
        raise RuntimeError("+svac climax must fire")
    if not is_svac_climax(-0.9, 0.2, 2.0):
        raise RuntimeError("-svac climax must fire on |rho|")

    n = 200
    dtype = np.dtype(
        [
            ("time", "i8"),
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("spread", "f8"),
            ("real_volume", "f8"),
        ]
    )
    base = 100.0
    half = 0.05

    # Persistent same-sign size-weighted runs → high +ρ (signed-volume persistence).
    bars_hi = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_hi["time"][i] = i
        bars_hi["open"][i] = m - 0.01
        bars_hi["high"][i] = m + half
        bars_hi["low"][i] = m - half
        # long + runs of 8 bars, then short - runs of 8 → within W=24 still high |ρ|
        block = (i // 8) % 2
        bars_hi["close"][i] = m + (half * 0.9 if block == 0 else -half * 0.9)
        # constant size within runs → strongly +ρ (size-asymmetric path is bars_mix)
        bars_hi["tick_volume"][i] = 1000.0

    rho_hi, signs_hi = signed_volume_autocorr_series(
        bars_hi, win=SVAC_WIN, vol_floor=VOL_FLOOR
    )
    warm = SVAC_WIN + 2
    if np.any(np.isfinite(rho_hi[:warm])):
        raise RuntimeError("SVAC before warm must be NaN")
    hi_m = float(np.nanmean(rho_hi[warm:]))
    if not (np.isfinite(hi_m) and hi_m > 0.3):
        raise RuntimeError(f"persistent signed-vol SVAC must be + got {hi_m}")

    # Strict alternating signs with equal size → strongly negative ρ.
    bars_alt = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_alt["time"][i] = i
        bars_alt["open"][i] = m
        bars_alt["high"][i] = m + half
        bars_alt["low"][i] = m - half
        bars_alt["close"][i] = m + (half * 0.9 if (i % 2) == 0 else -half * 0.9)
        bars_alt["tick_volume"][i] = 1000.0
    rho_alt, _ = signed_volume_autocorr_series(
        bars_alt, win=SVAC_WIN, vol_floor=VOL_FLOOR
    )
    alt_m = float(np.nanmean(rho_alt[warm:]))
    if not (np.isfinite(alt_m) and alt_m < -0.4):
        raise RuntimeError(f"alternating signed-vol SVAC must be - got {alt_m}")

    # Sparse / cancel → low |ρ| relative to persistent.
    bars_lo = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.5 * i
        bars_lo["time"][i] = i
        bars_lo["open"][i] = m
        bars_lo["high"][i] = m + half
        bars_lo["low"][i] = m - half
        if (i % 7) == 0:
            bars_lo["close"][i] = m + half * 0.9
            bars_lo["tick_volume"][i] = 800.0
        elif (i % 7) == 1:
            bars_lo["close"][i] = m - half * 0.9
            bars_lo["tick_volume"][i] = 800.0
        else:
            bars_lo["close"][i] = m
            bars_lo["tick_volume"][i] = 0.0
    rho_lo, _ = signed_volume_autocorr_series(
        bars_lo, win=SVAC_WIN, vol_floor=VOL_FLOOR
    )
    lo_m = float(np.nanmean(np.abs(rho_lo[warm:])))
    if lo_m >= abs(hi_m) * 0.95 and lo_m >= 0.85:
        raise RuntimeError(
            f"sparse SVAC |rho| must not match persistent got lo={lo_m} hi={hi_m}"
        )

    lo = warm
    svac_v = np.nan_to_num(rho_hi[lo:], nan=0.0)
    svac_alt_v = np.nan_to_num(rho_alt[lo:], nan=0.0)
    svac_lo_v = np.nan_to_num(rho_lo[lo:], nan=0.0)

    # ≠ TSA: size-asymmetric alternating signs — TSA sees only ±1 pattern;
    # SVAC weights by |s|. Build path where TSA≈−1 but SVAC near 0 (big vs tiny).
    from a6research.trade_sign_autocorr_htf_strats_v1 import (
        trade_sign_autocorr_series,
    )

    bars_mix = np.zeros(n, dtype=dtype)
    for i in range(n):
        m = base + 0.02 * i
        bars_mix["time"][i] = i
        bars_mix["open"][i] = m
        bars_mix["high"][i] = m + half
        bars_mix["low"][i] = m - half
        # + tiny, − huge alternating → TSA strongly − (signs alternate);
        # SVAC dominated by large − runs → less negative / different scale path
        if (i % 2) == 0:
            bars_mix["close"][i] = m + half * 0.9
            bars_mix["tick_volume"][i] = 10.0
        else:
            bars_mix["close"][i] = m - half * 0.9
            bars_mix["tick_volume"][i] = 5000.0
    rho_mix, _ = signed_volume_autocorr_series(
        bars_mix, win=SVAC_WIN, vol_floor=VOL_FLOOR
    )
    tsa_mix, _ = trade_sign_autocorr_series(
        bars_mix, win=24, vol_floor=VOL_FLOOR
    )
    svac_mix_v = np.nan_to_num(rho_mix[lo:], nan=0.0)
    tsa_mix_v = np.nan_to_num(tsa_mix[lo:], nan=0.0)
    if np.allclose(svac_mix_v, tsa_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not equal TSA path on size-asymmetric")
    if float(np.max(np.abs(svac_mix_v - tsa_mix_v))) < 0.15:
        raise RuntimeError("SVAC must diverge from TSA when size weights matter")

    # On equal-size alternating, TSA≈SVAC≈−1 — still distinct mechanism
    # (sign-only vs size-weighted); force diverge via mix above.
    tsa_alt, _ = trade_sign_autocorr_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    tsa_alt_v = np.nan_to_num(tsa_alt[lo:], nan=0.0)
    # Equal-size alt: both strongly −; require SVAC stays in [-1,1]
    if float(np.nanmean(rho_alt[lo:])) >= -0.2:
        raise RuntimeError("equal-size alt SVAC must be strongly negative")
    if float(np.max(np.abs(svac_alt_v))) > 1.0 + 1e-6:
        raise RuntimeError("SVAC must stay in [-1,1]")

    # ≠ STAI signed count rate
    from a6research.signed_trade_arrival_intensity_htf_strats_v1 import (
        signed_trade_arrival_intensity_series,
    )

    stai_alt, _ = signed_trade_arrival_intensity_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    stai_alt_v = np.nan_to_num(stai_alt[lo:], nan=0.0)
    if np.allclose(svac_alt_v, stai_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC alt path must not equal STAI path")
    if float(np.nanmean(np.abs(stai_alt[lo:]))) > 0.25:
        raise RuntimeError("STAI on alternating signs must be near 0")
    if float(np.max(np.abs(svac_alt_v - stai_alt_v))) < 0.4:
        raise RuntimeError("SVAC must diverge from STAI on alternating signs")

    # ≠ SVAI signed volume throughput (mean s, not autocorr)
    from a6research.signed_volume_arrival_intensity_htf_strats_v1 import (
        signed_volume_arrival_intensity_series,
    )

    svai_hi, _ = signed_volume_arrival_intensity_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    svai_hi_v = np.nan_to_num(svai_hi[lo:], nan=0.0)
    if np.allclose(svac_v, svai_hi_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not be identical to SVAI path")
    if float(np.max(np.abs(svai_hi_v))) < 50.0:
        raise RuntimeError("SVAI on size-varying path must be large volume-scale")
    if float(np.max(np.abs(svac_v - svai_hi_v))) < 50.0:
        raise RuntimeError("SVAC must diverge from SVAI by volume scale")

    # ≠ VAI unsigned
    from a6research.volume_arrival_intensity_htf_strats_v1 import (
        volume_arrival_intensity_series,
    )

    vai_lo, _ = volume_arrival_intensity_series(
        bars_lo, win=24, vol_floor=VOL_FLOOR
    )
    vai_lo_v = np.nan_to_num(vai_lo[lo:], nan=0.0)
    if np.allclose(svac_lo_v, vai_lo_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not equal VAI unsigned path")

    # ≠ TAI unsigned count
    from a6research.trade_arrival_intensity_htf_strats_v1 import (
        trade_arrival_intensity_series,
    )

    tai_alt, _ = trade_arrival_intensity_series(
        bars_alt, win=24, vol_floor=VOL_FLOOR
    )
    tai_alt_v = np.nan_to_num(tai_alt[lo:], nan=0.0)
    if np.allclose(svac_alt_v, tai_alt_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC alt path must not equal TAI path")
    if float(np.nanmean(tai_alt[lo:])) <= 0.5:
        raise RuntimeError("TAI on alt path must stay positive count rate")

    # ≠ OFI ratio
    from a6research.order_flow_imbalance_htf_strats_v1 import (
        rolling_ofi_ratio,
        signed_volume_series as _sv,
    )

    s_m, v_m = _sv(bars_mix)
    ofi_mix = rolling_ofi_ratio(s_m, v_m, win=24)
    ofi_mix_v = np.nan_to_num(ofi_mix[lo:], nan=0.0)
    if np.allclose(svac_mix_v, ofi_mix_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not be identical to OFI ratio path")
    if float(np.max(np.abs(svac_mix_v - ofi_mix_v))) < 0.15:
        raise RuntimeError("SVAC must diverge from OFI on size-asymmetric signs")

    # ≠ SVP same-sign run length (persistence) — run_lengths integer path
    from a6research.signed_volume_persistence_htf_strats_v1 import (
        run_lengths,
        signed_bar_signs,
    )

    s_hi, _ = _sv(bars_hi)
    svp_runs = run_lengths(signed_bar_signs(s_hi)).astype(np.float64)
    svp_v = np.nan_to_num(svp_runs[lo:], nan=0.0)
    if np.allclose(svac_v, svp_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not be identical to SVP run-length path")
    if float(np.max(np.abs(svac_v - svp_v))) < 1.0:
        raise RuntimeError("SVAC must diverge from SVP run lengths")

    # ≠ TS / TSK / TSS / TSD
    from a6research.trade_size_htf_strats_v1 import trade_size_series
    from a6research.trade_size_kurtosis_htf_strats_v1 import trade_size_kurtosis_series
    from a6research.trade_size_skew_htf_strats_v1 import trade_size_skew_series
    from a6research.trade_size_dispersion_htf_strats_v1 import (
        trade_size_dispersion_series,
    )

    for name, fn in (
        ("TS", trade_size_series),
        ("TSK", trade_size_kurtosis_series),
        ("TSS", trade_size_skew_series),
        ("TSD", trade_size_dispersion_series),
    ):
        other, _ = fn(bars_hi, win=24, vol_floor=VOL_FLOOR)
        if np.allclose(svac_v, np.nan_to_num(other[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVAC path must not be identical to {name} path")

    # ≠ SLTCS / SLTS
    from a6research.signed_large_trade_count_share_htf_strats_v1 import (
        signed_large_trade_count_share_series,
    )
    from a6research.signed_large_trade_share_htf_strats_v1 import (
        signed_large_trade_share_series,
    )

    sltcs, _ = signed_large_trade_count_share_series(
        bars_hi, win=24, vol_floor=VOL_FLOOR
    )
    if np.allclose(svac_v, np.nan_to_num(sltcs[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not be identical to SLTCS share path")
    slts, _ = signed_large_trade_share_series(bars_hi, win=24, vol_floor=VOL_FLOOR)
    if np.allclose(svac_v, np.nan_to_num(slts[lo:], nan=0.0), rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC path must not be identical to SLTS share path")

    # ≠ QAR / TD / TQR / QRI / QS / ITS / ICX / IAS / PTIS / TID / DR / RHL / Kyle / Amihud
    from a6research.quote_arrival_rate_htf_strats_v1 import quote_arrival_rate_series
    from a6research.trade_duration_htf_strats_v1 import trade_duration_series
    from a6research.trade_quote_ratio_htf_strats_v1 import trade_quote_ratio_series
    from a6research.quote_revision_intensity_htf_strats_v1 import (
        quote_revision_intensity_series,
    )
    from a6research.quote_slope_htf_strats_v1 import quote_slope_intensity
    from a6research.impact_term_structure_htf_strats_v1 import (
        impact_term_structure_series,
    )
    from a6research.impact_convexity_htf_strats_v1 import impact_convexity_series
    from a6research.impact_asymmetry_htf_strats_v1 import impact_asymmetry_series
    from a6research.perm_temp_impact_share_htf_strats_v1 import (
        perm_temp_impact_share_series,
    )
    from a6research.temp_impact_decay_htf_strats_v1 import temp_impact_decay_series
    from a6research.depth_replenishment_htf_strats_v1 import depth_replenishment_series
    from a6research.resilience_half_life_htf_strats_v1 import (
        resilience_half_life_series,
    )
    from a6research.kyle_lambda_proxy_htf_strats_v1 import (
        kyle_lambda_series,
        window_price_delta,
        window_sum_signed,
    )
    from a6research.amihud_illiquidity_htf_strats_v1 import amihud_illiquidity

    checks = [
        ("QAR", quote_arrival_rate_series(bars_alt, win=24, rev_floor=1e-5)[0]),
        ("TD", trade_duration_series(bars_lo, win=24, vol_floor=VOL_FLOOR)[0]),
        ("TQR", trade_quote_ratio_series(bars_alt, win=24, rev_floor=1e-5)[0]),
        ("QRI", quote_revision_intensity_series(bars_alt, win=24, flow_mult=1.5)[0]),
        ("QS", quote_slope_intensity(bars_alt, win=24, lag=0)),
        ("ITS", impact_term_structure_series(
            bars_alt, win=24, h_short=4, h_long=12, shock_mult=2.0
        )[0]),
        ("ICX", impact_convexity_series(bars_alt, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("IAS", impact_asymmetry_series(bars_alt, win=24, perm_h=12, shock_mult=2.0)[0]),
        ("PTIS", perm_temp_impact_share_series(
            bars_alt, win=24, perm_h=12, shock_mult=2.0
        )[0]),
        ("TID", temp_impact_decay_series(
            bars_alt, win=24, tid_max=12, shock_mult=2.0
        )[0]),
        ("DR", depth_replenishment_series(bars_alt, win=24, dr_max=12)[0]),
        ("RHL", resilience_half_life_series(bars_alt, win=24, rhl_max=12, look=24)[0]),
        ("Amihud", amihud_illiquidity(bars_alt, win=12)),
    ]
    s, _v = _sv(bars_alt)
    dp_w = window_price_delta(bars_alt, win=12)
    sum_s = window_sum_signed(s, win=12)
    checks.append(("Kyle", kyle_lambda_series(dp_w, sum_s)))
    for name, series in checks:
        other = np.nan_to_num(series[lo:] if len(series) == n else series, nan=0.0)
        if len(other) != len(svac_alt_v):
            other = np.nan_to_num(series[lo:lo + len(svac_alt_v)], nan=0.0)
        if np.allclose(svac_alt_v, other[: len(svac_alt_v)], rtol=1e-6, atol=1e-9):
            raise RuntimeError(f"SVAC path must not be identical to {name} path")

    # RVOL≈1 proxy must not equal SVAC alt (≈ −1)
    rvol_proxy = np.ones(len(svac_alt_v), dtype=np.float64)
    if np.allclose(svac_alt_v, rvol_proxy, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC signed-vol autocorr must not equal RVOL≈1 proxy")

    # ≠ return autocorr of mid returns (price), on alternating OHLC signs
    mid = 0.5 * (bars_alt["high"] + bars_alt["low"])
    rets = np.zeros(n, dtype=np.float64)
    rets[1:] = np.diff(mid) / np.maximum(mid[:-1], 1e-12)
    ret_rho = np.full(n, np.nan, dtype=np.float64)
    for i in range(warm, n):
        w = rets[i - SVAC_WIN + 1 : i + 1]
        mu = float(np.mean(w))
        num = 0.0
        den = 0.0
        for k in range(1, len(w)):
            num += (w[k] - mu) * (w[k - 1] - mu)
        for k in range(len(w)):
            den += (w[k] - mu) ** 2
        ret_rho[i] = 0.0 if den <= 1e-18 else num / den
    ret_v = np.nan_to_num(ret_rho[lo:], nan=0.0)
    if np.allclose(svac_alt_v, ret_v, rtol=1e-6, atol=1e-9):
        raise RuntimeError("SVAC must not equal price-return autocorr path")
'''

    g0 = text.find("def assert_signed_volume_autocorr_htf_geometry() -> None:")
    if g0 < 0:
        raise SystemExit("assert geom missing")
    g_body = text.find("\n", g0) + 1
    g1 = text.find("\ndef strat_signed_volume_autocorr_htf(", g_body)
    if g1 < 0:
        raise SystemExit("strat missing")
    text = text[:g_body] + new_geom + "\n\n" + text[g1 + 1 :]

    text = text.replace('"TSA_WIN"', '"SVAC_WIN"')
    text = text.replace(
        '"trade_sign_autocorr_series"',
        '"signed_volume_autocorr_series"',
    )
    text = text.replace("tsa_win", "svac_win")

    DST_STRATS.write_text(text, encoding="utf-8")
    print(f"wrote {DST_STRATS}")


def gen_v1() -> None:
    raw = SRC_V1.read_text(encoding="utf-8")
    idx = raw.find("from __future__")
    if idx < 0:
        raise SystemExit("v1: no future import")
    text = V1_HEADER + raw[idx:]

    pairs = [
        ("trade_sign_autocorr_htf", "signed_volume_autocorr_htf"),
        ("trade-sign-autocorr-htf", "signed-volume-autocorr-htf"),
        ("trade-sign-autocorr", "signed-volume-autocorr"),
        ("TRADE_SIGN_AUTOCORR", "SIGNED_VOLUME_AUTOCORR"),
        ("thick_edge_trade_sign_autocorr",
         "thick_edge_signed_volume_autocorr"),
        ("THICK_EDGE_TSAHTF", "THICK_EDGE_SVACHTF"),
        ("THICK_EDGE_TSA", "THICK_EDGE_SVAC"),
        ("H-TSA-", "H-SVAC-"),
        ("TSAHTF", "SVACHTF"),
        ("tsa-", "svac-"),
        ("is_tsa_passer", "is_svac_passer"),
        ("TsaFade", "SvacFade"),
        ("TsaWith", "SvacWith"),
        ("TsaBoth", "SvacBoth"),
        ("tsa_win", "svac_win"),
        ("TSA_WIN", "SVAC_WIN"),
        ("NEXT_FAMILY = \"signed-volume-autocorr-htf\"",
         "NEXT_FAMILY = \"unsigned-volume-autocorr-htf\""),
        ("register_trade_sign_autocorr_htf_runners",
         "register_signed_volume_autocorr_htf_runners"),
        ("assert_trade_sign_autocorr_htf_geometry",
         "assert_signed_volume_autocorr_htf_geometry"),
        ("from a6research.trade_sign_autocorr_htf_strats_v1",
         "from a6research.signed_volume_autocorr_htf_strats_v1"),
        ("UPSTREAM_STAI", "UPSTREAM_TSA"),
        ("thick_edge_signed_trade_arrival_intensity_htf_2026_12_10",
         "thick_edge_trade_sign_autocorr_htf_2026_12_10"),
        ("ortho_base_plus_tsa_admitted", "ortho_base_plus_svac_admitted"),
        ("admitted trade-sign-autocorr",
         "admitted signed-volume-autocorr"),
        ("trade-sign lag-1 autocorr",
         "signed-volume lag-1 autocorr"),
        ("≠ STAI signed count; ≠ SVAI signed vol; ≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio",
         "≠ TSA sign autocorr; ≠ STAI signed count; ≠ SVAI signed vol; ≠ VAI unsigned; ≠ TAI count; ≠ OFI ratio"),
        ('"not_signed_trade_arrival_intensity": True,',
         '"not_signed_trade_arrival_intensity": True,\n'
         '            "not_trade_sign_autocorr": True,\n'
         '            "trade_sign_autocorr_exhausted_honored": True,'),
        ('"signed_trade_arrival_intensity_exhausted_honored": True,',
         '"signed_trade_arrival_intensity_exhausted_honored": True,'),
    ]
    text = _replace_pairs(text, pairs)

    n0 = text.find("NEXT_FAMILY_NOTE = (")
    if n0 < 0:
        raise SystemExit("NEXT_FAMILY_NOTE missing")
    n1 = text.find("\n\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        n1 = text.find("\nSYMBOLS_CANDIDATE", n0)
    if n1 < 0:
        raise SystemExit("SYMBOLS after NEXT missing")
    text = text[:n0] + NEXT_NOTE + "\n" + text[n1:]

    m0 = text.find('"mechanism": (')
    if m0 < 0:
        raise SystemExit("mechanism missing")
    m1 = text.find('"higher_moment_jump_pause_honored"', m0)
    if m1 < 0:
        raise SystemExit("after mechanism missing")
    text = text[:m0] + MECH + "\n        " + text[m1:]

    text = text.replace("族 trade-sign-autocorr-htf",
                        "族 signed-volume-autocorr-htf")
    text = text.replace(
        "trade-sign lag-1 autocorr climax→fade",
        "signed-volume lag-1 autocorr climax→fade",
    )
    if text.count("not_trade_sign_autocorr") == 0:
        text = text.replace(
            '"not_signed_trade_arrival_intensity": True,',
            '"not_trade_sign_autocorr": True,\n'
            '            "trade_sign_autocorr_exhausted_honored": True,\n'
            '            "not_signed_trade_arrival_intensity": True,',
        )

    text = text.replace(
        "# A priori session for stacking (trade-sign-autocorr fade often clusters in London liquidity).",
        "# A priori session for stacking (signed-volume-autocorr fade often clusters in London liquidity).",
    )
    if '"not_return_autocorr_fade": True' not in text:
        text = text.replace(
            '"not_cross_residual_iso": True,',
            '"not_cross_residual_iso": True,\n            "not_return_autocorr_fade": True,',
        )

    DST_V1.write_text(text, encoding="utf-8")
    print(f"wrote {DST_V1}")


def gen_runner() -> None:
    DST_RUNNER.write_text(
        '''"""CLI: signed-volume-autocorr HTF (lag-1 signed-vol autocorr + ortho/AR stack)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "lib"))

from a6research.signed_volume_autocorr_htf_v1 import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
''',
        encoding="utf-8",
    )
    print(f"wrote {DST_RUNNER}")


if __name__ == "__main__":
    gen_strats()
    gen_v1()
    gen_runner()
    print("OK")
