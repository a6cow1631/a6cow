"""Geom probe: overnight σ=|ln(O_t/C_{t-1})| NOT isomorphic to OTC / CTC / HL."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_close_to_open_return_crosscorr_htf_2026_12_11"
    / "geom_non_isomorphism_probe.json"
)
EPS = 1e-12


def _pearson(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = np.isfinite(a) & np.isfinite(b)
    a, b = a[m], b[m]
    if len(a) < 4:
        return float("nan")
    a, b = a - a.mean(), b - b.mean()
    den = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / den) if den > 0 else float("nan")


def main() -> None:
    n = 512
    # Path A: overnight gap, flat open→close → CTO large, OTC≈0
    closes = np.full(n, 100.0)
    opens = np.full(n, 100.0)
    level = 100.0
    for i in range(1, n):
        gap = 2.0 if (i % 2 == 0) else -1.5
        level = max(40.0, level + gap)
        opens[i] = level
        closes[i] = level  # flat OTC
    cto = np.zeros(n)
    cto[1:] = np.abs(np.log(opens[1:] / np.maximum(closes[:-1], EPS)))
    otc = np.abs(np.log(np.maximum(closes, EPS) / np.maximum(opens, EPS)))
    ctc = np.zeros(n)
    ctc[1:] = np.abs(np.log(closes[1:] / np.maximum(closes[:-1], EPS)))

    # Path B: continuous close→open (no gap) + large OTC body → CTO≈0, OTC large
    opens_b = np.full(n, 100.0)
    closes_b = np.full(n, 100.0)
    level = 100.0
    for i in range(n):
        opens_b[i] = level
        step = 1.2 if (i % 2 == 0) else -1.2
        closes_b[i] = max(40.0, level + step)
        level = closes_b[i]
    cto_b = np.zeros(n)
    cto_b[1:] = np.abs(np.log(opens_b[1:] / np.maximum(closes_b[:-1], EPS)))
    otc_b = np.abs(np.log(closes_b / opens_b))

    # Path C: flat CTO + wide HL → Park large
    opens_c = np.full(n, 100.0)
    closes_c = np.full(n, 100.0)
    high_c = opens_c * 1.03
    low_c = opens_c * 0.97
    cto_c = np.zeros(n)
    cto_c[1:] = np.abs(np.log(opens_c[1:] / closes_c[:-1]))
    park_c = np.log(high_c / low_c)

    out = {
        "family": "close-to-open-return-crosscorr-htf",
        "alias": "CTORC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "cto_definition": "|ln(O_t/C_{t-1})|",
        "path_A_gap_flat_otc": {
            "mean_cto": float(np.mean(cto[1:])),
            "mean_otc": float(np.mean(otc[1:])),
            "mean_ctc": float(np.mean(ctc[1:])),
            "cto_large_otc_near_zero": bool(
                float(np.mean(cto[1:])) > 0.005 and float(np.mean(otc[1:])) < 1e-9
            ),
            "corr_cto_ctc": _pearson(cto[1:], ctc[1:]),
            "corr_cto_otc": _pearson(cto[1:], otc[1:]),
        },
        "path_B_continuous_large_otc": {
            "mean_cto": float(np.mean(cto_b[1:])),
            "mean_otc": float(np.mean(otc_b)),
            "cto_near_zero_otc_large": bool(
                float(np.mean(cto_b[1:])) < 1e-9 and float(np.mean(otc_b)) > 0.005
            ),
        },
        "path_C_wide_HL_flat_cto": {
            "mean_cto": float(np.mean(cto_c[1:])),
            "mean_parkinson": float(np.mean(park_c)),
            "cto_near_zero_park_large": bool(
                float(np.mean(cto_c[1:])) < 1e-9 and float(np.mean(park_c)) > 0.01
            ),
        },
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    if not out["path_A_gap_flat_otc"]["cto_large_otc_near_zero"]:
        raise SystemExit("PATH_A_FAILED")
    if not out["path_B_continuous_large_otc"]["cto_near_zero_otc_large"]:
        raise SystemExit("PATH_B_FAILED")
    if not out["path_C_wide_HL_flat_cto"]["cto_near_zero_park_large"]:
        raise SystemExit("PATH_C_FAILED")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": "NOT_ISOMORPHIC", "sha256": sha}, indent=2))


if __name__ == "__main__":
    main()
