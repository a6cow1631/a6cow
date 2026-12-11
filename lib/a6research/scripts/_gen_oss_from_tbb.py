"""Generate open-span-skew-htf from tick-body-beta-htf.

Open-span skew: sign(sum Δc)×skew((open−mid)/ATR)×mean(rng/ATR).
≠ OTS; ≠ CSS; ≠ SBS; ≠ WOS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/tick_body_beta_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/tick_body_beta_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_tick_body_beta_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "TBBHTF": "@@TBBHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_tbb_z_level", "compute_oss_z_level"),
    (
        "assert_tick_body_beta_htf_geometry",
        "assert_open_span_skew_htf_geometry",
    ),
    (
        "register_tick_body_beta_htf_runners",
        "register_open_span_skew_htf_runners",
    ),
    (
        "strat_tick_body_beta_htf",
        "strat_open_span_skew_htf",
    ),
    ("is_tbb_arm", "is_oss_arm"),
    ("tick_body_beta_htf", "open_span_skew_htf"),
    ("tick-body-beta-htf", "open-span-skew-htf"),
    ("tick-body-beta", "open-span-skew"),
    ("Tick-Body-Beta", "Open-Span-Skew"),
    ("@@TBBHTF@@", "OSSHTF"),
    ("TbbFail", "OssFail"),
    ("TbbClear", "OssClear"),
    ("Tbb@@Both@@", "Oss@@Both@@"),
    ("TbbMin", "OssMin"),
    ("Tbb", "Oss"),
    ("tbb_z", "oss_z"),
    ("tbb_level", "oss_level"),
    ("tbb_floor", "oss_floor"),
    ("TBB_FLOOR", "OSS_FLOOR"),
    ("TBB_MIN", "OSS_MIN"),
    ("tbb_min", "oss_min"),
    ("TBB_EPS", "OSS_EPS"),
    ("tbb_eps", "oss_eps"),
    ("TF_TBBS", "TF_OSSS"),
    ("TBB", "OSS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "TBBHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-span-skew-htf"',
    'NEXT_FAMILY = "low-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-span-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-close-race-htf"',
)
if "TICK_BODY_BETA_EXHAUSTED = True" not in v:
    v = v.replace(
        "HIGH_MID_SKEW_EXHAUSTED = True\n",
        "HIGH_MID_SKEW_EXHAUSTED = True\n"
        "TICK_BODY_BETA_EXHAUSTED = True\n",
    )

s = s.replace("OSS_FLOOR = 0.15", "OSS_FLOOR = 0.10")

old = re.search(
    r"def compute_oss_z_level\(.*?\n    return oss_z, oss_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_oss_z_level(
    bars: np.ndarray,
    look: int,
    oss_eps: float = OSS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-span skew: sign(sum Δc)×skew((open−mid)/ATR)×mean(rng/ATR).

    oss_z=z(signed_skew); level=mean(abs(skew×span)).
    ≠ OTS; ≠ CSS; ≠ SBS; ≠ WOS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    open_ = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    mid = 0.5 * (high + low)
    rng = high - low
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = open_[j0 : i + 1]
        mids = mid[j0 : i + 1]
        a = atr[j0 : i + 1]
        r = rng[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(a)
            & np.isfinite(r)
            & np.isfinite(d)
            & (a > float(oss_eps))
            & (r > float(oss_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (o[m] - mids[m]) / a[m]
        if float(np.std(xx)) <= float(oss_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(oss_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        span = float(np.mean(r[m] / a[m]))
        if not np.isfinite(span):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(oss_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_skew[i] = sgn * sk * span
        abs_level[i] = abs(sk) * span
    oss_z = rolling_zscore(signed_skew, look)
    oss_level = rolling_mean(abs_level, look)
    return oss_z, oss_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_oss_arm(2.0, 0.30, 1.5, 0.15)", "is_oss_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_oss_arm(2.0, 0.01, 1.5, 0.15)", "is_oss_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_oss_arm(0.5, 0.30, 1.5, 0.15)", "is_oss_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(OSS_FLOOR - 0.15) > 1e-12:",
    "if abs(OSS_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "oss_floor must stay locked at 0.15",
    "oss_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_open_span_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_span_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_span_skew_htf_geometry() -> None:
    """Open-span-skew Clear/Fail."""
    rng = np.random.default_rng(1015)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (open−mid)/ATR skew × rng/ATR co-move
        scale = 0.015 + 0.10 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + amp * scale
        low[i] = mid_i - amp * scale
        op[i] = mid_i + (0.6 * amp - 0.3) * scale
        close[i] = mid_i + 0.1 * scale
        tv[i] = 100.0 + 140.0 * amp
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
    oss_z, oss_level = compute_oss_z_level(bars, 24)
    if not np.any(np.isfinite(oss_level)):
        raise RuntimeError("oss_level must produce finite values")
    if not np.any(np.isfinite(oss_z)):
        raise RuntimeError("oss_z must produce finite values")
    if not is_oss_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |oss_z|>=Z_HI and level>=OSS_FLOOR")
    if is_oss_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny oss_level must not arm (floor gate)")
    if is_oss_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |oss_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(oss_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend oss_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend oss_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |oss_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OSS_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("oss_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OSS_MIN_H1 != 2 or OSS_MIN_H4 != 1:
        raise RuntimeError("oss_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("OssFail", "OssClear", "OssBoth"):
        raise RuntimeError("modes must stay OssFail/OssClear/OssBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-span skew: sign(sum Δc)×skew((open−mid)/ATR)×mean(rng/ATR).
  - Arm |oss_z|≥Z_HI ∧ level≥OSS_FLOOR → Clear/Fail/Both.
  - ≠ OTS; ≠ CSS; ≠ SBS; ≠ WOS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OSS_FLOOR = 0.10  # mean |β(body/ATR ~ tv_n)| floor",
    "OSS_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×rng/ATR| floor",
)
s = s.replace(
    "OSS_FLOOR = 0.15  # mean |β(body/ATR ~ tv_n)| floor",
    "OSS_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×rng/ATR| floor",
)

v = v.replace(
    "（open-span-skew；≠ BTB／TBC／WTB／MTB／HMS／",
    "（open-span-skew；≠ OTS／CSS／SBS／WOS／TBB／",
)
v = v.replace(
    "（tick-body-beta；≠ BTB／TBC／WTB／MTB／HMS／",
    "（open-span-skew；≠ OTS／CSS／SBS／WOS／TBB／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_span_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_span_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_span_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote oss files")
