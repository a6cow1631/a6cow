"""Geom probe: close-to-close σ is NOT isomorphic to HL/log-range or OHLC-vol.

CTC σ = |ln(C_t/C_{t-1})|
Parkinson/ABD = ln(H/L) (positive scale)
QRSRC Q = (H-L)/M
GK/YZ/RS/Meilijson use OHLC paths

Positive-scale isomorphism (ABD≅Parkinson) does NOT apply: CTC ignores H/L.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_close_to_close_return_crosscorr_htf_2026_12_10"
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
    rng = np.random.default_rng(417)
    # Path A: large close jumps, tiny HL → CTC large, Parkinson/QRSRC tiny
    closes = 100.0 * np.exp(np.cumsum(rng.normal(0, 0.01, size=n)))
    mids = closes.copy()
    high = mids * 1.0002
    low = mids * 0.9998
    ctc = np.zeros(n)
    ctc[1:] = np.abs(np.log(closes[1:] / closes[:-1]))
    park = np.log(np.maximum(high, EPS) / np.maximum(low, EPS))
    q = (high - low) / np.maximum(np.abs(mids), EPS)
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / mids[:-1]

    rho_ctc = _lag1_crosscorr(ctc, ret)
    rho_park = _lag1_crosscorr(park, ret)
    rho_q = _lag1_crosscorr(q, ret)
    mask = np.isfinite(rho_ctc) & np.isfinite(rho_park) & np.isfinite(rho_q)

    # Path B: wide HL, almost flat closes → Parkinson large, CTC≈0
    closes_b = 100.0 + rng.normal(0, 1e-6, size=n)
    mids_b = closes_b.copy()
    rel = rng.uniform(0.01, 0.05, size=n)
    high_b = mids_b * (1.0 + 0.5 * rel)
    low_b = mids_b * (1.0 - 0.5 * rel)
    ctc_b = np.zeros(n)
    ctc_b[1:] = np.abs(np.log(np.maximum(closes_b[1:], EPS) / np.maximum(closes_b[:-1], EPS)))
    park_b = np.log(np.maximum(high_b, EPS) / np.maximum(low_b, EPS))

    out = {
        "family": "close-to-close-return-crosscorr-htf",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "ctc_definition": "|ln(C_t/C_{t-1})|",
        "path_A_close_jumps_tiny_HL": {
            "corr_ctc_parkinson_intensity": _pearson(ctc[1:], park[1:]),
            "corr_ctc_qrsrc_intensity": _pearson(ctc[1:], q[1:]),
            "corr_rho_ctc_rho_parkinson": _pearson(rho_ctc[mask], rho_park[mask]),
            "corr_rho_ctc_rho_qrsrc": _pearson(rho_ctc[mask], rho_q[mask]),
            "max_abs_rho_ctc_minus_park": float(
                np.max(np.abs(rho_ctc[mask] - rho_park[mask]))
            ),
        },
        "path_B_wide_HL_flat_closes": {
            "mean_ctc": float(np.mean(ctc_b[1:])),
            "mean_parkinson": float(np.mean(park_b)),
            "ctc_near_zero_while_park_large": bool(
                float(np.mean(ctc_b[1:])) < 1e-4 and float(np.mean(park_b)) > 0.01
            ),
        },
        "vs_abd_parkinson_qrsrc": (
            "ABD≅Parkinson positive-scale isomorphism does not extend to CTC; "
            "CTC ignores H/L and uses only consecutive closes."
        ),
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    # Require clear non-isomorphism
    a = out["path_A_close_jumps_tiny_HL"]
    if abs(a["corr_ctc_parkinson_intensity"]) > 0.95:
        raise SystemExit("UNEXPECTED_NEAR_ISO intensity")
    if abs(a["corr_rho_ctc_rho_parkinson"]) > 0.95:
        raise SystemExit("UNEXPECTED_NEAR_ISO rho")
    if not out["path_B_wide_HL_flat_closes"]["ctc_near_zero_while_park_large"]:
        raise SystemExit("PATH_B_FAILED")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    import hashlib

    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": "NOT_ISOMORPHIC", "path": str(OUT), "sha256": sha}, indent=2))


if __name__ == "__main__":
    main()
