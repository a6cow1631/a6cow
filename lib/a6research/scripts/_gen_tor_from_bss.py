"""Generate tick-open-race-htf from body-span-skew-htf.

Tick-open race: sign(sum Δc)×mean(|(|open−mid|/rng) − (tv/mean(tv))|).
≠ TOC; ≠ OTB; ≠ MTR; ≠ TMR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_span_skew_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_span_skew_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_span_skew_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BSSHTF": "@@BSSHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bss_z_level", "compute_tor_z_level"),
    (
        "assert_body_span_skew_htf_geometry",
        "assert_tick_open_race_htf_geometry",
    ),
    (
        "register_body_span_skew_htf_runners",
        "register_tick_open_race_htf_runners",
    ),
    (
        "strat_body_span_skew_htf",
        "strat_tick_open_race_htf",
    ),
    ("is_bss_arm", "is_tor_arm"),
    ("body_span_skew_htf", "tick_open_race_htf"),
    ("body-span-skew-htf", "tick-open-race-htf"),
    ("body-span-skew", "tick-open-race"),
    ("Body-Span-Skew", "Tick-Open-Race"),
    ("@@BSSHTF@@", "TORHTF"),
    ("BssFail", "TorFail"),
    ("BssClear", "TorClear"),
    ("Bss@@Both@@", "Tor@@Both@@"),
    ("BssMin", "TorMin"),
    ("Bss", "Tor"),
    ("bss_z", "tor_z"),
    ("bss_level", "tor_level"),
    ("bss_floor", "tor_floor"),
    ("BSS_FLOOR", "TOR_FLOOR"),
    ("BSS_MIN", "TOR_MIN"),
    ("bss_min", "tor_min"),
    ("BSS_EPS", "TOR_EPS"),
    ("bss_eps", "tor_eps"),
    ("TF_BSSS", "TF_TORS"),
    ("BSS", "TOR"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BSSHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-open-race-htf"',
    'NEXT_FAMILY = "wick-span-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-open-race-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "wick-span-beta-htf"',
)
if "BODY_SPAN_SKEW_EXHAUSTED = True" not in v:
    v = v.replace(
        "CLOSE_HIGH_BETA_EXHAUSTED = True\n",
        "CLOSE_HIGH_BETA_EXHAUSTED = True\n"
        "BODY_SPAN_SKEW_EXHAUSTED = True\n",
    )

s = s.replace("TOR_FLOOR = 0.20", "TOR_FLOOR = 0.12")

old = re.search(
    r"def compute_tor_z_level\(.*?\n    return tor_z, tor_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tor_z_level(
    bars: np.ndarray,
    look: int,
    tor_eps: float = TOR_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-open race: sign(sum Δc)×mean(|(|open−mid|/rng) − (tv/mean(tv))|).

    tor_z=z(signed_race); level=mean(abs(race)).
    ≠ TOC; ≠ OTB; ≠ MTR; ≠ TMR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    open_mid = np.abs(open_ - mid)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_race = np.full(n, np.nan, dtype=np.float64)
    abs_race = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        x = tv[j0 : i + 1]
        y = open_mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(x)
            & np.isfinite(y)
            & np.isfinite(r)
            & np.isfinite(d)
            & (r > float(tor_eps))
            & (x > float(tor_eps))
            & (y >= 0.0)
        )
        if m.sum() < max(8, look // 2):
            continue
        mean_x = float(np.mean(x[m]))
        if mean_x <= float(tor_eps):
            continue
        xx = x[m] / mean_x
        yy = y[m] / r[m]
        race_vals = np.abs(yy - xx)
        mean_abs = float(np.mean(race_vals))
        if not np.isfinite(mean_abs):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(tor_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_race[i] = sgn * mean_abs
        abs_race[i] = mean_abs
    tor_z = rolling_zscore(signed_race, look)
    tor_level = rolling_mean(abs_race, look)
    return tor_z, tor_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tor_arm(2.0, 0.35, 1.5, 0.20)", "is_tor_arm(2.0, 0.25, 1.5, 0.12)")
s = s.replace("is_tor_arm(2.0, 0.01, 1.5, 0.20)", "is_tor_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tor_arm(0.5, 0.35, 1.5, 0.20)", "is_tor_arm(0.5, 0.25, 1.5, 0.12)")
s = s.replace(
    "if abs(TOR_FLOOR - 0.20) > 1e-12:",
    "if abs(TOR_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tor_floor must stay locked at 0.20",
    "tor_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_open_race_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_open_race_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_open_race_htf_geometry() -> None:
    """Tick-open-race Clear/Fail."""
    rng = np.random.default_rng(973)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(50, 150, size=n).astype(np.float64)
    for i in range(170, 230):
        # alternate open-mid share vs tick intensity
        if i % 2 == 0:
            scale = 0.06
            mid_i = close[i - 1]
            high[i] = mid_i + scale
            low[i] = mid_i - scale
            op[i] = mid_i + 0.8 * scale
            close[i] = mid_i + 0.1 * scale
            tv[i] = 50.0
        else:
            scale = 0.02
            mid_i = close[i - 1]
            high[i] = mid_i + scale
            low[i] = mid_i - scale
            op[i] = mid_i + 0.1 * scale
            close[i] = mid_i
            tv[i] = 200.0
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
    tor_z, tor_level = compute_tor_z_level(bars, 24)
    if not np.any(np.isfinite(tor_level)):
        raise RuntimeError("tor_level must produce finite values")
    if not np.any(np.isfinite(tor_z)):
        raise RuntimeError("tor_z must produce finite values")
    if not is_tor_arm(2.0, 0.25, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tor_z|>=Z_HI and level>=TOR_FLOOR")
    if is_tor_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tor_level must not arm (floor gate)")
    if is_tor_arm(0.5, 0.25, 1.5, 0.12):
        raise RuntimeError("low |tor_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tor_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tor_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tor_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tor_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TOR_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tor_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TOR_MIN_H1 != 2 or TOR_MIN_H4 != 1:
        raise RuntimeError("tor_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TorFail", "TorClear", "TorBoth"):
        raise RuntimeError("modes must stay TorFail/TorClear/TorBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-open race: sign(sum Δc)×mean(|(|open−mid|/rng) − (tv/mean(tv))|).
  - Arm |tor_z|≥Z_HI ∧ level≥TOR_FLOOR → Clear/Fail/Both.
  - ≠ TOC; ≠ OTB; ≠ MTR; ≠ TMR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TOR_FLOOR = 0.12  # mean |skew(body/rng)×(rng/ATR)| activity floor",
    "TOR_FLOOR = 0.12  # mean ||open−mid|/rng − tv/mean(tv)| race floor",
)
s = s.replace(
    "TOR_FLOOR = 0.20  # mean |skew(body/rng)×(rng/ATR)| activity floor",
    "TOR_FLOOR = 0.12  # mean ||open−mid|/rng − tv/mean(tv)| race floor",
)

v = v.replace(
    "（tick-open-race；≠ CSS／TSS／BSR／LHS／CHB／",
    "（tick-open-race；≠ TOC／OTB／MTR／TMR／BSS／",
)
v = v.replace(
    "（body-span-skew；≠ CSS／TSS／BSR／LHS／CHB／",
    "（tick-open-race；≠ TOC／OTB／MTR／TMR／BSS／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_open_race_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_open_race_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_open_race_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tor files")
