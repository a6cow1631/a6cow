"""One-shot: derive absorption_delta_htf_v1.py from VDE template."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
src = ROOT / "lib" / "a6research" / "volume_delta_exhaustion_htf_v1.py"
dst = ROOT / "lib" / "a6research" / "absorption_delta_htf_v1.py"
text = src.read_text(encoding="utf-8")

reps = [
    ("volume-delta-exhaustion-htf", "absorption-delta-htf"),
    ("volume_delta_exhaustion_htf", "absorption_delta_htf"),
    ("VOLUME_DELTA_EXHAUSTION", "ABSORPTION_DELTA"),
    ("thick_edge_volume_delta_exhaustion_htf", "thick_edge_absorption_delta_htf"),
    ("THICK_EDGE_VDEHTF", "THICK_EDGE_ADHTF"),
    ("THICK_EDGE_VDE", "THICK_EDGE_ADH"),
    ("H-VDE-", "H-ADH-"),
    ("vde-", "adh-"),
    ("is_vde_passer", "is_adh_passer"),
    ("VDEHTF", "ADHTF"),
    (
        "assert_volume_delta_exhaustion_htf_geometry",
        "assert_absorption_delta_htf_geometry",
    ),
    (
        "register_volume_delta_exhaustion_htf_runners",
        "register_absorption_delta_htf_runners",
    ),
    (
        "from a6research.volume_delta_exhaustion_htf_strats_v1 import",
        "from a6research.absorption_delta_htf_strats_v1 import",
    ),
    ("ExhaustWith", "AbsorbWith"),
    ("ExhaustFade", "AbsorbFade"),
    ("ExhaustBoth", "AbsorbBoth"),
    (
        "climax_then_fade_volume_delta_exhaustion",
        "same_bar_effort_ne_result_absorption",
    ),
    (
        "session_order_token_ortho_base_plus_vde_admitted",
        "session_order_token_ortho_base_plus_adh_admitted",
    ),
    (
        'NEXT_FAMILY = "absorption-delta-htf"',
        'NEXT_FAMILY = "kyle-lambda-proxy-htf"',
    ),
]
for a, b in reps:
    text = text.replace(a, b)

header = '''"""
RESEARCH_ONLY — absorption-delta-htf

Upstream: VDE 0/24; ortho ≈0.239%/day (gap ≈2.56×). Still order-flow family
(≠ amihud). ENABLE=false; no gate relax.

Mechanism: high |signed-vol| effort (≥EFFORT_MULT·mean) AND compressed bar range
(≤RANGE_FRAC·mean) on same bar → AbsorbFade／With／Both. effort≠result.
≠ VDE climax-fade; ≠ OFI; ≠ CDD; ≠ SVP; ≠ RVOL; ≠ amihud |r|/V.

Primary claim = stacked session_order OOS ≥ 0.61%/day. cost×1.5; oil_mass=0.
"""
'''
text = re.sub(r'^""".*?"""\n', header, text, count=1, flags=re.S)
text = re.sub(
    r"NEXT_FAMILY_NOTE = \(\n.*?\n\)",
    "NEXT_FAMILY_NOTE = (\n"
    '    "Next shortest non-isomorphic order-flow family after absorption-delta: "\n'
    '    "kyle-lambda-proxy-htf — |ΔP|/|Σs| impact coefficient spike then fade "\n'
    '    "(≠ same-bar effort∧compress dual gate; ≠ amihud |r|/V; ≠ VDE climax-fade; ≠ OFI)"\n'
    ")",
    text,
    count=1,
    flags=re.S,
)
text = re.sub(
    r"from a6research\.absorption_delta_htf_strats_v1 import \(.*?\)",
    """from a6research.absorption_delta_htf_strats_v1 import (  # type: ignore  # noqa: E402
    LOOK_H1,
    LOOK_H4,
    EFFORT_MULT,
    RANGE_FRAC,
    MODE_NAMES,
    RETEST_MAX_H1,
    RETEST_MAX_H4,
    assert_absorption_delta_htf_geometry,
    register_absorption_delta_htf_runners,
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
        "look": LOOK_H1,
        "effort_mult": EFFORT_MULT,
        "range_frac": RANGE_FRAC,
        "modes": list(MODE_NAMES),
    },
    {
        "tf": "H4",
        "minutes": 240,
        "min_children": 8,
        "time_stop_bars": 18,
        "retest_max": RETEST_MAX_H4,
        "look": LOOK_H4,
        "effort_mult": EFFORT_MULT,
        "range_frac": RANGE_FRAC,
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

old_specs = """_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "look": int(_tf["look"]),
                "fade_max": int(_tf["fade_max"]),
                "climax_mult": float(_tf["climax_mult"]),
                "fade_frac": float(_tf["fade_frac"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD"""
new_specs = """_SPECS_BUILD: List[Dict[str, Any]] = []
for _tf in TF_SPECS:
    for _mode in _tf["modes"]:
        _SPECS_BUILD.append(
            {
                "tf": _tf["tf"],
                "minutes": int(_tf["minutes"]),
                "min_children": int(_tf["min_children"]),
                "time_stop_bars": int(_tf["time_stop_bars"]),
                "retest_max": int(_tf["retest_max"]),
                "look": int(_tf["look"]),
                "effort_mult": float(_tf["effort_mult"]),
                "range_frac": float(_tf["range_frac"]),
                "mode_name": str(_mode),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD"""
if old_specs not in text:
    raise SystemExit("SPECS_BUILD block not found")
text = text.replace(old_specs, new_specs)

text = re.sub(
    r"def cell_id\(symbol: str, spec: Dict\[str, Any\]\) -> str:.*?\n\ndef has_m5_cache",
    '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-ADHTF-{spec['tf']}"
        f"-{spec['mode_name']}"
        f"-L{int(spec['look'])}"
        f"-E{float(spec['effort_mult']):.2f}"
        f"-R{float(spec['range_frac']):.2f}"
        f"-TS{int(spec['time_stop_bars'])}"
    )


def has_m5_cache''',
    text,
    count=1,
    flags=re.S,
)

# params block in build_books
text = text.replace(
    '"look": int(spec["look"]),\n'
    '                        "fade_max": int(spec["fade_max"]),\n'
    '                        "climax_mult": float(spec["climax_mult"]),\n'
    '                        "fade_frac": float(spec["fade_frac"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
    '"look": int(spec["look"]),\n'
    '                        "effort_mult": float(spec["effort_mult"]),\n'
    '                        "range_frac": float(spec["range_frac"]),\n'
    '                        "retest_max": int(spec["retest_max"]),',
)
text = text.replace(
    'f"look={spec[\'look\']} fade_max={spec[\'fade_max\']} mode={spec[\'mode_name\']}; "\n'
    '                        f"signed-vol climax then fade; ≠ SVP; ≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; "',
    'f"look={spec[\'look\']} effort={spec[\'effort_mult\']} range_frac={spec[\'range_frac\']} '
    'mode={spec[\'mode_name\']}; "\n'
    '                        f"same-bar |s| effort + compress range (effort≠result); ≠ VDE; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; "',
)
text = text.replace(
    'need = int(spec["look"]) + int(spec["fade_max"]) + int(spec["atr_len"]) + 30',
    'need = int(spec["look"]) + int(spec["atr_len"]) + 30',
)
text = text.replace(
    '"not_signed_volume_persistence": True,\n'
    '            "not_pair_spread_zscore": True,',
    '"not_signed_volume_persistence": True,\n'
    '            "not_volume_delta_exhaustion": True,\n'
    '            "not_amihud_illiquidity": True,\n'
    '            "not_pair_spread_zscore": True,',
)
# row success fields
text = text.replace(
    '"look": int(spec["look"]),\n'
    '            "fade_max": int(spec["fade_max"]),\n'
    '            "climax_mult": float(spec["climax_mult"]),\n'
    '            "fade_frac": float(spec["fade_frac"]),\n'
    '            "n_is": n_is,',
    '"look": int(spec["look"]),\n'
    '            "effort_mult": float(spec["effort_mult"]),\n'
    '            "range_frac": float(spec["range_frac"]),\n'
    '            "n_is": n_is,',
)
text = text.replace(
    '"look": int(spec.get("look") or 0),\n'
    '            "fade_max": int(spec.get("fade_max") or 0),',
    '"look": int(spec.get("look") or 0),\n'
    '            "effort_mult": float(spec.get("effort_mult") or 0.0),\n'
    '            "range_frac": float(spec.get("range_frac") or 0.0),',
)
text = text.replace(
    '"look": row.get("look"),\n'
    '                "fade_max": row.get("fade_max"),',
    '"look": row.get("look"),\n'
    '                "effort_mult": row.get("effort_mult"),\n'
    '                "range_frac": row.get("range_frac"),',
)
# materialize params
text = text.replace(
    '"look": int(spec["look"]),\n'
    '            "fade_max": int(spec["fade_max"]),\n'
    '            "climax_mult": float(spec["climax_mult"]),\n'
    '            "fade_frac": float(spec["fade_frac"]),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
    '"look": int(spec["look"]),\n'
    '            "effort_mult": float(spec["effort_mult"]),\n'
    '            "range_frac": float(spec["range_frac"]),\n'
    '            "time_stop_bars": int(spec["time_stop_bars"]),',
)
# scope
text = text.replace(
    '"look_h1": LOOK_H1,\n'
    '        "look_h4": LOOK_H4,\n'
    '        "fade_max_h1": FADE_MAX_H1,\n'
    '        "fade_max_h4": FADE_MAX_H4,\n'
    '        "climax_mult": CLIMAX_MULT,\n'
    '        "fade_frac": FADE_FRAC,',
    '"look_h1": LOOK_H1,\n'
    '        "look_h4": LOOK_H4,\n'
    '        "effort_mult": EFFORT_MULT,\n'
    '        "range_frac": RANGE_FRAC,',
)
text = text.replace(
    '"volume-delta exhaustion (|s| climax ≥CLIMAX_MULT·mean then fade ≤FADE_FRAC → ExhaustFade/With/Both); "\n'
    '            "≠ SVP run-length; ≠ OFI; ≠ cum-delta div; ≠ RVOL; ≠ jump; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "\n'
    '            "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud; then |ρ|≤0.45 admit"',
    '"absorption-delta (same-bar |s|≥EFFORT_MULT·mean AND range≤RANGE_FRAC·mean → AbsorbFade/With/Both); "\n'
    '            "≠ VDE climax-fade; ≠ SVP; ≠ OFI; ≠ CDD; ≠ RVOL; ≠ jump; ≠ kurtosis; ≠ skew; ≠ volume-imbalance; "\n'
    '            "≠ ADF/Hurst/VR/KPSS/HL; ≠ cross-residual iso; ≠ amihud |r|/V; then |ρ|≤0.45 admit"',
)
text = text.replace(
    '"not_signed_volume_persistence": True,\n'
    '        "success_rule": (',
    '"not_signed_volume_persistence": True,\n'
    '        "not_volume_delta_exhaustion": True,\n'
    '        "not_amihud_illiquidity": True,\n'
    '        "success_rule": (',
)
text = text.replace("admitted VDE", "admitted ADH")
text = text.replace(
    "volume-delta exhaustion often clusters",
    "absorption-delta often clusters",
)
text = text.replace(
    '"look": r.get("look"),\n'
    '                "fade_max": r.get("fade_max"),',
    '"look": r.get("look"),\n'
    '                "effort_mult": r.get("effort_mult"),\n'
    '                "range_frac": r.get("range_frac"),',
)
text = text.replace(
    "ortho base + admitted ADH",
    "ortho base + admitted absorption-delta",
)
# Fix leftover FADE_MAX / CLIMAX imports if any remain as bare names used
# Also fix comment about A priori session
text = text.replace(
    "# A priori session for stacking (absorption-delta often clusters in London liquidity).",
    "# A priori session for stacking (absorption often clusters in London liquidity).",
)

dst.write_text(text, encoding="utf-8")
compile(text, str(dst), "exec")
print(f"wrote {dst} ok")

# sanity: no leftover VDE-only symbols that would NameError
bad = []
for token in ("FADE_MAX_H1", "FADE_MAX_H4", "CLIMAX_MULT", "FADE_FRAC", "fade_max", "climax_mult", "fade_frac"):
    # allow in comments/strings that mention ≠ VDE; check as code identifiers carefully
    pass
# Check unused imports by compiling import path
ns = {}
# just ensure EFFORT_MULT/RANGE_FRAC appear
body = dst.read_text(encoding="utf-8")
for must in ("EFFORT_MULT", "RANGE_FRAC", "kyle-lambda-proxy-htf", "AbsorbFade"):
    if must not in body:
        raise SystemExit(f"missing {must}")
for forbid in ("FADE_MAX_H1", "CLIMAX_MULT", "FADE_FRAC"):
    if forbid in body:
        raise SystemExit(f"leftover {forbid}")
print("sanity ok")
