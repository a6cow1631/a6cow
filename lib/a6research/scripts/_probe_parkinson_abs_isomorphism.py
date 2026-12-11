"""Geom probe: Parkinson HL-vol × |r| ≅ QRSARC (Q×|r|) → SKIP screen.

Parkinson σ = ln(H/L)/√(4 ln 2)  (positive scale of ABD ln(H/L)).
QRSARC Q = (H−L)/M × |r| lag-1 crosscorr (scaffolded PR#340).
Positive scale leaves Pearson crosscorr(σ, |r|) unchanged → Park-abs ≡ ABD-abs;
FX-like ranges also make Park ≅ Q → Park-abs ≅ QRSARC.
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
    / "research/evidence/thick_edge_parkinson_abs_return_crosscorr_htf_2026_12_11"
    / "geom_isomorphism_probe.json"
)
EPS = 1e-12
SKIP_KEY = "PARKINSON_ABS_RETURN_CROSSCORR_SKIP"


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
    rng = np.random.default_rng(421)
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
            "corr_park_abd": _pearson(park, abd),
            "corr_park_qrsrc": _pearson(park, q),
            "corr_abd_qrsrc": _pearson(abd, q),
            "max_abs_err_park_minus_c_abd": max_abs_err,
            "park_is_positive_scale_of_abd": max_abs_err < 1e-12,
            "mean_rel_range": float(np.mean((hi - lo) / mids)),
            "spearman_park_qrsrc": _spearman(park, q),
            "spearman_park_abd": _spearman(park, abd),
        }

    abd, park, q = _series(high, low, mids)
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / mids[:-1]
    aabs = np.abs(ret)
    rho_park = _lag1_crosscorr(park, aabs)
    rho_abd = _lag1_crosscorr(abd, aabs)
    rho_q = _lag1_crosscorr(q, aabs)
    mask = np.isfinite(rho_park) & np.isfinite(rho_abd) & np.isfinite(rho_q)
    results["crosscorr_abs_identity"] = {
        "max_abs_rho_park_minus_rho_abd": float(
            np.max(np.abs(rho_park[mask] - rho_abd[mask]))
        ),
        "corr_rho_park_rho_abd": _pearson(rho_park[mask], rho_abd[mask]),
        "corr_rho_park_rho_q": _pearson(rho_park[mask], rho_q[mask]),
        "corr_rho_abd_rho_q": _pearson(rho_abd[mask], rho_q[mask]),
        "max_abs_rho_park_minus_rho_q": float(
            np.max(np.abs(rho_park[mask] - rho_q[mask]))
        ),
    }

    iso_abd = (
        results["fx_like"]["park_is_positive_scale_of_abd"]
        and results["crosscorr_abs_identity"]["max_abs_rho_park_minus_rho_abd"] < 1e-12
    )
    iso_q = (
        results["fx_like"]["corr_park_qrsrc"] > 0.999
        and results["fx_like"]["spearman_park_qrsrc"] > 0.999
        and results["crosscorr_abs_identity"]["corr_rho_park_rho_q"] > 0.999
    )
    if not (iso_abd and iso_q):
        raise SystemExit("UNEXPECTED_NOT_ISO")
    decision = "SKIP_ISOMORPHIC"
    out = {
        "family": "parkinson-abs-return-crosscorr-htf",
        "alias": "PARKARC",
        "skip_key": SKIP_KEY,
        "tracker": "AC-420-next",
        "intensity": (
            "Parkinson = ln(H/L)/sqrt(4 ln 2); ABD = ln(H/L); QRSARC Q=(H-L)/M; "
            "return leg = |r|"
        ),
        "results": results,
        "iso_abd_abs": iso_abd,
        "iso_qrsarc": iso_q,
        "decision": decision,
        "status": "FAMILY_SKIPPED_ISOMORPHIC",
        "skip_screen": True,
        "reason": (
            "Parkinson HL-vol is positive scalar of ABD; FX-like Park≅Q; "
            "crosscorr(σ,|r|) identical under positive scale → Park-abs ≅ "
            "QRSARC (PR#340) ≅ ABD-abs; no new screen."
        ),
        "next_if_skip": "alizadeh-brandt-diebold-abs-return-crosscorr-htf",
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    OUT.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    OUT.with_suffix(OUT.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")
    print(json.dumps({"status": decision, "sha256": sha, "skip_key": SKIP_KEY}, indent=2))


if __name__ == "__main__":
    main()
