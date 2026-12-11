"""Geom probe: ABD log-range ≅ Parkinson ≅ QRSRC → SKIP screen.

Alizadeh–Brandt–Diebold (2002) intensity = ln(H/L).
Parkinson sigma = ln(H/L) / sqrt(4 ln 2)  (positive scale of ABD).
QRSRC Q = (H-L)/M.

Positive scale leaves Pearson crosscorr(sigma, r) unchanged → ABD ≡ Parkinson
for climax→fade lattices; FX-like ranges also make ABD ≅ QRSRC.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_alizadeh_brandt_diebold_return_crosscorr_htf_2026_12_10"
    / "geom_isomorphism_probe.json"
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


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    ra = a.argsort().argsort().astype(np.float64)
    rb = b.argsort().argsort().astype(np.float64)
    return _pearson(ra, rb)


def _series(hi: np.ndarray, lo: np.ndarray, mid: np.ndarray):
    abd = np.log(np.maximum(hi, EPS) / np.maximum(lo, EPS))
    park = abd / math.sqrt(4.0 * math.log(2.0))
    q = (hi - lo) / np.maximum(np.abs(mid), EPS)
    return abd, park, q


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
    rng = np.random.default_rng(416)
    mids = 100.0 * np.exp(np.cumsum(rng.normal(0, 0.0008, size=n)))
    rel = rng.uniform(0.00005, 0.004, size=n)
    high = mids * (1.0 + 0.5 * rel)
    low = mids * (1.0 - 0.5 * rel)
    rel2 = rng.uniform(0.005, 0.08, size=n)
    high2 = mids * (1.0 + 0.5 * rel2)
    low2 = mids * (1.0 - 0.5 * rel2)

    results: dict = {}
    scale = 1.0 / math.sqrt(4.0 * math.log(2.0))
    for label, hi, lo in (("fx_like", high, low), ("wide_range", high2, low2)):
        abd, park, q = _series(hi, lo, mids)
        max_abs_err = float(np.max(np.abs(park - scale * abd)))
        results[label] = {
            "corr_abd_parkinson": _pearson(abd, park),
            "corr_abd_qrsrc": _pearson(abd, q),
            "corr_parkinson_qrsrc": _pearson(park, q),
            "max_abs_err_park_minus_c_abd": max_abs_err,
            "abd_is_positive_scale_of_parkinson": max_abs_err < 1e-12,
            "mean_rel_range": float(np.mean((hi - lo) / mids)),
            "spearman_abd_parkinson": _spearman(abd, park),
            "spearman_abd_qrsrc": _spearman(abd, q),
        }

    abd, park, q = _series(high, low, mids)
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / mids[:-1]
    rho_abd = _lag1_crosscorr(abd, ret)
    rho_park = _lag1_crosscorr(park, ret)
    rho_q = _lag1_crosscorr(q, ret)
    mask = np.isfinite(rho_abd) & np.isfinite(rho_park) & np.isfinite(rho_q)
    results["crosscorr_identity"] = {
        "max_abs_rho_abd_minus_rho_park": float(
            np.max(np.abs(rho_abd[mask] - rho_park[mask]))
        ),
        "corr_rho_abd_rho_park": _pearson(rho_abd[mask], rho_park[mask]),
        "corr_rho_abd_rho_q": _pearson(rho_abd[mask], rho_q[mask]),
        "corr_rho_park_rho_q": _pearson(rho_park[mask], rho_q[mask]),
    }

    iso_park = (
        results["fx_like"]["abd_is_positive_scale_of_parkinson"]
        and results["crosscorr_identity"]["max_abs_rho_abd_minus_rho_park"] < 1e-12
    )
    iso_q = (
        results["fx_like"]["corr_abd_qrsrc"] > 0.999
        and results["fx_like"]["spearman_abd_qrsrc"] > 0.999
    )
    decision = "SKIP_ISOMORPHIC" if (iso_park or iso_q) else "SCREEN"
    out = {
        "family": "alizadeh-brandt-diebold-return-crosscorr-htf",
        "tracker": "AC-416",
        "intensity": (
            "ABD log-range ln(H/L); Parkinson = ln(H/L)/sqrt(4 ln 2); "
            "QRSRC Q=(H-L)/M"
        ),
        "results": results,
        "iso_parkinson": iso_park,
        "iso_qrsrc_fx_like": iso_q,
        "decision": decision,
        "reason": (
            "ABD log-range is positive scalar of Parkinson HL-vol; "
            "Parkinson already SKIP ≅ QRSRC; crosscorr(sigma,r) identical "
            "under positive scale"
        ),
        "next_if_skip": "close-to-close-return-crosscorr-htf",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))
    print("DECISION", decision)


if __name__ == "__main__":
    main()
