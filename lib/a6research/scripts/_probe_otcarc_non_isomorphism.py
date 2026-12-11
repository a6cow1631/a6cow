"""Geom probe: open-to-close σ × |r| NOT isomorphic to OTCRC (σ×r) / CTC / HL."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = (
    ROOT
    / "research/evidence/thick_edge_open_to_close_abs_return_crosscorr_htf_2026_12_11"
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
    rng = np.random.default_rng(424)
    # Polarity flips: OTC intensity from body; signed r flips → OTCARC ≇ OTCRC
    opens = np.full(n, 100.0)
    closes = np.full(n, 100.0)
    mids = np.full(n, 100.0)
    level = 100.0
    for i in range(n):
        pol = 1.0 if ((i // 32) % 2 == 0) else -1.0
        opens[i] = level
        step = pol * abs(float(rng.normal(0.8, 0.2)))
        closes[i] = max(40.0, level + step)
        mids[i] = 0.5 * (opens[i] + closes[i])
        level = closes[i]
    otc = np.abs(np.log(np.maximum(closes, EPS) / np.maximum(opens, EPS)))
    ret = np.zeros(n)
    ret[1:] = (mids[1:] - mids[:-1]) / np.maximum(np.abs(mids[:-1]), EPS)
    aabs = np.abs(ret)
    rho_arc = _lag1(otc, aabs)
    rho_rc = _lag1(otc, ret)
    mask = np.isfinite(rho_arc) & np.isfinite(rho_rc)
    max_div = float(np.max(np.abs(rho_arc[mask] - rho_rc[mask])))

    # Flat OTC + wide HL → OTC≈0, Park large
    opens_b = np.full(n, 100.0)
    closes_b = np.full(n, 100.0)
    high_b = opens_b * 1.03
    low_b = opens_b * 0.97
    otc_b = np.abs(np.log(closes_b / opens_b))
    park_b = np.log(high_b / low_b)

    out = {
        "family": "open-to-close-abs-return-crosscorr-htf",
        "alias": "OTCARC",
        "verdict": "NOT_ISOMORPHIC",
        "skip_screen": False,
        "otc_definition": "|ln(C_t/O_t)|",
        "return_leg": "|r|",
        "path_A_polarity_flip": {
            "max_abs_rho_otcarc_minus_otcrc": max_div,
            "diverges_from_otcrc": bool(max_div >= 0.08),
            "corr_rho": _pearson(rho_arc[mask], rho_rc[mask]),
        },
        "path_B_wide_HL_flat_otc": {
            "mean_otc": float(np.mean(otc_b)),
            "mean_parkinson": float(np.mean(park_b)),
            "otc_near_zero_park_large": bool(
                float(np.mean(otc_b)) < 1e-9 and float(np.mean(park_b)) > 0.01
            ),
        },
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
    }
    if not out["path_A_polarity_flip"]["diverges_from_otcrc"]:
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
