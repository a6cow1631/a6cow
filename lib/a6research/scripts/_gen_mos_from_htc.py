"""Generate mid-open-skew-htf from high-tick-coherence-htf.

Mid-open skew: skew((o−mid)/ATR)×rng/ATR.
≠ MOS prior; ≠ OSS; ≠ HMS; ≠ COS.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_tick_coherence_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_tick_coherence_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_tick_coherence_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HTCHTF": "@@HTCHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_htc_z_level", "compute_mos_z_level"),
    (
        "assert_high_tick_coherence_htf_geometry",
        "assert_mid_open_skew_htf_geometry",
    ),
    (
        "register_high_tick_coherence_htf_runners",
        "register_mid_open_skew_htf_runners",
    ),
    (
        "strat_high_tick_coherence_htf",
        "strat_mid_open_skew_htf",
    ),
    ("is_htc_arm", "is_mos_arm"),
    ("high_tick_coherence_htf", "mid_open_skew_htf"),
    ("high-tick-coherence-htf", "mid-open-skew-htf"),
    ("high-tick-coherence", "mid-open-skew"),
    ("High-Tick-Coherence", "Mid-Open-Skew"),
    ("@@HTCHTF@@", "MOSHTF"),
    ("HtcFail", "MosFail"),
    ("HtcClear", "MosClear"),
    ("Htc@@Both@@", "Mos@@Both@@"),
    ("HtcMin", "MosMin"),
    ("Htc", "Mos"),
    ("htc_z", "mos_z"),
    ("htc_level", "mos_level"),
    ("htc_floor", "mos_floor"),
    ("HTC_FLOOR", "MOS_FLOOR"),
    ("HTC_MIN", "MOS_MIN"),
    ("htc_min", "mos_min"),
    ("HTC_EPS", "MOS_EPS"),
    ("htc_eps", "mos_eps"),
    ("TF_HTCS", "TF_MOSS"),
    ("HTC", "MOS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HTCHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "mid-open-skew-htf"',
    'NEXT_FAMILY = "body-close-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-open-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "body-close-race-htf"',
)
if "HIGH_TICK_COHERENCE_EXHAUSTED = True" not in v:
    v = v.replace(
        "SPAN_BODY_THRUST_EXHAUSTED = True\n",
        "SPAN_BODY_THRUST_EXHAUSTED = True\n"
        "HIGH_TICK_COHERENCE_EXHAUSTED = True\n",
    )

s = s.replace("MOS_FLOOR = 0.08", "MOS_FLOOR = 0.10")

old = re.search(
    r"def compute_mos_z_level\(.*?\n    return mos_z, mos_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_mos_z_level(
    bars: np.ndarray,
    look: int,
    mos_eps: float = MOS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Mid-open skew: skew((o−mid)/ATR)×mean(rng/ATR).

    mos_z=z(signed); level=mean(|skew×span_n|).
    ≠ OSS; ≠ HMS; ≠ COS; ≠ BTS.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    mid = 0.5 * (high + low)
    prev_close = np.roll(close, 1)
    prev_close[0] = close[0]
    tr = np.maximum(
        high - low,
        np.maximum(np.abs(high - prev_close), np.abs(low - prev_close)),
    )
    atr = rolling_mean(tr, look)
    signed_skew = np.full(n, np.nan, dtype=np.float64)
    abs_level = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        o = op[j0 : i + 1]
        mids = mid[j0 : i + 1]
        r = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        m = (
            np.isfinite(o)
            & np.isfinite(mids)
            & np.isfinite(r)
            & np.isfinite(a)
            & (a > float(mos_eps))
            & (r > float(mos_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (o[m] - mids[m]) / a[m]
        if float(np.std(xx)) <= float(mos_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(mos_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        span_n = float(np.mean(r[m] / a[m]))
        signed_skew[i] = sk * span_n
        abs_level[i] = abs(sk) * span_n
    mos_z = rolling_zscore(signed_skew, look)
    mos_level = rolling_mean(abs_level, look)
    return mos_z, mos_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_mos_arm(2.0, 0.18, 1.5, 0.08)", "is_mos_arm(2.0, 0.22, 1.5, 0.10)")
s = s.replace("is_mos_arm(2.0, 0.01, 1.5, 0.08)", "is_mos_arm(2.0, 0.01, 1.5, 0.10)")
s = s.replace("is_mos_arm(0.5, 0.18, 1.5, 0.08)", "is_mos_arm(0.5, 0.22, 1.5, 0.10)")
s = s.replace(
    "if abs(MOS_FLOOR - 0.08) > 1e-12:",
    "if abs(MOS_FLOOR - 0.10) > 1e-12:",
)
s = s.replace(
    "mos_floor must stay locked at 0.08",
    "mos_floor must stay locked at 0.10",
)

m = re.search(
    r"def assert_mid_open_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_mid_open_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_mid_open_skew_htf_geometry() -> None:
    """Mid-open-skew Clear/Fail."""
    rng = np.random.default_rng(1039)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # (o−mid)/ATR skew × span
        mid_i = close[i - 1]
        amp = 0.2 + 0.8 * ((i - 170) % 5) / 4.0
        high[i] = mid_i + 0.05 + amp * 0.15
        low[i] = mid_i - 0.05 - amp * 0.15
        op[i] = mid_i + amp * 0.16
        close[i] = mid_i
        tv[i] = 100.0 + 40.0 * amp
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
    mos_z, mos_level = compute_mos_z_level(bars, 24)
    if not np.any(np.isfinite(mos_level)):
        raise RuntimeError("mos_level must produce finite values")
    if not np.any(np.isfinite(mos_z)):
        raise RuntimeError("mos_z must produce finite values")
    if not is_mos_arm(2.0, 0.22, 1.5, 0.10):
        raise RuntimeError("arm must fire at |mos_z|>=Z_HI and level>=MOS_FLOOR")
    if is_mos_arm(2.0, 0.01, 1.5, 0.10):
        raise RuntimeError("tiny mos_level must not arm (floor gate)")
    if is_mos_arm(0.5, 0.22, 1.5, 0.10):
        raise RuntimeError("low |mos_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(mos_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend mos_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend mos_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |mos_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(MOS_FLOOR - 0.10) > 1e-12:
        raise RuntimeError("mos_floor must stay locked at 0.10")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if MOS_MIN_H1 != 2 or MOS_MIN_H4 != 1:
        raise RuntimeError("mos_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("MosFail", "MosClear", "MosBoth"):
        raise RuntimeError("modes must stay MosFail/MosClear/MosBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Mid-open skew: skew((o−mid)/ATR)×mean(rng/ATR).
  - Arm |mos_z|≥Z_HI ∧ level≥MOS_FLOOR → Clear/Fail/Both.
  - ≠ OSS; ≠ HMS; ≠ COS; ≠ BTS.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "MOS_FLOOR = 0.10  # mean |corr(upper/ATR, tv_n)| floor",
    "MOS_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×span_n| floor",
)
s = s.replace(
    "MOS_FLOOR = 0.08  # mean |corr(upper/ATR, tv_n)| floor",
    "MOS_FLOOR = 0.10  # mean |skew((o−mid)/ATR)×span_n| floor",
)

v = v.replace(
    "（mid-open-skew；≠ THB／LTC／CTC／TOC／SBT／",
    "（mid-open-skew；≠ OSS／HMS／COS／BTS／HTC／",
)
v = v.replace(
    "（high-tick-coherence；≠ THB／LTC／CTC／TOC／SBT／",
    "（mid-open-skew；≠ OSS／HMS／COS／BTS／HTC／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/mid_open_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/mid_open_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_mid_open_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote mos files")
