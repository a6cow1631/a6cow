"""Geom probe: open-to-close σ=|ln(C/O)| is NOT isomorphic to CTC / HL / Park / QRSARC."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_open_to_close_return_crosscorr_htf_2026_12_11"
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
    rng = np.random.default_rng(423)
    # Path A: overnight gap, flat open→close → CTC large, OTC≈0
    closes = np.full(n, 100.0)
    opens = np.full(n, 100.0)
    level = 100.0
    for i in range(1, n):
        # Large overnight gap, then flat open→close within bar
        gap = 2.0 if (i % 2 == 0) else -1.5
        level = max(40.0, level + gap)
        opens[i] = level
        closes[i] = level  # flat OTC
    otc = np.abs(np.log(np.maximum(closes, EPS) / np.maximum(opens, EPS)))
    ctc = np.zeros(n)
    ctc[1:] = np.abs(np.log(closes[1:] / np.maximum(closes[:-1], EPS)))

    # Path B: flat open→close + wide HL → OTC≈0, Parkinson/Q large
    opens_b = np.full(n, 100.0)
    closes_b = np.full(n, 100.0)
    high_b = opens_b * 1.03
    low_b = opens_b * 0.97
    otc_b = np.abs(np.log(np.maximum(closes_b, EPS) / np.maximum(opens_b, EPS)))
    park_b = np.log(np.maximum(high_b, EPS) / np.maximum(low_b, EPS))
    q_b = (high_b - low_b) / np.maximum(0.5 * (high_b + low_b), EPS)

    out = {
        "family": "open-to-close-return-crosscorr-htf",
        "alias": "OTCRC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "otc_definition": "|ln(C_t/O_t)|",
        "path_A_gap_flat_otc": {
            "mean_otc": float(np.mean(otc[1:])),
            "mean_ctc": float(np.mean(ctc[1:])),
            "ctc_large_otc_near_zero": bool(
                float(np.mean(otc[1:])) < 1e-9 and float(np.mean(ctc[1:])) > 0.005
            ),
            "corr_otc_ctc": _pearson(otc[1:], ctc[1:]),
        },
        "path_B_wide_HL_flat_otc": {
            "mean_otc": float(np.mean(otc_b)),
            "mean_parkinson": float(np.mean(park_b)),
            "mean_q": float(np.mean(q_b)),
            "otc_near_zero_park_large": bool(
                float(np.mean(otc_b)) < 1e-9 and float(np.mean(park_b)) > 0.01
            ),
        },
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    if not out["path_A_gap_flat_otc"]["ctc_large_otc_near_zero"]:
        raise SystemExit("PATH_A_FAILED")
    if not out["path_B_wide_HL_flat_otc"]["otc_near_zero_park_large"]:
        raise SystemExit("PATH_B_FAILED")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": "NOT_ISOMORPHIC", "sha256": sha}, indent=2))


if __name__ == "__main__":
    main()
