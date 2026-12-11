"""Geom probe: Q=(H-L)/M × |r| is NOT isomorphic to QRSRC(Q×r) / CTC / ESRC.

Parkinson/ABD positive-scale ≅ Q intensity → their ×|r| siblings SKIP after QRSARC,
but QRSARC itself ≠ QRSRC(signed r) under polarity flips.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_quoted_relative_spread_abs_return_crosscorr_htf_2026_12_11"
    / "geom_non_isomorphism_probe.json"
)
EPS = 1e-12


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = np.isfinite(a) & np.isfinite(b)
    a = a[m]
    b = b[m]
    if len(a) < 4:
        return float("nan")
    a = a - a.mean()
    b = b - b.mean()
    den = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / den) if den > 0 else float("nan")


def _lag1_crosscorr(x: np.ndarray, y: np.ndarray, win: int = 24) -> np.ndarray:
    n = len(x)
    rho = np.full(n, np.nan)
    for i in range(win + 2, n):
        xs = x[i - win : i]
        ys = y[i - win : i]
        xc = xs - xs.mean()
        yc = ys - ys.mean()
        den = math.sqrt(float((xc * xc).sum() * (yc * yc).sum()))
        rho[i] = (xc * yc).sum() / den if den > 0 else np.nan
    return rho


def main() -> None:
    n = 512
    rng = np.random.default_rng(420)
    # Path A: polarity flips — |r| stable-ish, signed r flips
    mids = np.full(n, 100.0)
    level = 100.0
    for i in range(1, n):
        pol = 1.0 if ((i // 32) % 2 == 0) else -1.0
        level = max(40.0, level + pol * abs(float(rng.normal(0, 0.02))))
        mids[i] = level
    rel = 0.002 + 0.03 * (np.abs(np.diff(mids, prepend=mids[0])) / np.maximum(np.abs(mids), EPS))
    high = mids * (1.0 + 0.5 * rel)
    low = mids * (1.0 - 0.5 * rel)
    q = (high - low) / np.maximum(np.abs(mids), EPS)
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / mids[:-1]
    aabs = np.abs(ret)
    rho_arc = _lag1_crosscorr(q, aabs)
    rho_rc = _lag1_crosscorr(q, ret)
    mask = np.isfinite(rho_arc) & np.isfinite(rho_rc)
    max_div = float(np.max(np.abs(rho_arc[mask] - rho_rc[mask])))

    # Path B: flat mid + wide HL → Q large; CTC≈0
    mids_b = 100.0 + rng.normal(0, 1e-9, size=n)
    high_b = mids_b * 1.03
    low_b = mids_b * 0.97
    q_b = (high_b - low_b) / np.maximum(np.abs(mids_b), EPS)
    ctc_b = np.zeros(n)
    ctc_b[1:] = np.abs(
        np.log(np.maximum(mids_b[1:], EPS) / np.maximum(mids_b[:-1], EPS))
    )

    park = np.log(np.maximum(high, EPS) / np.maximum(low, EPS))
    # ABD = park (same kernel); positive-scale vs Q
    corr_q_park = _pearson(q, park)

    out = {
        "family": "quoted-relative-spread-abs-return-crosscorr-htf",
        "alias": "QRSARC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "intensity": "Q=(H-L)/M",
        "return_leg": "|r|",
        "path_A_polarity_flip": {
            "max_abs_rho_qrsarc_minus_qrsrc": max_div,
            "diverges_from_qrsrc": bool(max_div >= 0.08),
            "corr_rho_qrsarc_qrsrc": _pearson(rho_arc[mask], rho_rc[mask]),
        },
        "path_B_wide_HL_flat_mid": {
            "mean_q": float(np.mean(q_b)),
            "mean_ctc": float(np.mean(ctc_b[1:])),
            "q_large_ctc_near_zero": bool(
                float(np.mean(q_b)) > 0.01 and float(np.mean(ctc_b[1:])) < 1e-4
            ),
        },
        "positive_scale_siblings": {
            "corr_q_parkinson_intensity": corr_q_park,
            "note": (
                "Parkinson/ABD ×|r| expected FAMILY_SKIPPED_ISOMORPHIC after QRSARC "
                "(positive-scale ≅ Q); not a reason to skip QRSARC itself vs QRSRC×r."
            ),
        },
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    if not out["path_A_polarity_flip"]["diverges_from_qrsrc"]:
        raise SystemExit("PATH_A_FAILED_QRSRC_ISO")
    if not out["path_B_wide_HL_flat_mid"]["q_large_ctc_near_zero"]:
        raise SystemExit("PATH_B_FAILED")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": "NOT_ISOMORPHIC", "path": str(OUT), "sha256": sha}, indent=2))


if __name__ == "__main__":
    main()
