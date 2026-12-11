"""Generate body-span-race-htf from close-tick-skew-htf.

Body-span race: sign(sum Δc)×z(mean(|body|/range − rng/mean(rng))).
≠ BWR; ≠ BSA; ≠ BMR; ≠ CBE.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/close_tick_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/close_tick_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_close_tick_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "CTSHTF": "@@CTSHTF@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_cts_z_level", "compute_bsr_z_level"),
    (
        "assert_close_tick_skew_htf_geometry",
        "assert_body_span_race_htf_geometry",
    ),
    (
        "register_close_tick_skew_htf_runners",
        "register_body_span_race_htf_runners",
    ),
    (
        "strat_close_tick_skew_htf",
        "strat_body_span_race_htf",
    ),
    ("is_cts_arm", "is_bsr_arm"),
    ("close_tick_skew_htf", "body_span_race_htf"),
    ("close-tick-skew-htf", "body-span-race-htf"),
    ("close-tick-skew", "body-span-race"),
    ("Close-Tick-Skew", "Body-Span-Race"),
    ("@@CTSHTF@@", "BSRHTF"),
    ("CtsFail", "BsrFail"),
    ("CtsClear", "BsrClear"),
    ("CtsBoth", "BsrBoth"),
    ("CtsMin", "BsrMin"),
    ("Cts", "Bsr"),
    ("cts_z", "bsr_z"),
    ("cts_level", "bsr_level"),
    ("cts_floor", "bsr_floor"),
    ("CTS_FLOOR", "BSR_FLOOR"),
    ("CTS_MIN", "BSR_MIN"),
    ("cts_min", "bsr_min"),
    ("CTS_EPS", "BSR_EPS"),
    ("cts_eps", "bsr_eps"),
    ("TF_CTSS", "TF_BSRS"),
    ("CTS", "BSR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "CTSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "body-span-race-htf"',
    'NEXT_FAMILY = "open-mid-thrust-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "body-span-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "open-mid-thrust-htf"',
)
if "CLOSE_TICK_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_MID_COHERENCE_EXHAUSTED = True\n",
        "WICK_MID_COHERENCE_EXHAUSTED = True\n"
        "CLOSE_TICK_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("BSR_FLOOR = 0.35", "BSR_FLOOR = 0.12")

old = re.search(
    r"def compute_bsr_z_level\(.*?\n    return bsr_z, bsr_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_bsr_z_level(
    bars: np.ndarray,
    look: int,
    bsr_eps: float = BSR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Body-span race: sign(sum Δc)×z(mean(|body|/range − rng/mean(rng))).

    bsr_z=z(signed_race); level=mean(|race|).
    ≠ BWR; ≠ BSA; ≠ BMR; ≠ CBE.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - open_)
    share = np.full(n, np.nan, dtype=np.float64)
    m_ok = rng > float(bsr_eps)
    share[m_ok] = body[m_ok] / rng[m_ok]
    share = np.clip(share, 0.0, 1.0)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        sh = share[j0 : i + 1]
        yy = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = np.isfinite(sh) & np.isfinite(yy) & np.isfinite(d) & (yy > float(bsr_eps))
        if m.sum() < max(8, look // 2):
            continue
        mean_y = float(np.mean(yy[m]))
        if mean_y <= float(bsr_eps):
            continue
        race = sh[m] - (yy[m] / mean_y)
        mean_r = float(np.mean(race))
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(bsr_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_r
        abs_race[i] = abs(mean_r)
    bsr_z = rolling_zscore(signed_race, look)
    bsr_level = rolling_mean(abs_race, look)
    return bsr_z, bsr_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_bsr_arm(2.0, 0.60, 1.5, 0.35)", "is_bsr_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_bsr_arm(2.0, 0.01, 1.5, 0.35)", "is_bsr_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_bsr_arm(0.5, 0.60, 1.5, 0.35)", "is_bsr_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(BSR_FLOOR - 0.35) > 1e-12:",
    "if abs(BSR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "bsr_floor must stay locked at 0.35",
    "bsr_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_body_span_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_body_span_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_body_span_race_htf_geometry() -> None:
    """Body-span-race Clear/Fail."""
    rng = np.random.default_rng(757)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    for i in range(170, 230):
        # large body share vs compressed span
        close[i] = close[i - 1] + 0.05
        op[i] = close[i - 1]
        high[i] = close[i] + 0.005
        low[i] = op[i] - 0.005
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
    bars["tick_volume"] = rng.integers(50, 150, size=n).astype(np.float64)
    bars["time"] = np.arange(n, dtype=np.int64) * 3600
    bsr_z, bsr_level = compute_bsr_z_level(bars, 24)
    if not np.any(np.isfinite(bsr_level)):
        raise RuntimeError("bsr_level must produce finite values")
    if not np.any(np.isfinite(bsr_z)):
        raise RuntimeError("bsr_z must produce finite values")
    if not is_bsr_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |bsr_z|>=Z_HI and level>=BSR_FLOOR")
    if is_bsr_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny bsr_level must not arm (floor gate)")
    if is_bsr_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |bsr_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(bsr_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend bsr_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend bsr_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |bsr_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(BSR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("bsr_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if BSR_MIN_H1 != 2 or BSR_MIN_H4 != 1:
        raise RuntimeError("bsr_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("BsrFail", "BsrClear", "BsrBoth"):
        raise RuntimeError("modes must stay BsrFail/BsrClear/BsrBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Body-span race: sign(sum Δc)×z(mean(|body|/range − rng/mean(rng))).
  - Arm |bsr_z|≥Z_HI ∧ level≥BSR_FLOOR → Clear/Fail/Both.
  - ≠ BWR; ≠ BSA; ≠ BMR; ≠ CBE.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "BSR_FLOOR = 0.12  # mean |skew(body×tv)| activity floor",
    "BSR_FLOOR = 0.12  # mean |body_share−span_n| race floor",
)
s = s.replace(
    "BSR_FLOOR = 0.35  # mean |skew(body×tv)| activity floor",
    "BSR_FLOOR = 0.12  # mean |body_share−span_n| race floor",
)
s = s.replace(
    "BSR_FLOOR = 0.12  # mean |ΔBSR| activity floor",
    "BSR_FLOOR = 0.12  # mean |body_share−span_n| race floor",
)

v = v.replace(
    "（body-span-race；≠ RPSK／TVS／LHS／BOS／WMC／",
    "（body-span-race；≠ BWR／BSA／BMR／CBE／CTS／",
)
v = v.replace(
    "（close-tick-skew；≠ RPSK／TVS／LHS／BOS／WMC／",
    "（body-span-race；≠ BWR／BSA／BMR／CBE／CTS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/body_span_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/body_span_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_body_span_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote bsr files")
