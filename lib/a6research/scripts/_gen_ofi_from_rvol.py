"""One-shot: derive order_flow_imbalance_htf_v1.py from relative-volume template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "relative_volume_thrust_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "order_flow_imbalance_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("relative-volume-thrust-htf", "order-flow-imbalance-htf"),
    ("relative_volume_thrust_htf", "order_flow_imbalance_htf"),
    ("RELATIVE_VOLUME_THRUST", "ORDER_FLOW_IMBALANCE"),
    ("thick_edge_relative_volume_thrust_htf", "thick_edge_order_flow_imbalance_htf"),
    ("THICK_EDGE_RVOLHTF", "THICK_EDGE_OFIHTF"),
    ("THICK_EDGE_RVOL", "THICK_EDGE_OFI"),
    ("H-RVOL-", "H-OFI-"),
    ("rvol-", "ofi-"),
    ("is_rvol_passer", "is_ofi_passer"),
    ("RVOLHTF", "OFIHTF"),
    (
        "assert_relative_volume_thrust_htf_geometry",
        "assert_order_flow_imbalance_htf_geometry",
    ),
    (
        "register_relative_volume_thrust_htf_runners",
        "register_order_flow_imbalance_htf_runners",
    ),
    (
        "from a6research.relative_volume_thrust_htf_strats_v1 import",
        "from a6research.order_flow_imbalance_htf_strats_v1 import",
    ),
    ("vol_look", "ofi_look"),
    ("rvol_hi", "ofi_hi"),
    ("RVOL_HI", "OFI_HI"),
    ("ThrustWith", "OfiWith"),
    ("ThrustFade", "OfiFade"),
    ("ThrustBoth", "OfiBoth"),
    (
        "fade_or_with_relative_volume_thrust",
        "fade_or_with_order_flow_imbalance",
    ),
    (
        "session_order_token_ortho_base_plus_rvol_admitted",
        "session_order_token_ortho_base_plus_ofi_admitted",
    ),
    (
        'NEXT_FAMILY = "amihud-illiquidity-thrust-htf"',
        'NEXT_FAMILY = "cum-delta-divergence-htf"',
    ),
]

for a, b in reps:
    text = text.replace(a, b)

# Undo accidental Rv→Of outside cell_id if any broad damage — restore common words
# "Of" replacement of "Rv" is too aggressive. Fix cell_id manually below.

header = '''"""
RESEARCH_ONLY — order-flow-imbalance-htf

Upstream: relative-volume-thrust-htf PASS_BELOW (solo≈0.048%/day; claimable stack≈0.239%/day;
gap ≈2.56× to 0.61%). CROSS_RESIDUAL_ISO_PAUSE honored; MEANREV_STAT_PAUSE honored;
HIGHER_MOMENT_JUMP_PAUSE honored (≠ skew / kurtosis / jump-intensity / signed-jump micro-variants);
≠ relative-volume-thrust; ≠ volume-imbalance body-gap; no paused-family reopen; no fake leverage;
no gate relax; ENABLE=false.

Mechanism (≠ RVOL unsigned intensity; ≠ volume-imbalance body-gap; ≠ jump intensity;
≠ signed jump asym; ≠ kurtosis; ≠ skew; ≠ cross-residual iso; ≠ paused meanrev-stat /
calendar / bar / session-range / opening-gap / MP / BAR_OHLC / CALENDAR_OPEN_LIQ;
≠ ultrashort; ≠ amihud):
  Screen single-book rolling ORDER-FLOW IMBALANCE
  (CLV signed-volume OFI=Σs/ΣV; |OFI|≥OFI_HI → OfiWith/Fade/Both) under
  IS-stable gates (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50).
  Then admit passers with |ρ|≤CORR_MAX vs ortho session_order daily R and restack
  session_order (base = sleeve-stack 9 + ortho-admitted FVG + pair-spread).

Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.
cost×1.5; oil_mass=0; ENABLE=false.
"""
'''
text = re.sub(r'^""".*?"""\n', header, text, count=1, flags=re.S)

text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n.*?\n\)",
    "NEXT_FAMILY_NOTE = (\n"
    '    "Next shortest non-isomorphic order-flow family after order-flow-imbalance: "\n'
    '    "cum-delta-divergence-htf — price vs cumulative CLV-signed-volume divergence "\n'
    '    "(≠ OFI level extreme alone; ≠ relative-volume RVOL; ≠ volume-imbalance body-gap; "\n'
    '    "≠ jump intensity; ≠ signed jump; ≠ kurtosis; ≠ skew; ≠ ADF/Hurst/VR/KPSS; "\n'
    '    "≠ cross-residual iso; ≠ paused; ≠ amihud; ≠ fake leverage; ≠ gate relax)"\n'
    ")",
    text,
    count=1,
    flags=re.S,
)

# Fix imports: drop MIN_BODY_ATR; keep OFI_HI
text = text.replace(
    """from a6research.order_flow_imbalance_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    OFI_HI,
    MIN_BODY_ATR,
    assert_order_flow_imbalance_htf_geometry,
    register_order_flow_imbalance_htf_runners,
)""",
    """from a6research.order_flow_imbalance_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    OFI_HI,
    assert_order_flow_imbalance_htf_geometry,
    register_order_flow_imbalance_htf_runners,
)""",
)

# Fix TF_SPECS: remove min_body_atr; use ofi_look/ofi_hi only
old_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "ofi_look": LOOK_H1,
        "ofi_hi": OFI_HI,
        "min_body_atr": MIN_BODY_ATR,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "ofi_look": LOOK_H4,
        "ofi_hi": OFI_HI,
        "min_body_atr": MIN_BODY_ATR,
        "modes": list(MODE_NAMES),
    },
]"""
new_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "ofi_look": LOOK_H1,
        "ofi_hi": OFI_HI,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "ofi_look": LOOK_H4,
        "ofi_hi": OFI_HI,
        "modes": list(MODE_NAMES),
    },
]"""
if old_tf not in text:
    # maybe MIN_BODY_ATR already became OFI_HI via earlier replace in some paths
    old_tf2 = old_tf.replace("MIN_BODY_ATR", "OFI_HI").replace(
        '"min_body_atr": OFI_HI,', '"ofi_hi": OFI_HI,  # dup placeholder'
    )
    # Just rewrite via regex
    text = re.sub(
        r"TF_SPECS: List\[Dict\[str, Any\]\] = \[.*?\n\]",
        new_tf,
        text,
        count=1,
        flags=re.S,
    )
else:
    text = text.replace(old_tf, new_tf)

# Fix SPECS_BUILD append
old_build = """        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "ofi_look": int(_tf["ofi_look"]),
                "ofi_hi": float(_tf["ofi_hi"]),
                "min_body_atr": float(_tf["min_body_atr"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )"""
new_build = """        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "ofi_look": int(_tf["ofi_look"]),
                "ofi_hi": float(_tf["ofi_hi"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )"""
if old_build in text:
    text = text.replace(old_build, new_build)
else:
    text = re.sub(
        r'"ofi_look": int\(_tf\["ofi_look"\]\),\n'
        r'\s*"ofi_hi": float\(_tf\["ofi_hi"\]\),\n'
        r'\s*"min_body_atr": float\(_tf\["min_body_atr"\]\),',
        '"ofi_look": int(_tf["ofi_look"]),\n'
        '                "ofi_hi": float(_tf["ofi_hi"]),',
        text,
        count=1,
    )
    # if min_body became ofi_hi dup:
    text = re.sub(
        r'"ofi_look": int\(_tf\["ofi_look"\]\),\n'
        r'\s*"ofi_hi": float\(_tf\["ofi_hi"\]\),\n'
        r'\s*"ofi_hi": float\(_tf\["ofi_hi"\]\),',
        '"ofi_look": int(_tf["ofi_look"]),\n'
        '                "ofi_hi": float(_tf["ofi_hi"]),',
        text,
        count=1,
    )

# cell_id
text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?return \(.*?\)",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    hi = str(spec["ofi_hi"]).replace(".", "p")
    return (
        f"{symbol}-OFIHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['ofi_look'])}"
        f"-Of{hi}"
        f"-TS{int(spec['time_stop_bars'])}"
    )''',
    text,
    count=1,
    flags=re.S,
)

# build_books params / hypothesis
text = text.replace(
    '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "ofi_look": int(spec["ofi_look"]),
                        "ofi_hi": float(spec["ofi_hi"]),
                        "min_body_atr": float(spec["min_body_atr"]),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} order-flow-imbalance-htf "
                        f"look={spec['ofi_look']} ofi_hi={spec['ofi_hi']} "
                        f"mode={spec['mode_name']}; "
                        f"relative volume thrust RVOL=V/mean(V_prior); ≠ jump intensity; ≠ signed jump; "
                        f"≠ kurtosis; ≠ skew; ≠ volume-imbalance body-gap; ≠ ADF/Hurst/VR/KPSS/HL; "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0"
                    ),''',
    '''                    "params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "ofi_look": int(spec["ofi_look"]),
                        "ofi_hi": float(spec["ofi_hi"]),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['tf']} order-flow-imbalance-htf "
                        f"look={spec['ofi_look']} ofi_hi={spec['ofi_hi']} "
                        f"mode={spec['mode_name']}; "
                        f"CLV signed-volume OFI=Σs/ΣV; ≠ RVOL; ≠ jump intensity; ≠ signed jump; "
                        f"≠ kurtosis; ≠ skew; ≠ volume-imbalance body-gap; ≠ ADF/Hurst/VR/KPSS/HL; "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0"
                    ),''',
)

# also handle if min_body already renamed to ofi_hi in params
text = re.sub(
    r'"ofi_look": int\(spec\["ofi_look"\]\),\n'
    r'\s*"ofi_hi": float\(spec\["ofi_hi"\]\),\n'
    r'\s*"min_body_atr": float\(spec\["min_body_atr"\]\),',
    '"ofi_look": int(spec["ofi_look"]),\n'
    '                        "ofi_hi": float(spec["ofi_hi"]),',
    text,
)
text = re.sub(
    r'"ofi_look": int\(spec\["ofi_look"\]\),\n'
    r'\s*"ofi_hi": float\(spec\["ofi_hi"\]\),\n'
    r'\s*"ofi_hi": float\(spec\["ofi_hi"\]\),',
    '"ofi_look": int(spec["ofi_look"]),\n'
    '                        "ofi_hi": float(spec["ofi_hi"]),',
    text,
)
text = text.replace(
    "relative volume thrust RVOL=V/mean(V_prior);",
    "CLV signed-volume OFI=Σs/ΣV;",
)
text = text.replace(
    "relative volume thrust (RVOL=V/mean(V_prior)≥2.0; |body|≥0.05·ATR → OfiWith/Fade/Both); "
    "≠ jump intensity; ≠ signed jump asym; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "
    "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit",
    "order-flow imbalance (CLV signed-vol OFI=Σs/ΣV; |OFI|≥0.40 → OfiWith/Fade/Both); "
    "≠ RVOL; ≠ jump intensity; ≠ signed jump asym; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "
    "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; then |ρ|≤0.45 admit",
)
text = text.replace(
    "stacked session_order OOS day-rate (ortho base + admitted RVOL) ≥ 0.61%/day",
    "stacked session_order OOS day-rate (ortho base + admitted OFI) ≥ 0.61%/day",
)
text = text.replace('"rvol_hi": OFI_HI,', '"ofi_hi": OFI_HI,')
text = text.replace('"min_body_atr": MIN_BODY_ATR,', "")
text = text.replace('"min_body_atr": OFI_HI,', "")
text = text.replace('"look_h1": LOOK_H1,', '"ofi_look_h1": LOOK_H1,')
text = text.replace('"look_h4": LOOK_H4,', '"ofi_look_h4": LOOK_H4,')

# materialize params
text = text.replace(
    '''            "mode_name": str(spec["mode_name"]),
            "ofi_look": int(spec["ofi_look"]),
            "ofi_hi": float(spec["ofi_hi"]),
            "min_body_atr": float(spec.get("min_body_atr") or MIN_BODY_ATR),
            "time_stop_bars": int(spec["time_stop_bars"]),''',
    '''            "mode_name": str(spec["mode_name"]),
            "ofi_look": int(spec["ofi_look"]),
            "ofi_hi": float(spec["ofi_hi"]),
            "time_stop_bars": int(spec["time_stop_bars"]),''',
)
text = re.sub(
    r'"ofi_hi": float\(spec\["ofi_hi"\]\),\n'
    r'\s*"min_body_atr": float\(spec\.get\("min_body_atr"\) or MIN_BODY_ATR\),',
    '"ofi_hi": float(spec["ofi_hi"]),',
    text,
)
text = re.sub(
    r'"ofi_hi": float\(spec\["ofi_hi"\]\),\n'
    r'\s*"ofi_hi": float\(spec\.get\("ofi_hi"\) or OFI_HI\),',
    '"ofi_hi": float(spec["ofi_hi"]),',
    text,
)

# evidence flags
text = text.replace(
    '"not_volume_imbalance_body_gap": True,',
    '"not_volume_imbalance_body_gap": True,\n'
    '            "not_relative_volume_thrust": True,',
)
text = text.replace(
    "volume thrust often clusters in London liquidity",
    "order-flow imbalance often clusters in London liquidity",
)
text = text.replace(
    'need = int(spec["ofi_look"]) + int(spec["atr_len"]) + 30',
    'need = int(spec["ofi_look"]) + int(spec["atr_len"]) + 30',
)
# row fields
text = text.replace('"ofi_look": int(spec.get("ofi_look") or 0),', '"ofi_look": int(spec.get("ofi_look") or 0),')
# distance strings may still say relative-volume after family rename of FAMILY const only
# FAMILY already order-flow-imbalance-htf via first replace

# Fix aggressive Rv→Of damage
# Check for broken words
for bad, good in [
    ("Ofiew", "Review"),  # unlikely
]:
    text = text.replace(bad, good)

# scope keys that may still reference rvol_hi as ofi after replace already done
text = text.replace('"ofi_hi": OFI_HI,\n        "ofi_hi": OFI_HI,', '"ofi_hi": OFI_HI,')

# Remove any leftover MIN_BODY_ATR references
text = text.replace("MIN_BODY_ATR", "OFI_HI")

dst.write_text(text, encoding="utf-8")
print(f"wrote {dst} bytes={dst.stat().st_size}")

# syntax check
compile(text, str(dst), "exec")
print("syntax ok")
