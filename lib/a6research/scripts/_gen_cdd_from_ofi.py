"""One-shot: derive cum_delta_divergence_htf_v1.py from order-flow-imbalance template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "order_flow_imbalance_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "cum_delta_divergence_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("order-flow-imbalance-htf", "cum-delta-divergence-htf"),
    ("order_flow_imbalance_htf", "cum_delta_divergence_htf"),
    ("ORDER_FLOW_IMBALANCE", "CUM_DELTA_DIVERGENCE"),
    ("thick_edge_order_flow_imbalance_htf", "thick_edge_cum_delta_divergence_htf"),
    ("THICK_EDGE_OFIHTF", "THICK_EDGE_CDDHTF"),
    ("THICK_EDGE_OFI", "THICK_EDGE_CDD"),
    ("H-OFI-", "H-CDD-"),
    ("ofi-", "cdd-"),
    ("is_ofi_passer", "is_cdd_passer"),
    ("OFIHTF", "CDDHTF"),
    (
        "assert_order_flow_imbalance_htf_geometry",
        "assert_cum_delta_divergence_htf_geometry",
    ),
    (
        "register_order_flow_imbalance_htf_runners",
        "register_cum_delta_divergence_htf_runners",
    ),
    (
        "from a6research.order_flow_imbalance_htf_strats_v1 import",
        "from a6research.cum_delta_divergence_htf_strats_v1 import",
    ),
    ("ofi_look", "swing_look"),
    ("ofi_hi", "swing_look"),  # will clean duplicates
    ("OFI_HI", "SWING_H1"),  # temporary; fix TF specs
    ("LOOK_H1", "SWING_H1"),
    ("LOOK_H4", "SWING_H4"),
    ("OfiWith", "DivWith"),
    ("OfiFade", "DivFade"),
    ("OfiBoth", "DivBoth"),
    (
        "fade_or_with_order_flow_imbalance",
        "fade_or_with_cum_delta_divergence",
    ),
    (
        "session_order_token_ortho_base_plus_ofi_admitted",
        "session_order_token_ortho_base_plus_cdd_admitted",
    ),
    (
        'NEXT_FAMILY = "cum-delta-divergence-htf"',
        'NEXT_FAMILY = "signed-volume-persistence-htf"',
    ),
]

for a, b in reps:
    text = text.replace(a, b)

header = '''"""
RESEARCH_ONLY — cum-delta-divergence-htf

Upstream: order-flow-imbalance-htf 0/24 FAMILY_EXHAUSTED; ortho claimable ≈0.239%/day
(gap ≈2.56× to 0.61%). CROSS_RESIDUAL_ISO_PAUSE / MEANREV_STAT_PAUSE /
HIGHER_MOMENT_JUMP_PAUSE honored; ≠ order-flow-imbalance level OFI; ≠ relative-volume;
≠ volume-imbalance body-gap; ≠ amihud (still squeezing order-flow family); no fake leverage;
no gate relax; ENABLE=false.

Mechanism (≠ OFI |Σs/ΣV| extreme; ≠ RVOL; ≠ body-gap VI; ≠ jump/skew/kurtosis;
≠ cross-residual iso; ≠ paused; ≠ amihud):
  Screen single-book price vs cumulative CLV-signed-volume DIVERGENCE
  (price HH/LL without matching cum_delta HH/LL → DivFade/With/Both) under
  IS-stable gates. Admit |ρ|≤CORR_MAX vs ortho session_order and restack.

Primary claim = stacked session_order OOS day-rate ≥ 0.61%/day.
cost×1.5; oil_mass=0; ENABLE=false.
"""
'''
text = re.sub(r'^""".*?"""\n', header, text, count=1, flags=re.S)

text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n.*?\n\)",
    "NEXT_FAMILY_NOTE = (\n"
    '    "Next shortest non-isomorphic order-flow family after cum-delta-divergence: "\n'
    '    "signed-volume-persistence-htf — runs of same-sign CLV-signed bars ≥K then "\n'
    '    "continuation/fade (≠ price/cum-delta divergence; ≠ OFI level; ≠ RVOL; "\n'
    '    "≠ body-gap VI; ≠ amihud; ≠ jump/skew/kurtosis; ≠ paused; ≠ fake leverage)"\n'
    ")",
    text,
    count=1,
    flags=re.S,
)

# Fix imports
text = re.sub(
    r"from a6research\.cum_delta_divergence_htf_strats_v1 import \(.*?\)",
    """from a6research.cum_delta_divergence_htf_strats_v1 import (  # type: ignore  # noqa: E402
    SWING_H1,
    SWING_H4,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_cum_delta_divergence_htf_geometry,
    register_cum_delta_divergence_htf_runners,
)""",
    text,
    count=1,
    flags=re.S,
)

new_tf = """TF_SPECS: List[Dict[str, Any]] = [
    {
        "tf": "H1",
        "minutes": 60,
        "min_children": 4,
        "time_stop_bars": 48,
        "retest_max": RETEST_MAX_H1,
        "swing_look": SWING_H1,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "swing_look": SWING_H4,
        "modes": list(MODE_NAMES),
    },
]"""
text = re.sub(
    r"TF_SPECS: List\[Dict\[str, Any\]\] = \[.*?\n\]",
    new_tf,
    text,
    count=1,
    flags=re.S,
)

new_build = """        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "swing_look": int(_tf["swing_look"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )"""
text = re.sub(
    r"        _SPECS_BUILD\.append\(\n            \{.*?\n            \}\n        \)",
    new_build,
    text,
    count=1,
    flags=re.S,
)

text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?return \(.*?\)",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-CDDHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-S{int(spec['swing_look'])}"
        f"-TS{int(spec['time_stop_bars'])}"
    )''',
    text,
    count=1,
    flags=re.S,
)

# params / hypothesis cleanup
text = re.sub(
    r'"params": \{.*?"take_distance_price": None,\n                    \},',
    '''"params": {
                        "timeframe": spec["tf"],
                        "mode_name": str(spec["mode_name"]),
                        "swing_look": int(spec["swing_look"]),
                        "retest_max": int(spec["retest_max"]),
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },''',
    text,
    count=1,
    flags=re.S,
)
text = re.sub(
    r'"hypothesis": \(\n.*?oil_mass=0"\n                    \),',
    '''"hypothesis": (
                        f"{symbol} {spec['tf']} cum-delta-divergence-htf "
                        f"swing={spec['swing_look']} mode={spec['mode_name']}; "
                        f"price vs cum CLV-delta divergence; ≠ OFI level; ≠ RVOL; ≠ jump; "
                        f"≠ kurtosis; ≠ skew; ≠ volume-imbalance body-gap; ≠ ADF/Hurst/VR/KPSS/HL; "
                        f"clock hold≈{hold_h:.0f}h; oil_mass=0"
                    ),''',
    text,
    count=1,
    flags=re.S,
)

# materialize params
text = re.sub(
    r'"mode_name": str\(spec\["mode_name"\]\),\n'
    r'\s*"swing_look": int\(spec\["swing_look"\]\),\n'
    r'\s*"swing_look": float\(spec\["swing_look"\]\),',
    '"mode_name": str(spec["mode_name"]),\n'
    '            "swing_look": int(spec["swing_look"]),',
    text,
)
text = re.sub(
    r'"mode_name": str\(spec\["mode_name"\]\),\n'
    r'\s*"swing_look": int\(spec\["swing_look"\]\),\n'
    r'\s*"ofi_hi": float\(spec\["ofi_hi"\]\),',
    '"mode_name": str(spec["mode_name"]),\n'
    '            "swing_look": int(spec["swing_look"]),',
    text,
)

# scope fields
text = text.replace('"ofi_hi": SWING_H1,', "")
text = text.replace('"ofi_look_h1": SWING_H1,', '"swing_h1": SWING_H1,')
text = text.replace('"ofi_look_h4": SWING_H4,', '"swing_h4": SWING_H4,')
text = text.replace(
    "order-flow imbalance (CLV signed-vol OFI=Σs/ΣV; |OFI|≥0.40 → DivWith/Fade/Both); "
    "≠ RVOL; ≠ jump intensity; ≠ signed jump asym; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "
    "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud; then |ρ|≤0.45 admit",
    "cum-delta divergence (price HH/LL without matching cum_delta → DivFade/With/Both); "
    "≠ OFI level; ≠ RVOL; ≠ jump; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "
    "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud; then |ρ|≤0.45 admit",
)
text = text.replace(
    "stacked session_order OOS day-rate (ortho base + admitted OFI) ≥ 0.61%/day",
    "stacked session_order OOS day-rate (ortho base + admitted CDD) ≥ 0.61%/day",
)
text = text.replace(
    '"not_relative_volume_thrust": True,',
    '"not_relative_volume_thrust": True,\n'
    '            "not_order_flow_imbalance_level": True,',
)
text = text.replace(
    "order-flow imbalance often clusters in London liquidity",
    "cum-delta divergence often clusters in London liquidity",
)
text = text.replace(
    'need = int(spec["swing_look"]) + int(spec["atr_len"]) + 30',
    'need = int(spec["swing_look"]) + int(spec["atr_len"]) + 30',
)
# row may still have ofi_hi key after double replace to swing_look
text = re.sub(
    r'"swing_look": int\(spec\.get\("swing_look"\) or 0\),\n'
    r'\s*"swing_look": int\(spec\.get\("swing_look"\) or 0\),',
    '"swing_look": int(spec.get("swing_look") or 0),',
    text,
)
# evidence ofi_hi field in rows
text = text.replace(
    '"swing_look": int(spec["swing_look"]),\n'
    '            "swing_look": float(spec["swing_look"]),',
    '"swing_look": int(spec["swing_look"]),',
)

# Fix sleeve prefix cdd- already from ofi-
# Fix Of token in cell if any leftover
text = text.replace("f\"-Of{hi}\"", "")

# Remove leftover SWING_H1 used as ofi_hi constant wrongly in imports of OFI_HI→SWING_H1
# Clean scope not_relative and not_order_flow flags at top scope
text = text.replace(
    '"not_relative_volume_thrust": True,\n'
    '        "meanrev_stat_pause_honored"',
    '"not_relative_volume_thrust": True,\n'
    '        "not_order_flow_imbalance_level": True,\n'
    '        "meanrev_stat_pause_honored"',
)

dst.write_text(text, encoding="utf-8")
try:
    compile(text, str(dst), "exec")
    print(f"wrote {dst} ok")
except SyntaxError as e:
    print(f"wrote {dst} SYNTAX {e}")
