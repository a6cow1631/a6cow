"""Geom probe: close-to-close σ × |r| is NOT isomorphic to HL/Parkinson/QRSRC/ABD/ctc×r.

CTCARC σ = |ln(C_t/C_{t-1})| (same intensity as CTCRC)
CTCARC couples σ with abs mid |r|; CTCRC couples σ with signed mid r.
Parkinson/ABD = ln(H/L); QRSRC Q = (H-L)/M — ignore consecutive closes alone.

Positive-scale isomorphism (ABD≅Parkinson) does NOT extend to CTC intensity.
Signed-r vs |r| crosscorr diverge under polarity flips → ≠ CTCRC.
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
    / "research/evidence/thick_edge_close_to_close_abs_return_crosscorr_htf_2026_12_11"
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
    rng = np.random.default_rng(419)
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
    aabs = np.abs(ret)

    rho_ctcarc = _lag1_crosscorr(ctc, aabs)
    rho_ctcrc = _lag1_crosscorr(ctc, ret)
    rho_park = _lag1_crosscorr(park, aabs)
    rho_q = _lag1_crosscorr(q, aabs)
    mask = (
        np.isfinite(rho_ctcarc)
        & np.isfinite(rho_ctcrc)
        & np.isfinite(rho_park)
        & np.isfinite(rho_q)
    )

    # Path B: wide HL, almost flat closes → Parkinson large, CTC≈0
    closes_b = 100.0 + rng.normal(0, 1e-6, size=n)
    mids_b = closes_b.copy()
    rel = rng.uniform(0.01, 0.05, size=n)
    high_b = mids_b * (1.0 + 0.5 * rel)
    low_b = mids_b * (1.0 - 0.5 * rel)
    ctc_b = np.zeros(n)
    ctc_b[1:] = np.abs(
        np.log(np.maximum(closes_b[1:], EPS) / np.maximum(closes_b[:-1], EPS))
    )
    park_b = np.log(np.maximum(high_b, EPS) / np.maximum(low_b, EPS))

    # Path C: polarity flips — |r| stable, signed r flips → CTCARC ≇ CTCRC
    closes_c = np.full(n, 100.0)
    level = 100.0
    for i in range(1, n):
        pol = 1.0 if ((i // 32) % 2 == 0) else -1.0
        level = max(40.0, level + pol * abs(float(rng.normal(0, 0.02))))
        closes_c[i] = level
    mids_c = closes_c.copy()
    ctc_c = np.zeros(n)
    ctc_c[1:] = np.abs(np.log(closes_c[1:] / closes_c[:-1]))
    ret_c = np.zeros(n)
    ret_c[1:] = (mids_c[1:] - mids_c[:-1]) / mids_c[:-1]
    aabs_c = np.abs(ret_c)
    rho_arc_c = _lag1_crosscorr(ctc_c, aabs_c)
    rho_rc_c = _lag1_crosscorr(ctc_c, ret_c)
    mask_c = np.isfinite(rho_arc_c) & np.isfinite(rho_rc_c)
    max_div_c = float(np.max(np.abs(rho_arc_c[mask_c] - rho_rc_c[mask_c])))

    out = {
        "family": "close-to-close-abs-return-crosscorr-htf",
        "alias": "CTCARC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "ctc_definition": "|ln(C_t/C_{t-1})|",
        "return_leg": "|r| = |(M_t-M_{t-1})/M_{t-1}|",
        "path_A_close_jumps_tiny_HL": {
            "corr_ctc_parkinson_intensity": _pearson(ctc[1:], park[1:]),
            "corr_ctc_qrsrc_intensity": _pearson(ctc[1:], q[1:]),
            "corr_rho_ctcarc_rho_parkinson_abs": _pearson(
                rho_ctcarc[mask], rho_park[mask]
            ),
            "corr_rho_ctcarc_rho_qrsrc_abs": _pearson(rho_ctcarc[mask], rho_q[mask]),
            "corr_rho_ctcarc_rho_ctcrc": _pearson(rho_ctcarc[mask], rho_ctcrc[mask]),
            "max_abs_rho_ctcarc_minus_park": float(
                np.max(np.abs(rho_ctcarc[mask] - rho_park[mask]))
            ),
        },
        "path_B_wide_HL_flat_closes": {
            "mean_ctc": float(np.mean(ctc_b[1:])),
            "mean_parkinson": float(np.mean(park_b)),
            "ctc_near_zero_while_park_large": bool(
                float(np.mean(ctc_b[1:])) < 1e-4 and float(np.mean(park_b)) > 0.01
            ),
        },
        "path_C_polarity_flip_signed_vs_abs": {
            "max_abs_rho_ctcarc_minus_ctcrc": max_div_c,
            "diverges_from_ctcrc": bool(max_div_c >= 0.08),
        },
        "vs_abd_parkinson_qrsrc_ctcrc": (
            "ABD≅Parkinson positive-scale isomorphism does not extend to CTC; "
            "CTC ignores H/L. CTCARC(|r|) ≠ CTCRC(signed r) under polarity flips."
        ),
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    a = out["path_A_close_jumps_tiny_HL"]
    if abs(a["corr_ctc_parkinson_intensity"]) > 0.95:
        raise SystemExit("UNEXPECTED_NEAR_ISO intensity")
    if abs(a["corr_rho_ctcarc_rho_parkinson_abs"]) > 0.95:
        raise SystemExit("UNEXPECTED_NEAR_ISO rho park")
    if not out["path_B_wide_HL_flat_closes"]["ctc_near_zero_while_park_large"]:
        raise SystemExit("PATH_B_FAILED")
    if not out["path_C_polarity_flip_signed_vs_abs"]["diverges_from_ctcrc"]:
        raise SystemExit("PATH_C_FAILED_CTCRC_ISO")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": "NOT_ISOMORPHIC", "path": str(OUT), "sha256": sha}, indent=2))


if __name__ == "__main__":
    main()
