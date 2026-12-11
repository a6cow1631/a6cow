"""Geom probe: SKIP isomorphic cousins of PTISRC / PTISARC / MLPTIS.

SKIP (no 24-cell):
1) lag=1 contemporaneous PTIS×r rename ≅ PTISRC
2) lag=1 contemporaneous PTIS×|r| rename ≅ PTISARC
3) positive affine of PTIS before lag-1 crosscorr ≅ PTISRC

NOT skipped here (remain follow-on / blocked):
- forward lag≥2 PTIS×r (MLPTIS primary) — NOT_ISOMORPHIC
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = (
    ROOT
    / "research"
    / "evidence"
    / "mlptis_isomorphic_cousins_skip_2026_12_11"
)
EPS = 1e-12


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = np.isfinite(a) & np.isfinite(b)
    a = a[m]
    b = b[m]
    if len(a) < 8:
        return float("nan")
    a = a - a.mean()
    b = b - b.mean()
    den = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / den) if den > 0 else float("nan")


def _rolling_xcorr(x: np.ndarray, y: np.ndarray, win: int = 24) -> np.ndarray:
    n = len(x)
    rho = np.full(n, np.nan)
    for i in range(win + 1, n):
        xs = x[i - win : i]
        ys = y[i - win : i]
        xc = xs - xs.mean()
        yc = ys - ys.mean()
        den = math.sqrt(float((xc * xc).sum() * (yc * yc).sum()))
        rho[i] = (xc * yc).sum() / den if den > 0 else np.nan
    return rho


def _forward_lag_xcorr(x: np.ndarray, y: np.ndarray, lag: int, win: int = 24) -> np.ndarray:
    n = len(x)
    rho = np.full(n, np.nan)
    for i in range(win + lag + 1, n - lag):
        xs = x[i - win + 1 : i + 1]
        ys = y[i - win + 1 + lag : i + 1 + lag]
        if len(ys) != win:
            continue
        xc = xs - xs.mean()
        yc = ys - ys.mean()
        den = math.sqrt(float((xc * xc).sum() * (yc * yc).sum()))
        rho[i] = (xc * yc).sum() / den if den > 0 else np.nan
    return rho


def main() -> dict:
    n = 768
    rng = np.random.default_rng(20261211)
    # Synthetic PTIS-like + return series (geometry only; not market claim).
    ptis = np.cumsum(rng.normal(0, 0.02, size=n))
    ptis = ptis - np.mean(ptis)
    mid = 100.0 * np.exp(np.cumsum(rng.normal(0, 0.0007, size=n)))
    ret = np.zeros(n)
    ret[1:] = (mid[1:] - mid[:-1]) / mid[:-1]
    abs_r = np.abs(ret)

    rho_ptis_r = _rolling_xcorr(ptis, ret)
    rho_affine = _rolling_xcorr(2.5 * ptis + 0.1, ret)  # positive affine
    rho_ptis_abs = _rolling_xcorr(ptis, abs_r)
    rho_affine_abs = _rolling_xcorr(3.0 * ptis + 1.0, abs_r)
    rho_lag2 = _forward_lag_xcorr(ptis, ret, lag=2)

    m1 = np.isfinite(rho_ptis_r) & np.isfinite(rho_affine)
    m2 = np.isfinite(rho_ptis_abs) & np.isfinite(rho_affine_abs)
    m3 = np.isfinite(rho_ptis_r) & np.isfinite(rho_lag2)

    max_err_affine_r = float(np.max(np.abs(rho_ptis_r[m1] - rho_affine[m1])))
    max_err_affine_abs = float(np.max(np.abs(rho_ptis_abs[m2] - rho_affine_abs[m2])))
    corr_lag1_vs_lag2 = _pearson(rho_ptis_r[m3], rho_lag2[m3])

    lag1_signed_iso = max_err_affine_r < 1e-12
    lag1_abs_iso = max_err_affine_abs < 1e-12
    # lag2 must NOT be identical to lag1 (otherwise MLPTIS would be iso — fail closed)
    lag2_not_iso = (not math.isfinite(corr_lag1_vs_lag2)) or abs(corr_lag1_vs_lag2) < 0.999

    if not (lag1_signed_iso and lag1_abs_iso and lag2_not_iso):
        raise SystemExit(
            json.dumps(
                {
                    "UNEXPECTED": True,
                    "lag1_signed_iso": lag1_signed_iso,
                    "lag1_abs_iso": lag1_abs_iso,
                    "lag2_not_iso": lag2_not_iso,
                    "corr_lag1_vs_lag2": corr_lag1_vs_lag2,
                    "max_err_affine_r": max_err_affine_r,
                },
                indent=2,
            )
        )

    skips = [
        {
            "family": "ptis-lag1-signed-return-crosscorr-rename-htf",
            "code": "PTISRC_RENAME",
            "skip_key": "PTIS_LAG1_SIGNED_RETURN_CROSSCORR_RENAME_SKIP",
            "cong": "PTISRC",
            "reason": "lag=1 contemporaneous PTIS×r (or positive affine) ≡ PTISRC",
        },
        {
            "family": "ptis-lag1-abs-return-crosscorr-rename-htf",
            "code": "PTISARC_RENAME",
            "skip_key": "PTIS_LAG1_ABS_RETURN_CROSSCORR_RENAME_SKIP",
            "cong": "PTISARC",
            "reason": "lag=1 contemporaneous PTIS×|r| (or positive affine) ≡ PTISARC",
        },
    ]

    out = {
        "kind": "mlptis_isomorphic_cousins_skip_probe",
        "status": "FAMILY_SKIPPED_ISOMORPHIC",
        "decision": "SKIP_ISOMORPHIC_BATCH",
        "ENABLE": False,
        "oil_mass": 0.0,
        "cost_stress_mult": 1.5,
        "skip_screen": True,
        "fake_24_cell": False,
        "results": {
            "max_abs_err_affine_lag1_signed": max_err_affine_r,
            "max_abs_err_affine_lag1_abs": max_err_affine_abs,
            "corr_rho_lag1_vs_lag2": corr_lag1_vs_lag2,
            "lag1_signed_iso_ptisrc": lag1_signed_iso,
            "lag1_abs_iso_ptisarc": lag1_abs_iso,
            "mlptis_lag2_not_isomorphic": lag2_not_iso,
        },
        "skips": skips,
        "keep_open": {
            "family": "multi-lag-ptis-return-crosscorr-htf",
            "code": "MLPTIS",
            "geom": "NOT_ISOMORPHIC",
            "blocker": "BLOCKED_SELF_HOSTED",
            "note": "forward lag≥2 remains distinct; do not SKIP",
        },
        "claimable_holds_ptisrc": 0.002782,
        "reason": (
            "Positive affine / rename of lag-1 PTIS×{r,|r|} is PTISRC/PTISARC; "
            "do not reopen PAUSE lattice. MLPTIS lag≥2 stays open but blocked on bars."
        ),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(out, indent=2, sort_keys=True) + "\n"
    path = OUT_DIR / "geom_isomorphism_probe.json"
    path.write_text(raw, encoding="utf-8")
    sha = hashlib.sha256(raw.encode()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(sha + "\n", encoding="utf-8")

    # Marker files in docs/
    docs = ROOT / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    from datetime import datetime, timedelta, timezone

    hk = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S")
    for s in skips:
        marker = docs / s["skip_key"]
        marker.write_text(
            f"{s['skip_key']}\nFAMILY_SKIPPED_ISOMORPHIC\n≅ {s['cong']}\n"
            f"ts_hk={hk}\n",
            encoding="utf-8",
        )
    print(json.dumps({"status": out["decision"], "sha256": sha, "n_skips": len(skips)}, indent=2))
    return out


if __name__ == "__main__":
    main()
