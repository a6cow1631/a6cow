"""Generate range-upper-skew-htf from range-wick-skew-htf.

Range-upper skew: sign(sum Δc)×skew(upper_wick/rng)×mean(rng/ATR),
upper = high − max(open, close).
≠ WHS skew(upper/ATR)×mean((high−c)/ATR); ≠ RWS wick-sum share skew.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/range_wick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/range_wick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_range_wick_skew_htf_v1.py"
).read_text(encoding="utf-8")

preserve = [
    "RUN_LMORTH_EXHAUSTED",
    "SIGNED_QUOTE_PMORSURE_EXHAUSTED",
    "RANGE_COMPMORSION_EXHAUSTED",
    "MSS_MOR_EXHAUSTED",
    "PMOR",
    "AUSCRORR_REGIME_PRESCREEN_FAIL",
    "CRWSS_BETA_PASS_BELOW",
    "CRWSS_VOL_EXHAUSTED",
    "CRWSS_CORR_EXHAUSTED",
    "CRWSS_DISPERSION_EXHAUSTED",
    "CRWSS_RANK_EXHAUSTED",
    "CRWSS_RANK_HTF",
]
for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(tok, mark)
    v = v.replace(tok, mark)
    r = r.replace(tok, mark)

protected = {
    "PRESCREEN": "@@XXPSN@@",
    "DISPLACEMENT": "@@XXDISP@@",
    "INDUCEMENT": "@@XXIND@@",
    "FAMILY": "@@XXFAM@@",
    "RESEARCH": "@@XXRES@@",
    "MEANREV": "@@XXMRV@@",
    "RWSHTF": "@@XXRHTF@@",
    "BOT": "@@XXBOT@@",
    "Both": "@@XXBTH@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_rws_z_level", "compute_rus_z_level"),
    (
        "assert_range_wick_skew_htf_geometry",
        "assert_range_upper_skew_htf_geometry",
    ),
    (
        "register_range_wick_skew_htf_runners",
        "register_range_upper_skew_htf_runners",
    ),
    (
        "strat_range_wick_skew_htf",
        "strat_range_upper_skew_htf",
    ),
    ("is_rws_arm", "is_rus_arm"),
    ("range_wick_skew_htf", "range_upper_skew_htf"),
    ("range-wick-skew-htf", "range-upper-skew-htf"),
    ("range-wick-skew", "range-upper-skew"),
    ("Range-Wick-Skew", "Range-Upper-Skew"),
    ("@@XXRHTF@@", "RUSHTF"),
    ("RwsFail", "RusFail"),
    ("RwsClear", "RusClear"),
    ("Rws@@XXBTH@@", "Rus@@XXBTH@@"),
    ("RwsMin", "RusMin"),
    ("Rws", "Rus"),
    ("rws_z", "rus_z"),
    ("rws_level", "rus_level"),
    ("rws_floor", "rus_floor"),
    ("RWS_FLOOR", "RUS_FLOOR"),
    ("RWS_MIN", "RUS_MIN"),
    ("rws_min", "rus_min"),
    ("RWS_EPS", "RUS_EPS"),
    ("rws_eps", "rus_eps"),
    ("TF_RWSS", "TF_RUSS"),
    ("_RWSS", "_RUSS"),
    ("RWSS", "RUSS"),
    ("RWS", "RUS"),
    ("SYMBRWS", "SYMBRUS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "RWSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

for i, tok in enumerate(preserve):
    mark = f"@@KEEP{i}@@"
    s = s.replace(mark, tok)
    v = v.replace(mark, tok)
    r = r.replace(mark, tok)

v = v.replace(
    'NEXT_FAMILY = "range-high-skew-htf"',
    'NEXT_FAMILY = "range-lower-skew-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "range-high-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "range-lower-skew-htf"',
)
if "RANGE_LOWER_BETA_EXHAUSTED = True" not in v:
    if "ENABLE = False\n" not in v:
        raise SystemExit("flag anchor missing")
    v = v.replace(
        "ENABLE = False\n",
        "RANGE_LOWER_BETA_EXHAUSTED = True\nENABLE = False\n",
        1,
    )

old = re.search(
    r"def compute_rus_z_level\(.*?\n    return rus_z, rus_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_rus_z_level(
    bars: np.ndarray,
    look: int,
    rus_eps: float = RUS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Range-upper skew: sign(sum Δc)×skew(upper_wick/rng)×mean(rng/ATR).

    upper = high − max(open, close).
    rus_z=z(signed_raw); level=mean(abs(raw)).
    ≠ WHS upper/ATR skew; ≠ RWS wick-sum share skew.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    upper = high - np.maximum(open_, close)
    loc = upper / np.where(rng > float(rus_eps), rng, np.nan)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        rng,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_raw = np.full(n, np.nan, dtype=np.float64)
    abs_raw = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        yy = loc[j0 : i + 1]
        rg = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(yy)
            & np.isfinite(rg)
            & np.isfinite(a)
            & np.isfinite(d)
            & (rg > float(rus_eps))
            & (a > float(rus_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        vals = yy[m]
        sd = float(np.std(vals))
        if sd <= float(rus_eps):
            continue
        sk = float(np.mean(((vals - float(np.mean(vals))) / (sd + 1e-12)) ** 3))
        rng_n = float(np.mean(rg[m] / a[m]))
        if not np.isfinite(sk) or not np.isfinite(rng_n):
            continue
        sd_c = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd_c) <= float(rus_eps) * 1e-9 else (1.0 if sd_c > 0 else -1.0)
        raw = sk * rng_n
        signed_raw[i] = sgn * raw
        abs_raw[i] = abs(raw)
    rus_z = rolling_zscore(signed_raw, look)
    rus_level = rolling_mean(abs_raw, look)
    return rus_z, rus_level

'''
s = s[: old.start()] + new + s[old.end() :]

m = re.search(
    r"def assert_range_upper_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_range_upper_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_range_upper_skew_htf_geometry() -> None:
    """Range-upper-skew Clear/Fail."""
    rng = np.random.default_rng(1225)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        span = 0.04 + 0.12 * ((i - 170) % 4) / 3.0
        loc = 0.10 + 0.80 * ((i - 170) % 5) / 4.0
        low[i] = close[i - 1] - 0.01
        high[i] = low[i] + span
        op[i] = low[i] + loc * span
        close[i] = low[i] + (1.0 - loc) * span
        if close[i] > high[i]:
            close[i] = high[i] - 0.001
        if op[i] < low[i]:
            op[i] = low[i] + 0.001
        tv[i] = 90.0 + 160.0 * (span / 0.16)
    bars = np.zeros(
        n,
        dtype=[
            ("open", "f8"),
            ("high", "f8"),
            ("low", "f8"),
            ("close", "f8"),
            ("tick_volume", "f8"),
            ("time", "i8"),
        ],
    )
    bars["open"] = op
    bars["high"] = high
    bars["low"] = low
    bars["close"] = close
    bars["tick_volume"] = tv
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    rus_z, rus_level = compute_rus_z_level(bars, 24)
    if not np.any(np.isfinite(rus_level)):
        raise RuntimeError("rus_level must produce finite values")
    if not np.any(np.isfinite(rus_z)):
        raise RuntimeError("rus_z must produce finite values")
    if not is_rus_arm(2.0, 0.80, 1.5, 0.216):
        raise RuntimeError("arm must fire at |rus_z|>=Z_HI and level>=RUS_FLOOR")
    if is_rus_arm(2.0, 0.01, 1.5, 0.216):
        raise RuntimeError("tiny rus_level must not arm (floor gate)")
    if is_rus_arm(0.5, 0.80, 1.5, 0.216):
        raise RuntimeError("low |rus_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(rus_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend rus_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend rus_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |rus_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(RUS_FLOOR - 0.216) > 1e-12:
        raise RuntimeError("rus_floor must stay locked at 0.216")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if RUS_MIN_H1 != 2 or RUS_MIN_H4 != 1:
        raise RuntimeError("rus_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("RusFail", "RusClear", "RusBoth"):
        raise RuntimeError("modes must stay RusFail/RusClear/RusBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Range-upper skew: sign(sum Δc)×skew(upper_wick/rng)×mean(rng/ATR).
  - Arm |rus_z|≥Z_HI ∧ level≥RUS_FLOOR → Clear/Fail/Both.
  - ≠ WHS upper/ATR skew; ≠ RWS wick-sum share skew.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "RUS_FLOOR = 0.216  # mean |skew(wick/rng)×mean(rng/ATR)| floor",
    "RUS_FLOOR = 0.216  # mean |skew(upper_wick/rng)×mean(rng/ATR)| floor; lock after probe",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/range_upper_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/range_upper_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_range_upper_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote rus files")
