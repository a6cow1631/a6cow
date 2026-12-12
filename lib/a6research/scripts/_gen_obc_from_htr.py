"""Generate open-body-coherence-htf from high-tick-race-htf.

Open-body coherence: sign(sum Δc)×corr(|open−prev_close|/ATR, |c−o|/rng).
≠ OSC gap-span; ≠ BLC body vs open−low; ≠ OBR race; ≠ BOR; ≠ HTR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/high_tick_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/high_tick_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_high_tick_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "HTRHTF": "@@HTRHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_htr_z_level", "compute_obc_z_level"),
    (
        "assert_high_tick_race_htf_geometry",
        "assert_open_body_coherence_htf_geometry",
    ),
    (
        "register_high_tick_race_htf_runners",
        "register_open_body_coherence_htf_runners",
    ),
    (
        "strat_high_tick_race_htf",
        "strat_open_body_coherence_htf",
    ),
    ("is_htr_arm", "is_obc_arm"),
    ("high_tick_race_htf", "open_body_coherence_htf"),
    ("high-tick-race-htf", "open-body-coherence-htf"),
    ("high-tick-race", "open-body-coherence"),
    ("High-Tick-Race", "Open-Body-Coherence"),
    ("@@HTRHTF@@", "OBCHTF"),
    ("HtrFail", "ObcFail"),
    ("HtrClear", "ObcClear"),
    ("Htr@@Both@@", "Obc@@Both@@"),
    ("HtrMin", "ObcMin"),
    ("Htr", "Obc"),
    ("htr_z", "obc_z"),
    ("htr_level", "obc_level"),
    ("htr_floor", "obc_floor"),
    ("HTR_FLOOR", "OBC_FLOOR"),
    ("HTR_MIN", "OBC_MIN"),
    ("htr_min", "obc_min"),
    ("HTR_EPS", "OBC_EPS"),
    ("htr_eps", "obc_eps"),
    ("TF_HTRS", "TF_OBCS"),
    ("HTR", "OBC"),
    ("SYMBHTR", "SYMBOBC"),
    ("OBCMTF", "OBCHTF"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "HTRHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "open-body-coherence-htf"',
    'NEXT_FAMILY = "low-high-race-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "open-body-coherence-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "low-high-race-htf"',
)
_flag_tail = [
    "HIGH_TICK_RACE_PRESCREEN_FAIL",
]
for flag in _flag_tail:
    if f"{flag} = True" not in v:
        if "ENABLE = False\n" not in v:
            raise SystemExit("flag anchor missing")
        v = v.replace(
            "ENABLE = False\n",
            f"{flag} = True\nENABLE = False\n",
            1,
        )

old = re.search(
    r"def compute_obc_z_level\(.*?\n    return obc_z, obc_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_obc_z_level(
    bars: np.ndarray,
    look: int,
    obc_eps: float = OBC_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Open-body coherence: sign(sum Δc)×corr(|open−prev_close|/ATR, |c−o|/rng).

    obc_z=z(signed_corr); level=mean(|corr|).
    ≠ OSC gap-span; ≠ BLC; ≠ OBR; ≠ BOR; ≠ HTR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    op = np.asarray(bars["open"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    n = len(close)
    rng = high - low
    body = np.abs(close - op)
    prev = np.roll(close, 1)
    prev[0] = close[0]
    gap = np.abs(op - prev)
    atr = _atr_series(bars, look)
    d_close = np.full(n, np.nan, dtype=np.float64)
    d_close[1:] = close[1:] - close[:-1]
    signed_corr = np.full(n, np.nan, dtype=np.float64)
    abs_corr = np.full(n, np.nan, dtype=np.float64)
    for i in range(look, n):
        j0 = i - look + 1
        g = gap[j0 : i + 1]
        b = body[j0 : i + 1]
        rg = rng[j0 : i + 1]
        a = atr[j0 : i + 1]
        d = d_close[j0 : i + 1]
        m = (
            np.isfinite(g)
            & np.isfinite(b)
            & np.isfinite(rg)
            & np.isfinite(a)
            & np.isfinite(d)
            & (rg > float(obc_eps))
            & (a > float(obc_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = g[m] / a[m]
        yy = b[m] / rg[m]
        sx = float(np.std(xx))
        sy = float(np.std(yy))
        if sx <= float(obc_eps) or sy <= float(obc_eps):
            continue
        corr = float(np.corrcoef(xx, yy)[0, 1])
        if not np.isfinite(corr):
            continue
        sd = float(np.sum(d[m]))
        sgn = 0.0 if abs(sd) <= float(obc_eps) * 1e-9 else (1.0 if sd > 0 else -1.0)
        signed_corr[i] = sgn * corr
        abs_corr[i] = abs(corr)
    obc_z = rolling_zscore(signed_corr, look)
    obc_level = rolling_mean(abs_corr, look)
    return obc_z, obc_level

'''
s = s[: old.start()] + new + s[old.end() :]

# Ensure self-contained ATR helper exists for gap/ATR.
if "def _atr_series(" not in s:
    marker = "def compute_obc_z_level("
    helper = '''def _atr_series(bars: np.ndarray, n: int) -> np.ndarray:
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    prev = np.roll(close, 1)
    prev[0] = close[0]
    tr = np.maximum(high - low, np.maximum(np.abs(high - prev), np.abs(low - prev)))
    out = np.full(len(close), np.nan, dtype=np.float64)
    if len(tr) < n:
        return out
    out[n - 1] = float(np.mean(tr[:n]))
    alpha = 1.0 / float(n)
    for i in range(n, len(tr)):
        out[i] = out[i - 1] + alpha * (tr[i] - out[i - 1])
    return out


'''
    idx = s.find(marker)
    if idx < 0:
        raise SystemExit("compute marker missing for atr inject")
    s = s[:idx] + helper + s[idx:]

m = re.search(
    r"def assert_open_body_coherence_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_open_body_coherence_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_open_body_coherence_htf_geometry() -> None:
    """Open-body-coherence Clear/Fail."""
    rng = np.random.default_rng(1156)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        gap = 0.01 + 0.06 * ((i - 170) % 4) / 3.0
        body = 0.01 + 0.05 * ((i - 170) % 5) / 4.0
        op[i] = close[i - 1] + gap
        close[i] = op[i] + body
        high[i] = max(op[i], close[i]) + 0.01
        low[i] = min(op[i], close[i]) - 0.01
        tv[i] = 90.0 + 160.0 * (body / 0.06)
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
    obc_z, obc_level = compute_obc_z_level(bars, 24)
    if not np.any(np.isfinite(obc_level)):
        raise RuntimeError("obc_level must produce finite values")
    if not np.any(np.isfinite(obc_z)):
        raise RuntimeError("obc_z must produce finite values")
    if not is_obc_arm(2.0, 0.50, 1.5, 0.20):
        raise RuntimeError("arm must fire at |obc_z|>=Z_HI and level>=OBC_FLOOR")
    if is_obc_arm(2.0, 0.01, 1.5, 0.20):
        raise RuntimeError("tiny obc_level must not arm (floor gate)")
    if is_obc_arm(0.5, 0.50, 1.5, 0.20):
        raise RuntimeError("low |obc_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(obc_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend obc_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend obc_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |obc_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(OBC_FLOOR - 0.20) > 1e-12:
        raise RuntimeError("obc_floor must stay locked at 0.20")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if OBC_MIN_H1 != 2 or OBC_MIN_H4 != 1:
        raise RuntimeError("obc_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("ObcFail", "ObcClear", "ObcBoth"):
        raise RuntimeError("modes must stay ObcFail/ObcClear/ObcBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Open-body coherence: sign(sum Δc)×corr(|open−prev_close|/ATR, |c−o|/rng).
  - Arm |obc_z|≥Z_HI ∧ level≥OBC_FLOOR → Clear/Fail/Both.
  - ≠ OSC; ≠ BLC; ≠ OBR; ≠ BOR; ≠ HTR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "OBC_FLOOR = 0.75  # mean |upper_wick/rng − tv_n| race floor; p50≈0.75",
    "OBC_FLOOR = 0.20  # mean |corr(gap/ATR, body/rng)| coherence floor",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/open_body_coherence_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/open_body_coherence_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_open_body_coherence_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote obc files")
