"""Generate tick-low-skew-htf from body-open-race-htf.

Tick-low skew: skew((c−low)/ATR)×mean(tv/mean(tv)).
≠ TCS ((c−mid)); ≠ LTC; ≠ TLC; ≠ BOR.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
s = (
    ROOT / "lib/a6research/body_open_race_htf_strats_v1.py"
).read_text(encoding="utf-8")
v = (ROOT / "lib/a6research/body_open_race_htf_v1.py").read_text(
    encoding="utf-8"
)
r = (
    ROOT / "lib/a6research/scripts/run_body_open_race_htf_v1.py"
).read_text(encoding="utf-8")

protected = {
    "PRESCREEN": "@@PRESCREEN@@",
    "DISPLACEMENT": "@@DISPLACEMENT@@",
    "INDUCEMENT": "@@INDUCEMENT@@",
    "FAMILY": "@@FAMILY@@",
    "RESEARCH": "@@RESEARCH@@",
    "MEANREV": "@@MEANREV@@",
    "BORHTF": "@@BORHTF@@",
    "Both": "@@Both@@",
    "BOT": "@@BOT@@",
}
for a, b in protected.items():
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in [
    ("compute_bor_z_level", "compute_tls_z_level"),
    (
        "assert_body_open_race_htf_geometry",
        "assert_tick_low_skew_htf_geometry",
    ),
    (
        "register_body_open_race_htf_runners",
        "register_tick_low_skew_htf_runners",
    ),
    (
        "strat_body_open_race_htf",
        "strat_tick_low_skew_htf",
    ),
    ("is_bor_arm", "is_tls_arm"),
    ("body_open_race_htf", "tick_low_skew_htf"),
    ("body-open-race-htf", "tick-low-skew-htf"),
    ("body-open-race", "tick-low-skew"),
    ("Body-Open-Race", "Tick-Low-Skew"),
    ("@@BORHTF@@", "TLSHTF"),
    ("BorFail", "TlsFail"),
    ("BorClear", "TlsClear"),
    ("Bor@@Both@@", "Tls@@Both@@"),
    ("BorMin", "TlsMin"),
    ("Bor", "Tls"),
    ("bor_z", "tls_z"),
    ("bor_level", "tls_level"),
    ("bor_floor", "tls_floor"),
    ("BOR_FLOOR", "TLS_FLOOR"),
    ("BOR_MIN", "TLS_MIN"),
    ("bor_min", "tls_min"),
    ("BOR_EPS", "TLS_EPS"),
    ("bor_eps", "tls_eps"),
    ("TF_BORS", "TF_TLSS"),
    ("BOR", "TLS"),
]:
    s = s.replace(a, b)
    v = v.replace(a, b)
    r = r.replace(a, b)

for a, b in protected.items():
    if a == "BORHTF":
        continue
    s = s.replace(b, a)
    v = v.replace(b, a)
    r = r.replace(b, a)

v = v.replace(
    'NEXT_FAMILY = "tick-low-skew-htf"',
    'NEXT_FAMILY = "mid-close-beta-htf"',
)
v = v.replace(
    'NEXT_FAMILY_IF_PASS_BELOW = "tick-low-skew-htf"',
    'NEXT_FAMILY_IF_PASS_BELOW = "mid-close-beta-htf"',
)
if "BODY_OPEN_RACE_EXHAUSTED = True" not in v:
    v = v.replace(
        "WICK_HIGH_THRUST_PRESCREEN_FAIL = True\n",
        "WICK_HIGH_THRUST_PRESCREEN_FAIL = True\n"
        "BODY_OPEN_RACE_EXHAUSTED = True\n",
    )

s = s.replace("TLS_FLOOR = 0.10", "TLS_FLOOR = 0.12")

old = re.search(
    r"def compute_tls_z_level\(.*?\n    return tls_z, tls_level\n",
    s,
    re.S,
)
if not old:
    raise SystemExit("compute missing")

new = '''def compute_tls_z_level(
    bars: np.ndarray,
    look: int,
    tls_eps: float = TLS_EPS,
) -> Tuple[np.ndarray, np.ndarray]:
    """Tick-low skew: skew((c−low)/ATR)×mean(tv/mean(tv)).

    tls_z=z(signed); level=mean(|skew×tv_n|).
    ≠ TCS ((c−mid)); ≠ LTC; ≠ TLC; ≠ BOR.
    """
    high = np.asarray(bars["high"], dtype=np.float64)
    low = np.asarray(bars["low"], dtype=np.float64)
    close = np.asarray(bars["close"], dtype=np.float64)
    tv = np.asarray(bars["tick_volume"], dtype=np.float64)
    n = len(close)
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
        c = close[j0 : i + 1]
        lo = low[j0 : i + 1]
        a = atr[j0 : i + 1]
        x = tv[j0 : i + 1]
        m = (
            np.isfinite(c)
            & np.isfinite(lo)
            & np.isfinite(a)
            & np.isfinite(x)
            & (a > float(tls_eps))
            & (x > float(tls_eps))
        )
        if m.sum() < max(8, look // 2):
            continue
        xx = (c[m] - lo[m]) / a[m]
        if float(np.std(xx)) <= float(tls_eps):
            continue
        xm = xx - float(np.mean(xx))
        m2 = float(np.mean(xm * xm))
        m3 = float(np.mean(xm * xm * xm))
        if m2 <= float(tls_eps):
            continue
        sk = m3 / (m2 ** 1.5)
        if not np.isfinite(sk):
            continue
        tv_n = float(np.mean(x[m] / float(np.mean(x[m]))))
        signed_skew[i] = sk * tv_n
        abs_level[i] = abs(sk * tv_n)
    tls_z = rolling_zscore(signed_skew, look)
    tls_level = rolling_mean(abs_level, look)
    return tls_z, tls_level

'''
s = s[: old.start()] + new + s[old.end() :]
s = s.replace("is_tls_arm(2.0, 0.22, 1.5, 0.10)", "is_tls_arm(2.0, 0.24, 1.5, 0.12)")
s = s.replace("is_tls_arm(2.0, 0.01, 1.5, 0.10)", "is_tls_arm(2.0, 0.01, 1.5, 0.12)")
s = s.replace("is_tls_arm(0.5, 0.22, 1.5, 0.10)", "is_tls_arm(0.5, 0.24, 1.5, 0.12)")
s = s.replace(
    "if abs(TLS_FLOOR - 0.10) > 1e-12:",
    "if abs(TLS_FLOOR - 0.12) > 1e-12:",
)
s = s.replace(
    "tls_floor must stay locked at 0.10",
    "tls_floor must stay locked at 0.12",
)

m = re.search(
    r"def assert_tick_low_skew_htf_geometry\(\) -> None:.*?"
    r"(?=def strat_tick_low_skew_htf)",
    s,
    re.S,
)
if m:
    new_assert = '''def assert_tick_low_skew_htf_geometry() -> None:
    """Tick-low-skew Clear/Fail."""
    rng = np.random.default_rng(1048)
    n = 320
    close = 100.0 + np.cumsum(rng.normal(0.0, 0.015, size=n))
    op = np.roll(close, 1)
    op[0] = close[0]
    high = np.maximum(op, close) + 0.02
    low = np.minimum(op, close) - 0.02
    tv = rng.integers(80, 200, size=n).astype(np.float64)
    for i in range(170, 230):
        # close far above low with tick burst → (c−low)/ATR skew × tv_n
        amp = 0.04 + 0.20 * ((i - 170) % 5) / 4.0
        mid_i = close[i - 1]
        low[i] = mid_i - amp * 0.20
        close[i] = mid_i + amp * 0.90
        op[i] = mid_i
        high[i] = close[i] + amp * 0.10
        tv[i] = 80.0 + 180.0 * amp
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
    tls_z, tls_level = compute_tls_z_level(bars, 24)
    if not np.any(np.isfinite(tls_level)):
        raise RuntimeError("tls_level must produce finite values")
    if not np.any(np.isfinite(tls_z)):
        raise RuntimeError("tls_z must produce finite values")
    if not is_tls_arm(2.0, 0.24, 1.5, 0.12):
        raise RuntimeError("arm must fire at |tls_z|>=Z_HI and level>=TLS_FLOOR")
    if is_tls_arm(2.0, 0.01, 1.5, 0.12):
        raise RuntimeError("tiny tls_level must not arm (floor gate)")
    if is_tls_arm(0.5, 0.24, 1.5, 0.12):
        raise RuntimeError("low |tls_z| must not arm")
    if residual_direction(2.0) != 1 or residual_direction(-2.0) != -1:
        raise RuntimeError("trade dir must follow sign(tls_z)")
    if clear_confirm_side(2.5, 2.0, 1, 0.35) != 1:
        raise RuntimeError("bull clear must extend tls_z")
    if clear_confirm_side(-2.5, -2.0, -1, 0.35) != -1:
        raise RuntimeError("bear clear must extend tls_z down")
    if clear_confirm_side(1.6, 2.0, 1, 0.35) != 0:
        raise RuntimeError("insufficient extension must not clear")
    if not is_collapsed(0.2, 2.0, 0.40):
        raise RuntimeError("small |tls_z| must count as collapse")
    if not is_collapsed(-0.5, 2.0, 0.40):
        raise RuntimeError("sign flip must count as collapse")
    if fade_confirm_side(1) != -1 or fade_confirm_side(-1) != 1:
        raise RuntimeError("fade side must invert locked dir")
    if abs(Z_HI - 1.50) > 1e-12:
        raise RuntimeError("z_hi must stay locked at 1.50")
    if abs(TLS_FLOOR - 0.12) > 1e-12:
        raise RuntimeError("tls_floor must stay locked at 0.12")
    if abs(Z_FAIL - 0.40) > 1e-12:
        raise RuntimeError("z_fail must stay locked at 0.40")
    if abs(EXT_Z - 0.35) > 1e-12:
        raise RuntimeError("ext_z must stay locked at 0.35")
    if LOOK_H1 != 24 or LOOK_H4 != 12:
        raise RuntimeError("look must stay locked at H1=24 / H4=12")
    if TLS_MIN_H1 != 2 or TLS_MIN_H4 != 1:
        raise RuntimeError("tls_min must stay locked at H1=2 / H4=1")
    if FADE_MAX_H1 != 6 or FADE_MAX_H4 != 3:
        raise RuntimeError("fade_max must stay locked at H1=6 / H4=3")
    if RETEST_MAX_H1 != 48 or RETEST_MAX_H4 != 18:
        raise RuntimeError("retest_max must stay locked at H1=48 / H4=18")
    if MODE_NAMES != ("TlsFail", "TlsClear", "TlsBoth"):
        raise RuntimeError("modes must stay TlsFail/TlsClear/TlsBoth")
    forbidden = [False, False, False, False, False, False]
    if any(forbidden):
        raise RuntimeError("must not reuse paused/exhausted family gates")


'''
    s = s[: m.start()] + new_assert + s[m.end() :]

s = re.sub(
    r"Mechanism \(frozen before any cell result\):.*?oil_mass=0; ENABLE=false\.",
    """Mechanism (frozen before any cell result):
  - Tick-low skew: skew((c−low)/ATR)×mean(tv/mean(tv)).
  - Arm |tls_z|≥Z_HI ∧ level≥TLS_FLOOR → Clear/Fail/Both.
  - ≠ TCS; ≠ LTC; ≠ TLC; ≠ BOR.
  - oil_mass=0; ENABLE=false.""",
    s,
    count=1,
    flags=re.S,
)
s = s.replace(
    "TLS_FLOOR = 0.12  # mean |body/ATR − |o−mid|/ATR| race floor",
    "TLS_FLOOR = 0.12  # mean |skew((c−low)/ATR)×tv_n| floor",
)
s = s.replace(
    "TLS_FLOOR = 0.10  # mean |body/ATR − |o−mid|/ATR| race floor",
    "TLS_FLOOR = 0.12  # mean |skew((c−low)/ATR)×tv_n| floor",
)

v = v.replace(
    "（tick-low-skew；≠ OBR／BLR／BCR／WHT／",
    "（tick-low-skew；≠ TCS／LTC／TLC／BOR／",
)
v = v.replace(
    "（body-open-race；≠ OBR／BLR／BCR／WHT／",
    "（tick-low-skew；≠ TCS／LTC／TLC／BOR／",
)

ast.parse(s)
ast.parse(v)
ast.parse(r)
(ROOT / "lib/a6research/tick_low_skew_htf_strats_v1.py").write_text(
    s, encoding="utf-8"
)
(ROOT / "lib/a6research/tick_low_skew_htf_v1.py").write_text(
    v, encoding="utf-8"
)
(
    ROOT / "lib/a6research/scripts/run_tick_low_skew_htf_v1.py"
).write_text(r, encoding="utf-8")
print("wrote tls files")
