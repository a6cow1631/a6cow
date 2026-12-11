"""Geom probe: overnight σ × |r| NOT isomorphic to CTORC / OTC / CTC / HL."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_close_to_open_abs_return_crosscorr_htf_2026_12_11"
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


def _lag1(x, y, win=24):
    n = len(x)
    rho = np.full(n, np.nan)
    for i in range(win + 2, n):
        xs, ys = x[i - win : i], y[i - win : i]
        xc, yc = xs - xs.mean(), ys - ys.mean()
        den = math.sqrt(float((xc * xc).sum() * (yc * yc).sum()))
        rho[i] = (xc * yc).sum() / den if den > 0 else np.nan
    return rho


def main() -> None:
    n = 512
    rng = np.random.default_rng(425)
    # Path A: polarity flips on mid r with overnight intensity → CTOARC ≇ CTORC
    opens = np.full(n, 100.0)
    closes = np.full(n, 100.0)
    mids = np.full(n, 100.0)
    level = 100.0
    for i in range(n):
        if i == 0:
            opens[i] = level
            closes[i] = level
            mids[i] = level
            continue
        pol = 1.0 if ((i // 32) % 2 == 0) else -1.0
        gap = pol * abs(float(rng.normal(0.9, 0.2)))
        opens[i] = max(40.0, closes[i - 1] + gap)
        # mild OTC body independent of gap sign noise
        body = float(rng.normal(0.0, 0.15))
        closes[i] = max(40.0, opens[i] + body)
        mids[i] = 0.5 * (opens[i] + closes[i])
    cto = np.zeros(n)
    cto[1:] = np.abs(np.log(opens[1:] / np.maximum(closes[:-1], EPS)))
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / np.maximum(np.abs(mids[:-1]), EPS)
    aabs = np.abs(ret)
    rho_arc = _lag1(cto, aabs)
    rho_rc = _lag1(cto, ret)
    mask = np.isfinite(rho_arc) & np.isfinite(rho_rc)
    max_div = float(np.max(np.abs(rho_arc[mask] - rho_rc[mask])))

    # Path B: continuous (no overnight) + large OTC → CTO≈0
    opens_b = np.full(n, 100.0)
    closes_b = np.full(n, 100.0)
    level = 100.0
    for i in range(n):
        opens_b[i] = level
        closes_b[i] = max(40.0, level + (1.2 if i % 2 == 0 else -1.2))
        level = closes_b[i]
    cto_b = np.zeros(n)
    cto_b[1:] = np.abs(np.log(opens_b[1:] / closes_b[:-1]))
    otc_b = np.abs(np.log(closes_b / opens_b))

    # Path C: flat CTO + wide HL
    opens_c = np.full(n, 100.0)
    closes_c = np.full(n, 100.0)
    cto_c = np.zeros(n)
    cto_c[1:] = np.abs(np.log(opens_c[1:] / closes_c[:-1]))
    park_c = np.log((opens_c * 1.03) / (opens_c * 0.97))

    out = {
        "family": "close-to-open-abs-return-crosscorr-htf",
        "alias": "CTOARC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "cto_definition": "|ln(O_t/C_{t-1})|",
        "return_leg": "|r|",
        "path_A_polarity_flip": {
            "max_abs_rho_ctoarc_minus_ctorc": max_div,
            "diverges_from_ctorc": bool(max_div >= 0.08),
            "corr_rho": _pearson(rho_arc[mask], rho_rc[mask]),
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
    if not out["path_A_polarity_flip"]["diverges_from_ctorc"]:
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
