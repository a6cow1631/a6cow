"""Generate Wave38 K slow-trend runner from Wave37 G pullback template."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "wave37_pullback_trend_v1.py"
DST = ROOT / "wave38_slow_trend_w1_v1.py"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    pairs = [
        (
            '"""\nRESEARCH_ONLY — Wave37 Family G pullback-trend (HTF trend + LTF MA/ATR pullback) true-bar scan.\n\n'
            "Upstream: D/E/F FAMILY_EXHAUSTED; geometric-gap-update-def; Wave37 lifts pause (AC-137).\n\n"
            "Question: can HTF trend + LTF pullback-to-MA/ATR-band reclaim mint IS-stable\n"
            "lines and lift the de-oil fold floor above ~19k?\n\n"
            "Family G: pullback-trend. Oil mass = 0. No oil tilt / scale micro-search.\n"
            "ENABLE=false. AllowSend=false. Production Portfolio MDD 8% untouched.\n"
            "Expectation ≠ guarantee. success_claim only if IS-stable ∧ joint stress ∧ seal.\n"
            "No post-hoc grid expand on D/E/F or E1–E3.\n"
            '"""',
            '"""\nRESEARCH_ONLY — Wave38 Family K slow-trend-w1 (W1 Donchian + D1 MA pullback) true-bar scan.\n\n'
            "Upstream: G/H/I FAMILY_EXHAUSTED; geometric-gap-update-ghi; Wave38 pivot (AC-138).\n\n"
            "Question: can slow W1 Donchian / D1 MA-pullback (≠ E1 H4/D1 Donchian grid)\n"
            "mint IS-stable lines and lift the de-oil fold floor above ~19k?\n\n"
            "Family K: slow-trend-w1. Oil mass = 0. No oil tilt / scale micro-search.\n"
            "ENABLE=false. AllowSend=false. Production Portfolio MDD 8% untouched.\n"
            "Expectation ≠ guarantee. success_claim only if IS-stable ∧ joint stress ∧ seal.\n"
            "No post-hoc grid expand on G/H/I or E1 Donchian same cells.\n"
            '"""',
        ),
        ("RNG_SEED = 20261209_3737", "RNG_SEED = 20261209_3839"),
        (
            'OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave37_pullback_trend_2026_12_09"',
            'OUT_DIR = REPO_ROOT / "research" / "evidence" / "wave38_slow_trend_w1_2026_12_09"',
        ),
        (
            "from a6research.wave37_pullback_trend_strats_v1 import (  # type: ignore  # noqa: E402\n"
            "    assert_pullback_trend_geometry,\n"
            "    register_wave37_pullback_runners,\n"
            ")",
            "from a6research.wave38_slow_trend_strats_v1 import (  # type: ignore  # noqa: E402\n"
            "    assert_slow_trend_geometry,\n"
            "    register_wave38_slow_trend_runners,\n"
            ")",
        ),
    ]
    for a, b in pairs:
        if a not in text:
            raise SystemExit(f"missing pair head:\n{a[:120]}")
        text = text.replace(a, b, 1)

    # Specs block replacement — find between ATR_LEN and SPECS assignment end
    old_specs_start = text.index("# Locked constants (NOT searched).")
    old_specs_end = text.index("\ndef _rr_tag(rr: float) -> str:")
    new_specs = '''# Locked constants (NOT searched). Distinct from E1 H4/D1 Donchian N∈{20,55,100}.
ATR_LEN = 14
STOP_ATR_MULT = 2.0
RR = 2.0

# W1 Donchian: N in weeks ∈ {8,13,20,26}; D1 MA pullback: MA∈{50,100,200} × pb∈{0.5,1.0}
_SPECS_BUILD: List[Dict[str, Any]] = []
for _n in (8, 13, 20, 26):
    _SPECS_BUILD.append(
        {
            "variant": "w1_donchian",
            "runner": "w1_donchian",
            "tf": "W1",
            "minutes": 10080,
            "min_children": 100,
            "donchian_n": int(_n),
            "ma_len": None,
            "pb_atr": None,
            "atr_len": ATR_LEN,
            "time_stop_bars": max(int(_n), 8),
            "rr": RR,
        }
    )
for _ma in (50, 100, 200):
    for _pb in (0.5, 1.0):
        _SPECS_BUILD.append(
            {
                "variant": "d1_ma_pullback",
                "runner": "d1_ma_pullback",
                "tf": "D1",
                "minutes": 1440,
                "min_children": 48,
                "donchian_n": None,
                "ma_len": int(_ma),
                "pb_atr": float(_pb),
                "atr_len": ATR_LEN,
                "time_stop_bars": max(int(_ma) // 4, 10),
                "rr": RR,
            }
        )
SPECS: List[Dict[str, Any]] = _SPECS_BUILD

'''
    text = text[:old_specs_start] + new_specs + text[old_specs_end:]

    # cell_id
    old_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    return (
        f"{symbol}-PBTR-{spec['htf']}to{spec['tf']}"
        f"-MA{int(spec['ma_len'])}-PB{_pb_tag(float(spec['pb_atr']))}"
        f"-RR{_rr_tag(float(spec['rr']))}"
    )'''
    new_cell = '''def cell_id(symbol: str, spec: Dict[str, Any]) -> str:
    if spec["variant"] == "w1_donchian":
        return (
            f"{symbol}-SLOW-W1-DON-N{int(spec['donchian_n'])}"
            f"-TS{int(spec['time_stop_bars'])}-RR{_rr_tag(float(spec['rr']))}"
        )
    return (
        f"{symbol}-SLOW-D1-MAPB-MA{int(spec['ma_len'])}"
        f"-PB{_pb_tag(float(spec['pb_atr']))}"
        f"-TS{int(spec['time_stop_bars'])}-RR{_rr_tag(float(spec['rr']))}"
    )'''
    if old_cell not in text:
        raise SystemExit("cell_id block missing")
    text = text.replace(old_cell, new_cell, 1)

    # build_books params
    old_build = '''                    "family": "pullback-trend",
                    "runner": "pullback_trend",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "ma_len": int(spec["ma_len"]),
                        "htf_sma": int(spec["htf_sma"]),
                        "pb_atr": float(spec["pb_atr"]),
                        "htf_minutes": int(spec["htf_minutes"]),
                        "htf_min_children": int(spec["htf_min_children"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "atr_len": int(spec["atr_len"]),
                        "stop_atr_mult": STOP_ATR_MULT,
                        "side_mode": "both",
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{symbol} {spec['htf']} SMA({spec['htf_sma']}) trend + "
                        f"{spec['tf']} pullback MA({spec['ma_len']})±{spec['pb_atr']}ATR reclaim; "
                        "IS-stable gate; oil_mass=0"
                    ),'''
    new_build = '''                    "family": "slow-trend-w1",
                    "runner": spec["runner"],
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": (
                        {
                            "donchian_n": int(spec["donchian_n"]),
                            "time_stop_bars": int(spec["time_stop_bars"]),
                            "rr_overlay": float(spec["rr"]),
                            "atr_len": int(spec["atr_len"]),
                            "stop_atr_mult": STOP_ATR_MULT,
                            "side_mode": "both",
                            "stop_distance_price": None,
                            "take_distance_price": None,
                        }
                        if spec["variant"] == "w1_donchian"
                        else {
                            "ma_len": int(spec["ma_len"]),
                            "pb_atr": float(spec["pb_atr"]),
                            "time_stop_bars": int(spec["time_stop_bars"]),
                            "rr_overlay": float(spec["rr"]),
                            "atr_len": int(spec["atr_len"]),
                            "stop_atr_mult": STOP_ATR_MULT,
                            "side_mode": "both",
                            "stop_distance_price": None,
                            "take_distance_price": None,
                        }
                    ),
                    "hypothesis": (
                        f"{symbol} W1 Donchian N={spec['donchian_n']}; IS-stable; oil_mass=0"
                        if spec["variant"] == "w1_donchian"
                        else (
                            f"{symbol} D1 MA({spec['ma_len']}) pullback±{spec['pb_atr']}ATR; "
                            "≠E1 Donchian; IS-stable; oil_mass=0"
                        )
                    ),'''
    if old_build not in text:
        raise SystemExit("build_books block missing")
    text = text.replace(old_build, new_build, 1)

    # oil leak message
    text = text.replace(
        "oil symbol leaked into Wave37 G scan list",
        "oil symbol leaked into Wave38 K scan list",
    )

    # run_book need / evidence fields
    text = text.replace(
        "need = max(int(spec[\"ma_len\"]), int(spec[\"atr_len\"]), int(spec[\"htf_sma\"]) * 2) + 40",
        "need = max(int(spec.get(\"donchian_n\") or 0), int(spec.get(\"ma_len\") or 0), int(spec[\"atr_len\"])) + 40",
    )
    text = text.replace('"htf": spec["htf"],\n', "")
    text = text.replace(
        '"kind": "COARSE_WF_PULLBACK_TREND_IS_STABLE_GATE_NOT_SEALED"',
        '"kind": "COARSE_WF_SLOW_TREND_W1_IS_STABLE_GATE_NOT_SEALED"',
    )
    text = text.replace('"wave": 37', '"wave": 38')
    text = text.replace('"experiment": "G_pullback_trend"', '"experiment": "K_slow_trend_w1"')
    text = text.replace(
        '"source": "wave37_pullback_trend_resample_wf"',
        '"source": "wave38_slow_trend_w1_resample_wf"',
    )
    text = text.replace('"ma_len": int(spec["ma_len"]),\n            "pb_atr": float(spec["pb_atr"]),\n            "htf_label": spec["htf"],',
                        '"variant": spec["variant"],\n            "tf_label": spec["tf"],')
    # simpler targeted replacements for summary machinery
    repls = [
        ('"family": "pullback-trend"', '"family": "slow-trend-w1"'),
        ('"runner": "pullback_trend"', '"runner": "slow_trend_w1"'),
        ("pullback_trend_passers_eq", "slow_trend_w1_passers_eq"),
        ("stable3_plus_pullback_trend_eq", "stable3_plus_slow_trend_w1_eq"),
        ("stable3_plus_pullback_trend_iscap_daily", "stable3_plus_slow_trend_w1_iscap_daily"),
        ("IS-capped pullback-trend passers only", "IS-capped slow-trend-w1 passers only"),
        ("Wave33 stable3 IS-cap plus pullback-trend passers; oil mass 0",
         "Wave33 stable3 IS-cap plus slow-trend-w1 passers; oil mass 0"),
        ('"next": "open_H_range_meanrev_htf" if exhausted else "review_passers_before_next_family"',
         '"next": "open_L_edge_landscape_diag" if exhausted else "review_passers_before_next_family"'),
        ("forbid_post_hoc_def_e1e2e3_grid_expand", "forbid_post_hoc_ghi_e1_grid_expand"),
        ("assert_pullback_trend_geometry()", "assert_slow_trend_geometry()"),
        ('register_wave37_pullback_runners(w19, mods["wave2_coarse_bt_v1"])',
         'register_wave38_slow_trend_runners(w19, mods["wave2_coarse_bt_v1"])'),
        ("WAVE37 G pullback-trend", "WAVE38 K slow-trend-w1"),
        ("WAVE37 G fold", "WAVE38 K fold"),
        ("H-W37-G-", "H-W38-K-"),
        ('"role": "WAVE37_G_PULLBACK_TREND"', '"role": "WAVE38_K_SLOW_TREND_W1"'),
        ("wave37-g:", "wave38-k:"),
        ("G_PULLBACK_TREND_STRESS_SEAL_PASS", "K_SLOW_TREND_W1_STRESS_SEAL_PASS"),
        ("G_PULLBACK_TREND_FAMILY_EXHAUSTED_FOLD_FAIL", "K_SLOW_TREND_W1_FAMILY_EXHAUSTED_FOLD_FAIL"),
        ("G_PULLBACK_TREND_FOLD_FAIL", "K_SLOW_TREND_W1_FOLD_FAIL"),
        ("G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO", "K_SLOW_TREND_W1_FAMILY_EXHAUSTED_ZERO"),
        ("G_PULLBACK_TREND_SCAN_INCOMPLETE", "K_SLOW_TREND_W1_SCAN_INCOMPLETE"),
        ("pullback-trend 穩態新書", "slow-trend-w1 穩態新書"),
        ("WAVE37_G_PULLBACK_TREND_SUMMARY", "WAVE38_K_SLOW_TREND_W1_SUMMARY"),
        ("WAVE37-G-PULLBACK-TREND-V1", "WAVE38-K-SLOW-TREND-W1-V1"),
        ("WAVE37-G-PULLBACK-TREND-DESKTOP", "WAVE38-K-SLOW-TREND-W1-DESKTOP"),
        ("WAVE37_G_PULLBACK_TREND_CALIBRATION", "WAVE38_K_SLOW_TREND_W1_CALIBRATION"),
        ("WAVE37_G_PULLBACK_TREND_INDEX", "WAVE38_K_SLOW_TREND_W1_INDEX"),
        ("wave37_pullback_trend_summary.json", "wave38_slow_trend_w1_summary.json"),
        ("wave37_pullback_trend_handoff.json", "wave38_slow_trend_w1_handoff.json"),
        ("wave37_pullback_trend_calibration.json", "wave38_slow_trend_w1_calibration.json"),
        ("wave37_pullback_trend_index.json", "wave38_slow_trend_w1_index.json"),
        ("Wave37 Family G", "Wave38 Family K"),
        ("AC-137", "AC-138"),
        ('"d": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL"',
         '"g": "G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO"'),
        ('"e": "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_ZERO"',
         '"h": "H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO"'),
        ('"f": "F_VOL_REGIME_GATE_FAMILY_EXHAUSTED_ZERO"',
         '"i": "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO"'),
        ("docs/research-line-geometric-gap-update-def-2026-12-09.md",
         "docs/research-line-geometric-gap-update-ghi-2026-12-09.md"),
        ("if len(SPECS) != 12:\n        raise RuntimeError(f\"G locked grid must be 12 specs, got {len(SPECS)}\")",
         "if len(SPECS) != 10:\n        raise RuntimeError(f\"K locked grid must be 10 specs, got {len(SPECS)}\")"),
        ('key = f"{row.get(\'htf_label\')}-{row.get(\'timeframe\')}-MA{row.get(\'ma_len\')}-PB{row.get(\'pb_atr\')}"',
         'key = f"{row.get(\'variant\')}-{row.get(\'tf_label\')}"'),
        ("eur_bars = resample_ohlc(eur_m5, 15, 2)\n    eur_atr = float(w19.atr_median(eur_bars))\n    print(\n        f\"EURUSD M15 bars={len(eur_bars)} atr_med={eur_atr:.6g} \"",
         "eur_bars = resample_ohlc(eur_m5, 1440, 48)\n    eur_atr = float(w19.atr_median(eur_bars))\n    print(\n        f\"EURUSD D1 bars={len(eur_bars)} atr_med={eur_atr:.6g} \""),
        ("eur_atr_m15", "eur_atr_d1"),
        # upstream block in summary — soften leftover D/E/F keys
        (
            '"d": {"status": "D_MTF_CONFIRM_FAMILY_EXHAUSTED_FOLD_FAIL", "declared_n": 189, "n_pass": 2},\n'
            '            "e": {"status": "E_SESSION_ORB_HTF_FAMILY_EXHAUSTED_ZERO", "declared_n": 252, "n_pass": 0},\n'
            '            "f": {"status": "F_VOL_REGIME_GATE_FAMILY_EXHAUSTED_ZERO", "declared_n": 24, "n_pass": 0},',
            '"g": {"status": "G_PULLBACK_TREND_FAMILY_EXHAUSTED_ZERO", "declared_n": 252, "n_pass": 0},\n'
            '            "h": {"status": "H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO", "declared_n": 168, "n_pass": 0},\n'
            '            "i": {"status": "I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO", "declared_n": 6, "n_pass": 0},',
        ),
        (
            '"not_families": [\n'
            '            "mtf-confirm",\n'
            '            "session-orb-htf",\n'
            '            "vol-regime-gate",\n'
            '            "atr-band-meanrev",\n'
            '            "donchian-trend",\n'
            '            "xs-mom-fx-daily",\n'
            '            "oil-tilt",\n'
            '        ],\n'
            '        "timeframes": ["M15", "H1"],\n'
            '        "htf": ["H1", "H4"],\n'
            '        "source_bars": "cached M5 resample entry TF; completed HTF SMA bias; force_fetch=false",',
            '"not_families": [\n'
            '            "pullback-trend",\n'
            '            "donchian-trend-htf-e1",\n'
            '            "champ-sister",\n'
            '            "oil-tilt",\n'
            '        ],\n'
            '        "timeframes": ["W1", "D1"],\n'
            '        "source_bars": "cached M5 resample W1/D1; force_fetch=false; distinct from E1 Donchian grid",',
        ),
        (
            '"locked_constants_not_searched": {\n'
            '            "atr_len": ATR_LEN,\n'
            '            "stop_atr_mult": STOP_ATR_MULT,\n'
            '            "rr": RR,\n'
            '            "time_stop_bars": "equals ma_len",\n'
            '            "htf_rule": "completed HTF close vs SMA(htf_sma); no same-bucket lookahead",\n'
            '            "entry_rule": "LTF pullback into MA±pb_atr·ATR then reclaim with HTF trend",\n'
            '            "not_mtf_confirm": True,\n'
            '        },',
            '"locked_constants_not_searched": {\n'
            '            "atr_len": ATR_LEN,\n'
            '            "stop_atr_mult": STOP_ATR_MULT,\n'
            '            "rr": RR,\n'
            '            "not_e1_donchian_h4_d1_n20_55_100": True,\n'
            '            "w1_donchian_n": [8, 13, 20, 26],\n'
            '            "d1_ma_pullback": {"ma": [50, 100, 200], "pb_atr": [0.5, 1.0]},\n'
            '        },',
        ),
        (
            '"family_stop": "plan §6.1; no post-hoc ma/pb/tf/symbol add; no D/E/F or E1–E3 reopen",',
            '"family_stop": "plan §6.1; no post-hoc N/MA/pb/symbol add; no G/H/I or E1 same-grid reopen",',
        ),
        (
            '"locked_constants_not_searched": {\n'
            '            "atr_len": ATR_LEN,\n'
            '            "stop_atr_mult": STOP_ATR_MULT,\n'
            '            "rr": RR,\n'
            '            "time_stop_bars": "equals ma_len",\n'
            '        },',
            '"locked_constants_not_searched": {\n'
            '            "atr_len": ATR_LEN,\n'
            '            "stop_atr_mult": STOP_ATR_MULT,\n'
            '            "rr": RR,\n'
            '            "not_e1_donchian_same_grid": True,\n'
            '        },',
        ),
        (
            '"timeframes": ["M15", "H1"],',
            '"timeframes": ["W1", "D1"],',
        ),
        (
            '"side_mode": "both_when_htf_trend_and_pullback_reclaim",',
            '"side_mode": "both",',
        ),
        (
            '"source_bars": "cached M5 resample M15; H1 bias from completed hour buckets; force_fetch=false",',
            '"source_bars": "cached M5 resample W1/D1; force_fetch=false; ≠ E1 H4/D1 Donchian grid",',
        ),
    ]
    for a, b in repls:
        text = text.replace(a, b)

    # Fix exception-path leftover keys if any
    text = text.replace('"htf_label": spec["htf"],\n', "")
    text = text.replace(
        '"ma_len": int(spec["ma_len"]),\n            "pb_atr": float(spec["pb_atr"]),\n',
        '"variant": spec["variant"],\n            "tf_label": spec["tf"],\n',
    )

    DST.write_text(text, encoding="utf-8")
    print(f"wrote {DST} lines={len(text.splitlines())}")


if __name__ == "__main__":
    main()
