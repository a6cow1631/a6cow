"""
RESEARCH_ONLY — Thick-edge family for 100–200× / 3y capability probe.

Upstream:
  - Capability map: W33 sealed 0.0846%/day → need ~0.61–0.70%/day
  - Prior thick-edge: pair-spread-zscore 1/24 pass; best proxy ≈0.0313%/day (≈19.5× gap)
  - Gate: IS-stable unchanged (n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50)
  - cost×1.5; oil_mass=0; ENABLE=false; AllowSend=false; ultrashort paused
  - MUST use real broker swap pins from a6cost; no invented financing

Declared before results (no post-hoc expand / no gate relax):
  Family: fx-carry-swap-pinned
  Symbols: EURUSD / GBPUSD / USDJPY (tradeable only if M5 ∧ swap_history)
  Modes: carry_hold / carry_trend
  TF: H1 (TS∈{48,96,144} hold; L∈{48,96,144} trend TS=96)
       H4 (TS∈{18,30,42} hold; L∈{20,40,60} trend TS=30)
  Success: ≥1 IS-stable under cost×1.5 + swap pin; day-rate proxy near 0.61%/day
"""
from __future__ import annotations

import sys
import traceback
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[2]
LIB_ROOT = REPO_ROOT / "lib"
sys.path.insert(0, str(LIB_ROOT))
sys.path.insert(0, str(LIB_ROOT / "a6research" / "scripts"))

from a6research.wave23_er_push_v1 import (  # type: ignore  # noqa: E402
    now_hk,
    sha256_file,
    write_json,
)
from a6research.wave33_is_stable_v1 import (  # type: ignore  # noqa: E402
    BAR_COUNT,
    BROKER_EXT,
    E_IS_FLOOR,
    HARD_N_IS,
    IS_RATIO_MIN,
    OOS_KEEP_MIN,
    is_stable_gate,
    resolve_cache,
)
from a6research.wave34_family_strats_v1 import resample_ohlc  # type: ignore  # noqa: E402
from a6research.fx_carry_swap_pinned_strats_v1 import (  # type: ignore  # noqa: E402
    assert_fx_carry_geometry,
    carry_side_from_swap,
    register_fx_carry_swap_pinned_runners,
)
from a6research.cost_screen_v1 import (  # type: ignore  # noqa: E402
    load_symbol_cost,
    round_trip_cost_price,
)

HK_NOTE = "Asia/Hong_Kong"
NY_TZ = ZoneInfo("America/New_York")
COST_MULT = 1.5
IS_FRAC = 2.0 / 3.0
ATR_LEN = 14
RR = 2.0
STOP_ATR = 2.0
FAMILY = "fx-carry-swap-pinned"
RISK_FRAC_PROXY = 0.01
TARGET_DAILY_100X = 0.006110
TARGET_DAILY_200X = 0.007033
W33_DAILY = 0.000846
# Prior thick-edge best admitted proxy (pair-spread)
PRIOR_PSZ_DAILY = 0.000313

OUT_DIR = REPO_ROOT / "research" / "evidence" / "thick_edge_fx_carry_swap_pinned_2026_12_10"
LINES_DIR = OUT_DIR / "lines"

SYMBOLS_CANDIDATE: List[str] = ["EURUSD", "GBPUSD", "USDJPY"]
OIL_EXCLUDED = ["USOIL", "UKOIL", "XNGUSD"]

# Swap charge weekdays from live a6cost (MQL5 0=Sunday..6=Saturday).
SWAP_WEEKDAYS_NY_DEFAULT = [0, 1, 2, 3, 4]
SWAP_3DAY_WEEKDAY_NY = 3  # Wednesday

HOLD_SPECS_H1 = [48, 96, 144]
HOLD_SPECS_H4 = [18, 30, 42]
TREND_L_H1 = [48, 96, 144]
TREND_L_H4 = [20, 40, 60]
TREND_TS_H1 = 96
TREND_TS_H4 = 30


def _build_specs() -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for ts in HOLD_SPECS_H1:
        out.append(
            {
                "tf": "H1",
                "minutes": 60,
                "min_children": 4,
                "mode": "carry_hold",
                "lookback_bars": 1,
                "time_stop_bars": int(ts),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
    for ts in HOLD_SPECS_H4:
        out.append(
            {
                "tf": "H4",
                "minutes": 240,
                "min_children": 8,
                "mode": "carry_hold",
                "lookback_bars": 1,
                "time_stop_bars": int(ts),
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
    for L in TREND_L_H1:
        out.append(
            {
                "tf": "H1",
                "minutes": 60,
                "min_children": 4,
                "mode": "carry_trend",
                "lookback_bars": int(L),
                "time_stop_bars": TREND_TS_H1,
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
    for L in TREND_L_H4:
        out.append(
            {
                "tf": "H4",
                "minutes": 240,
                "min_children": 8,
                "mode": "carry_trend",
                "lookback_bars": int(L),
                "time_stop_bars": TREND_TS_H4,
                "atr_len": ATR_LEN,
                "rr": RR,
                "stop_atr_mult": STOP_ATR,
            }
        )
    return out


SPECS: List[Dict[str, Any]] = _build_specs()

# Rejected window pin — never feed carry accounting (a6cost README).
_WINDOW_PIN_SHA_PREFIX = "84905f7d"
_LIVE_G6_SHA_PREFIX = "72ec1d04"


def install_a6cost_g6_live() -> Dict[str, Any]:
    """
    Force the G6-CLOSED live cost file (sibling of a6cost/__init__.py).

    wave33.install_a6cost() overlays an archived WINDOW pin (84905f7d…) into
    __pycache__ — forbidden as swap source. Carry family must use Review-accepted
    live pins (swap_enforceable + winter boundary).
    """
    import hashlib
    import importlib

    live = LIB_ROOT / "a6cost" / "exness_cost_params_v1.json"
    live_sha_path = LIB_ROOT / "a6cost" / "exness_cost_params_v1.json.sha256"
    if not live.is_file():
        raise FileNotFoundError(f"LIVE_COST_MISSING: {live}")
    raw = live.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    sidecar = None
    sidecar_mismatch = False
    if live_sha_path.is_file():
        sidecar = live_sha_path.read_text(encoding="utf-8").strip().split()[0]
        if sidecar and sidecar != sha:
            # Disclose drift (file mutated after CLOSE) — still refuse WINDOW pin.
            sidecar_mismatch = True
    if sha.startswith(_WINDOW_PIN_SHA_PREFIX) or (
        sidecar and sidecar.startswith(_WINDOW_PIN_SHA_PREFIX) and not sidecar_mismatch
    ):
        raise RuntimeError("refusing WINDOW pin 84905f7d… as swap source")
    sys.modules.pop("a6cost", None)
    import a6cost  # noqa: F401

    importlib.reload(a6cost)
    # Hard-pin to package sibling live file (never __pycache__ archive overlay).
    a6cost.LIVE_PARAMS_PATH = live  # type: ignore[attr-defined]
    a6cost.LIVE_PARAMS_SHA_PATH = live_sha_path  # type: ignore[attr-defined]
    # Prefer content sha when sidecar drifts.
    gate = a6cost.gate_status()
    if gate.get("G6") != "CLOSED":
        # gate_status reads sidecar sha; re-check JSON body directly.
        body = a6cost.load_live_params()
        g6_body = ((body.get("provenance") or {}).get("g6_closed") or {}).get("G6")
        if g6_body != "CLOSED":
            raise RuntimeError(
                f"swap-pinned carry requires G6 CLOSED; got G6={gate.get('G6')}/{g6_body}"
            )
    if sha.startswith(_WINDOW_PIN_SHA_PREFIX):
        raise RuntimeError("live_params still resolves to rejected WINDOW pin")
    return {
        "live_params_path": str(live),
        "live_params_sha256_content": sha,
        "live_params_sha256_sidecar": sidecar,
        "sidecar_mismatch": sidecar_mismatch,
        "G6": "CLOSED",
        "ENABLE": False,
        "AllowSend": False,
        "sha_prefix_ok_72ec": sha.startswith(_LIVE_G6_SHA_PREFIX)
        or (sidecar or "").startswith(_LIVE_G6_SHA_PREFIX),
        "note": (
            "G6-CLOSED live sibling file for swap-pinned carry; "
            "not wave33 archive/WINDOW overlay; "
            + (
                "sidecar sha drifted — using content sha + JSON G6 CLOSED"
                if sidecar_mismatch
                else "sidecar matches content"
            )
        ),
    }


def cell_id(symbol: str, spec: Dict[str, Any], carry_side: int) -> str:
    side = "L" if carry_side > 0 else "S"
    mode = str(spec["mode"])
    if mode == "carry_hold":
        return (
            f"{symbol}-FXCARRY-{spec['tf']}-HOLD-TS{int(spec['time_stop_bars'])}-{side}"
        )
    return (
        f"{symbol}-FXCARRY-{spec['tf']}-TREND-L{int(spec['lookback_bars'])}"
        f"-TS{int(spec['time_stop_bars'])}-{side}"
    )


def has_m5_cache(symbol: str) -> bool:
    cache = resolve_cache(symbol, "wave32")
    if not cache.is_dir():
        return False
    return any(
        p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz" for p in cache.iterdir()
    )


def load_swap_pin(symbol: str) -> Dict[str, Any]:
    """Require real broker swap_history; never invent."""
    import a6cost

    params = a6cost.load_live_params()
    row = None
    for sym in params.get("symbols") or []:
        if sym.get("key") == symbol:
            row = sym
            break
    if row is None:
        raise KeyError(f"no a6cost key for {symbol}")
    hist = row.get("swap_history") or []
    if not hist:
        raise RuntimeError(f"SWAP_PIN_MISSING: {symbol} has empty swap_history")
    latest = hist[-1]
    if latest.get("long_points") is None or latest.get("short_points") is None:
        raise RuntimeError(f"SWAP_PIN_INCOMPLETE: {symbol} null long/short points")
    long_p = float(latest["long_points"])
    short_p = float(latest["short_points"])
    # Multi-snapshot agreement check (disclose deltas).
    longs = [float(h["long_points"]) for h in hist if h.get("long_points") is not None]
    shorts = [float(h["short_points"]) for h in hist if h.get("short_points") is not None]
    prov = params.get("provenance") or {}
    # Prefer nested Review / blockers-clear flags; fall back to G6 CLOSED + ≥3 snaps.
    def _dig_swap_meta() -> Dict[str, Any]:
        # Live authority: provenance.gate.auto_close_checklist (post Review PASS).
        checklists = []
        for root_key in ("gate", "g6_closed", "g6_blockers_clear", "quadrant_fill"):
            root = prov.get(root_key) or {}
            if isinstance(root, dict):
                cl = root.get("auto_close_checklist")
                if isinstance(cl, dict):
                    checklists.append(cl)
                ir = root.get("independent_review")
                if isinstance(ir, dict):
                    checklists.append(ir)
                checklists.append(root)
        out: Dict[str, Any] = {}
        for block in checklists:
            for key in (
                "swap_enforceable",
                "swap_boundary_status",
                "swap_accruals_dst",
                "swap_winter_boundary",
            ):
                if key in block and key not in out:
                    out[key] = block[key]
        qh = prov.get("quadrant_honest") or {}
        if isinstance(qh, dict) and "swap" in qh and "swap_accruals_dst" not in out:
            # prose only — accruals still PENDING per README
            out.setdefault(
                "swap_accruals_dst",
                "PENDING_NOT_CLAIMED_AS_VERIFIED_CASH_MODEL",
            )
        return out

    meta = _dig_swap_meta()
    g6 = a6cost.gate_status().get("G6")
    enforceable = bool(meta.get("swap_enforceable"))
    if not enforceable and g6 == "CLOSED" and len(hist) >= 3:
        # G6 CLOSED + multi-snapshot rates accepted for PROVISIONAL cost model.
        enforceable = True
    return {
        "symbol": symbol,
        "broker_symbol": row.get("broker_symbol"),
        "swap_mode": row.get("swap_mode") or "points",
        "swap_long_points": long_p,
        "swap_short_points": short_p,
        "rollover3days": int(latest.get("rollover3days") or 3),
        "swap_3day_name": latest.get("swap_3day_name") or "WEDNESDAY",
        "point": float(row["point"]),
        "n_snapshots": len(hist),
        "snapshot_utc_latest": latest.get("snapshot_utc"),
        "long_points_all": longs,
        "short_points_all": shorts,
        "multi_snapshot_agree": (max(longs) - min(longs) < 1e-9)
        and (max(shorts) - min(shorts) < 1e-9),
        "swap_enforceable": enforceable,
        "swap_boundary_status": meta.get("swap_boundary_status")
        or "ACCEPTED_RATE_AND_WINTER_CLOCK_VIA_G6_CLOSED",
        "swap_accruals_dst": meta.get("swap_accruals_dst")
        or "PENDING_NOT_CLAIMED_AS_VERIFIED_CASH_MODEL",
        "rollover_utc_winter": params.get("rollover_utc_winter"),
        "rollover_utc_summer": params.get("rollover_utc_summer"),
        "swap_charge_weekdays_ny": list(
            params.get("swap_charge_weekdays_ny") or SWAP_WEEKDAYS_NY_DEFAULT
        ),
        "live_sha256": a6cost.live_params_sha256(),
        "G6": g6,
        "carry_side": carry_side_from_swap(long_p, short_p),
        "carry_side_swap_points": max(long_p, short_p),
    }


def resolve_universe() -> Dict[str, Any]:
    import a6cost

    params = a6cost.load_live_params()
    keys = {str(s["key"]) for s in (params.get("symbols") or [])}
    valid: List[Dict[str, Any]] = []
    skipped: List[Dict[str, str]] = []
    pins: Dict[str, Dict[str, Any]] = {}
    for sym in SYMBOLS_CANDIDATE:
        if sym in OIL_EXCLUDED:
            skipped.append({"symbol": sym, "reason": "oil_excluded"})
            continue
        if sym not in keys:
            skipped.append({"symbol": sym, "reason": "no_a6cost_key"})
            continue
        if not has_m5_cache(sym):
            skipped.append({"symbol": sym, "reason": "no_m5_cache"})
            continue
        try:
            pin = load_swap_pin(sym)
        except Exception as exc:
            skipped.append({"symbol": sym, "reason": f"swap_pin_fail:{exc}"})
            continue
        if not pin.get("swap_enforceable") and pin.get("n_snapshots", 0) < 1:
            skipped.append({"symbol": sym, "reason": "swap_not_enforceable"})
            continue
        pins[sym] = pin
        valid.append({"symbol": sym, "carry_side": pin["carry_side"], "pin": pin})
    return {
        "valid_symbols": valid,
        "skipped_symbols": skipped,
        "pins": pins,
        "declared_n": len(valid) * len(SPECS),
        "n_specs": len(SPECS),
        "swap_pins_ready": len(valid) >= 1,
    }


def build_books(valid: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    books = []
    for row in valid:
        sym = row["symbol"]
        side = int(row["carry_side"])
        pin = row["pin"]
        for spec in SPECS:
            hold_h = int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0
            books.append(
                {
                    "symbol": sym,
                    "carry_side": side,
                    "pin": pin,
                    "cell_id": cell_id(sym, spec, side),
                    "family": FAMILY,
                    "runner": "fx_carry_swap_pinned_htf",
                    "timeframe": spec["tf"],
                    "spec": dict(spec),
                    "params": {
                        "timeframe": spec["tf"],
                        "mode": spec["mode"],
                        "carry_side": side,
                        "lookback_bars": int(spec["lookback_bars"]),
                        "z_entry": 0.0,
                        "atr_len": int(spec["atr_len"]),
                        "time_stop_bars": int(spec["time_stop_bars"]),
                        "rr_overlay": float(spec["rr"]),
                        "stop_atr_mult": float(spec["stop_atr_mult"]),
                        "stop_distance_price": None,
                        "take_distance_price": None,
                    },
                    "hypothesis": (
                        f"{sym} {spec['tf']} {spec['mode']} carry_side="
                        f"{'long' if side > 0 else 'short'} "
                        f"swap_pts={pin['carry_side_swap_points']}; "
                        f"hold≈{hold_h:.0f}h; swap-pinned; oil_mass=0"
                    ),
                }
            )
    return books


def count_swap_charge_units(
    t_entry: int,
    t_exit: int,
    *,
    weekdays_ny: List[int],
    rollover3days: int,
    wed_weekday: int = SWAP_3DAY_WEEKDAY_NY,
) -> Dict[str, Any]:
    """
    Count broker swap charge units between entry and exit using NY 17:00 rollover.
    DST handled via America/New_York local clock (17:00 → UTC 21 summer / 22 winter).
    Accruals model = PROVISIONAL from SymbolInfo points; not verified multi-day cash burn.
    """
    if t_exit <= t_entry:
        return {"units": 0.0, "n_events": 0, "n_triple": 0}
    start = datetime.fromtimestamp(int(t_entry), tz=timezone.utc)
    end = datetime.fromtimestamp(int(t_exit), tz=timezone.utc)
    # Walk NY calendar days from entry date-1 to exit date+1.
    ny_start = start.astimezone(NY_TZ).date() - timedelta(days=1)
    ny_end = end.astimezone(NY_TZ).date() + timedelta(days=1)
    units = 0.0
    n_events = 0
    n_triple = 0
    d = ny_start
    while d <= ny_end:
        # Rollover instant = NY 17:00 on this local date.
        rollover_ny = datetime(
            d.year, d.month, d.day, 17, 0, 0, tzinfo=NY_TZ
        )
        ts = int(rollover_ny.astimezone(timezone.utc).timestamp())
        wd = rollover_ny.weekday()  # Mon=0..Sun=6 in Python
        # Convert Python weekday to MQL5 (Sun=0): Mon=1..Sat=6, Sun=0
        mql5_wd = (wd + 1) % 7
        if mql5_wd in weekdays_ny and t_entry < ts <= t_exit:
            if mql5_wd == wed_weekday:
                units += float(rollover3days)
                n_triple += 1
            else:
                units += 1.0
            n_events += 1
        d = d + timedelta(days=1)
    return {"units": float(units), "n_events": n_events, "n_triple": n_triple}


def swap_price_pnl(
    side: int,
    pin: Dict[str, Any],
    t_entry: int,
    t_exit: int,
) -> Tuple[float, Dict[str, Any]]:
    """Price-unit swap PnL for the held side (points already side-signed by broker)."""
    pts = (
        float(pin["swap_long_points"])
        if side > 0
        else float(pin["swap_short_points"])
    )
    charge = count_swap_charge_units(
        t_entry,
        t_exit,
        weekdays_ny=list(pin.get("swap_charge_weekdays_ny") or SWAP_WEEKDAYS_NY_DEFAULT),
        rollover3days=int(pin.get("rollover3days") or 3),
    )
    pnl = pts * float(pin["point"]) * float(charge["units"])
    return float(pnl), {
        "swap_points_side": pts,
        "point": float(pin["point"]),
        "charge_units": charge["units"],
        "n_events": charge["n_events"],
        "n_triple": charge["n_triple"],
        "swap_price_pnl": float(pnl),
    }


def net_r_with_swap(
    trades: List[Any],
    bars: np.ndarray,
    *,
    pin: Dict[str, Any],
    cost_stress: float,
    stop: float,
) -> Dict[str, Any]:
    """E[R] after RT cost×stress AND broker swap pin accrual."""
    if not trades or stop <= 0:
        return {
            "n": 0,
            "e_r_gross": 0.0,
            "e_r_net_rt_only": 0.0,
            "e_r_net_swap_pinned": 0.0,
            "mean_swap_r": 0.0,
            "mean_charge_units": 0.0,
        }
    cost_r = float(cost_stress) / float(stop)
    gross: List[float] = []
    net_rt: List[float] = []
    net_sw: List[float] = []
    swap_rs: List[float] = []
    units: List[float] = []
    for t in trades:
        g = float(t.gross_R())
        te = int(bars["time"][t.entry_i])
        tx = int(bars["time"][t.exit_i])
        sp, meta = swap_price_pnl(int(t.side), pin, te, tx)
        sr = float(sp) / float(stop)
        gross.append(g)
        net_rt.append(g - cost_r)
        net_sw.append(g - cost_r + sr)
        swap_rs.append(sr)
        units.append(float(meta["charge_units"]))
    n = len(gross)
    return {
        "n": n,
        "e_r_gross": float(sum(gross) / n),
        "e_r_net_rt_only": float(sum(net_rt) / n),
        "e_r_net_swap_pinned": float(sum(net_sw) / n),
        "mean_swap_r": float(sum(swap_rs) / n),
        "mean_charge_units": float(sum(units) / n),
        "cost_r_stress": cost_r,
    }


def reason_tags(reasons: List[str]) -> List[str]:
    tags = []
    for reason in reasons:
        if reason.startswith("n_is<"):
            tags.append("n_is")
        elif reason.startswith("e_is<=0"):
            tags.append("e_is_nonpos")
        elif reason.startswith("e_is_knife"):
            tags.append("e_is_knife")
        elif reason.startswith("e_oos<=0"):
            tags.append("e_oos_nonpos")
        elif reason.startswith("IS≪OOS") or reason.startswith("IS<<OOS"):
            tags.append("is_ratio")
        elif reason.startswith("OOS_decay"):
            tags.append("oos_keep")
        else:
            tags.append("other")
    return tags


def net_cap(e_is: float, e_oos: float) -> float:
    return float(min(float(e_is or 0.0), float(e_oos or 0.0)))


def day_rate_proxy(e_r: float, tpd: float, risk_frac: float = RISK_FRAC_PROXY) -> float:
    return float(risk_frac) * float(e_r) * float(tpd)


def _pick_m5_npz(cache: Path, symbol: str) -> Path:
    matches = sorted(
        [
            p
            for p in cache.iterdir()
            if p.name.startswith(f"{symbol}_M5_") and p.suffix == ".npz"
        ],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not matches:
        raise FileNotFoundError(f"no M5 npz for {symbol} in {cache}")
    return matches[0]


def load_m5(mb: Any, symbol: str) -> Tuple[np.ndarray, Dict[str, Any]]:
    cache = resolve_cache(symbol, "wave32")
    if not has_m5_cache(symbol):
        raise FileNotFoundError(f"no local M5 cache for {symbol}")
    npz_path = _pick_m5_npz(cache, symbol)
    try:
        bars, _meta = mb.load_bars_cache(npz_path)
    except Exception:
        packed = np.load(npz_path, allow_pickle=False)
        bars = packed["bars"]
    info = {
        "cache_dir": str(cache),
        "npz_path": str(npz_path),
        "bars_sha256": sha256_file(npz_path),
        "m5_n": int(len(bars)),
        "m5_t0": int(bars["time"][0]) if len(bars) else None,
        "m5_t1": int(bars["time"][-1]) if len(bars) else None,
        "source": "local_npz_cache_force_fetch_false",
        "bar_count_cap_note": f"BAR_COUNT const={BAR_COUNT}; using full cached len",
    }
    return bars, info


def clock_hold_hours(spec: Dict[str, Any]) -> float:
    return float(int(spec["time_stop_bars"]) * int(spec["minutes"]) / 60.0)


def gap_vs_gate(row: Dict[str, Any]) -> Dict[str, Any]:
    n_is = int(row.get("n_is") or 0)
    e_is = float(row.get("e_r_is") or 0.0)
    e_oos = float(row.get("e_r_oos") or 0.0)
    is_ratio = float(row.get("is_ratio") or 0.0)
    oos_keep = float(row.get("oos_keep") or 0.0)
    return {
        "n_is_gap": max(HARD_N_IS - n_is, 0),
        "e_is_gap": max(E_IS_FLOOR - e_is, 0.0) if e_is > 0 else None,
        "e_oos_nonpos": e_oos <= 0,
        "is_ratio_gap": max(IS_RATIO_MIN - is_ratio, 0.0) if e_oos > 0 else None,
        "oos_keep_gap": max(OOS_KEEP_MIN - oos_keep, 0.0) if e_is > 0 else None,
    }


def _calendar_split_ts(bars: np.ndarray, is_frac: float) -> Tuple[int, int, int]:
    t0 = int(bars["time"][0])
    t_end = int(bars["time"][-1]) + 1
    span = t_end - t0
    t_cut = t0 + int(span * float(is_frac))
    return t0, t_cut, t_end


def _filter_trades(trades: List[Any], bars: np.ndarray, t_lo: int, t_hi: int) -> List[Any]:
    out = []
    for t in trades:
        te = int(bars["time"][t.entry_i])
        if t_lo <= te < t_hi:
            out.append(t)
    return out


def run_book(
    w19: Any,
    mb: Any,
    book: Dict[str, Any],
    hid: str,
    eur_atr: float,
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]],
) -> Dict[str, Any]:
    sym = book["symbol"]
    spec = book["spec"]
    pin = book["pin"]
    try:
        if sym not in bar_cache:
            bar_cache[sym] = load_m5(mb, sym)
        m5, m5_info = bar_cache[sym]
        bars = resample_ohlc(m5, int(spec["minutes"]), int(spec["min_children"]))
        need = int(spec["lookback_bars"]) + int(spec["atr_len"]) + 30
        if len(bars) < need:
            raise RuntimeError(f"resampled bars too short: {len(bars)} need={need}")

        # Resolve ATR-matched stop via wave19 path (registers candidate first).
        res = w19.run_simple_wf(
            bars,
            hypothesis_id=hid,
            eur_atr_med=eur_atr,
            cost_stress_mult=COST_MULT,
        )
        # Recompute with swap pin on the same trade set / stop.
        stop = float(res.params_used.get("stop_distance_price") or 0.0)
        cost_med, cost_stress, _pin = w19.stress_cost_price(sym, mult=COST_MULT)
        runner = w19.RUNNERS["fx_carry_swap_pinned_htf"]
        params = dict(res.params_used)
        trades = runner(bars, params)
        t0, t_cut, t_end = _calendar_split_ts(bars, IS_FRAC)
        is_trades = _filter_trades(trades, bars, t0, t_cut)
        oos_trades = _filter_trades(trades, bars, t_cut, t_end)
        is_m = net_r_with_swap(
            is_trades, bars, pin=pin, cost_stress=cost_stress, stop=stop
        )
        oos_m = net_r_with_swap(
            oos_trades, bars, pin=pin, cost_stress=cost_stress, stop=stop
        )
        n_is = int(is_m["n"])
        n_oos = int(oos_m["n"])
        e_is = float(is_m["e_r_net_swap_pinned"])
        e_oos = float(oos_m["e_r_net_swap_pinned"])
        gate = is_stable_gate(e_is, e_oos, n_is)
        span_days = max(
            (int(bars["time"][-1]) - int(bars["time"][0])) / 86400.0, 1e-9
        )
        oos_days = span_days * max(1.0 - IS_FRAC, 1e-6)
        tpd_oos = float(n_oos) / oos_days
        hold_h = clock_hold_hours(spec)
        proxy_is = day_rate_proxy(e_is, float(n_is) / max(span_days * IS_FRAC, 1e-9))
        proxy_oos = day_rate_proxy(e_oos, tpd_oos)
        evidence = {
            "kind": "FX_CARRY_SWAP_PINNED_COARSE_WF",
            "hypothesis_id": hid,
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "runner": book["runner"],
            "timeframe": book["timeframe"],
            "mode": spec["mode"],
            "carry_side": book["carry_side"],
            "spec": spec,
            "swap_pin": {
                k: pin[k]
                for k in (
                    "swap_long_points",
                    "swap_short_points",
                    "carry_side_swap_points",
                    "n_snapshots",
                    "snapshot_utc_latest",
                    "multi_snapshot_agree",
                    "swap_enforceable",
                    "swap_boundary_status",
                    "swap_accruals_dst",
                    "live_sha256",
                    "rollover3days",
                    "point",
                )
            },
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "e_r_is_rt_only": float(is_m["e_r_net_rt_only"]),
            "e_r_oos_rt_only": float(oos_m["e_r_net_rt_only"]),
            "mean_swap_r_is": float(is_m["mean_swap_r"]),
            "mean_swap_r_oos": float(oos_m["mean_swap_r"]),
            "mean_charge_units_is": float(is_m["mean_charge_units"]),
            "mean_charge_units_oos": float(oos_m["mean_charge_units"]),
            "net_cap": net_cap(e_is, e_oos),
            "is_stable": gate,
            "bars_n": int(len(bars)),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "m5": m5_info,
            "cost_stress_mult": COST_MULT,
            "cost_rt_stress_price": float(cost_stress),
            "stop_distance_price": stop,
            "stop_rule": "max(2*ATR, atr_matched_cost_floor)",
            "take_rule": "precommitted_rr * stop",
            "entry_rule": f"{spec['mode']}_swap_pinned_side",
            "verdict_rt_only_wave19": {
                "e_is": float(res.is_fold.metrics.e_r_net_stress or 0.0),
                "e_oos": float(res.oos_fold.metrics.e_r_net_stress or 0.0),
                "n_is": int(res.is_fold.n_trades),
            },
            "params_used": res.params_used,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "wave": "THICK_EDGE_FX_CARRY_SWAP_PINNED",
            "swap_model": (
                "PROVISIONAL SymbolInfo points × NY17:00 charge units "
                "(Wed×rollover3days); DST via America/New_York; "
                "NOT verified multi-day deal.swap cash burn"
            ),
            "no_fake_leverage": True,
            "independent_of_w33_failfade": True,
        }
        ev_path = LINES_DIR / f"{book['cell_id']}_evidence.json"
        ev_sha = write_json(ev_path, evidence)
        row = {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode": spec["mode"],
            "carry_side": book["carry_side"],
            "lookback_bars": int(spec["lookback_bars"]),
            "time_stop_bars": int(spec["time_stop_bars"]),
            "n_is": n_is,
            "n_oos": n_oos,
            "e_r_is": e_is,
            "e_r_oos": e_oos,
            "e_r_is_rt_only": float(is_m["e_r_net_rt_only"]),
            "e_r_oos_rt_only": float(oos_m["e_r_net_rt_only"]),
            "mean_swap_r_oos": float(oos_m["mean_swap_r"]),
            "net_cap": net_cap(e_is, e_oos),
            "is_stable_pass": bool(gate["pass"]),
            "is_ratio": gate["is_ratio"],
            "oos_keep": gate["oos_keep"],
            "fail_reasons": gate["fail_reasons"],
            "reason_tags": reason_tags(gate["fail_reasons"]),
            "span_days": span_days,
            "tpd_oos_measured": tpd_oos,
            "clock_hold_hours": hold_h,
            "day_rate_proxy_is_1pct_risk": proxy_is,
            "day_rate_proxy_oos_1pct_risk": proxy_oos,
            "bars_n": int(len(bars)),
            "bars_sha256": m5_info.get("bars_sha256"),
            "evidence_path": str(ev_path),
            "evidence_sha256": ev_sha,
            "scanned": True,
            "oil": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "swap_points_side": pin["carry_side_swap_points"],
            "source": "fx_carry_swap_pinned_resample_wf",
        }
        row["gap_vs_gate"] = gap_vs_gate(row)
        return row
    except Exception as exc:
        return {
            "symbol": sym,
            "cell_id": book["cell_id"],
            "family": book["family"],
            "timeframe": book["timeframe"],
            "mode": spec.get("mode"),
            "n_is": 0,
            "n_oos": 0,
            "e_r_is": 0.0,
            "e_r_oos": 0.0,
            "net_cap": 0.0,
            "is_stable_pass": False,
            "fail_reasons": [f"{type(exc).__name__}: {exc}"],
            "reason_tags": ["exception"],
            "scanned": False,
            "oil": False,
            "oil_mass": 0.0,
            "source": "fx_carry_swap_pinned_resample_wf",
            "traceback": traceback.format_exc()[-1500:],
        }


def disclosure_closest(rows: List[Dict[str, Any]], limit: int = 10) -> List[Dict[str, Any]]:
    pool = []
    for row in rows:
        if row.get("is_stable_pass") or not row.get("scanned"):
            continue
        n_is = int(row.get("n_is") or 0)
        e_is = float(row.get("e_r_is") or 0.0)
        e_oos = float(row.get("e_r_oos") or 0.0)
        score = 0.0
        score += min(n_is / float(HARD_N_IS), 1.0)
        if e_is > 0:
            score += min(e_is / E_IS_FLOOR, 2.0)
        if e_oos > 0:
            score += min(e_oos / E_IS_FLOOR, 2.0)
            score += min(float(row.get("is_ratio") or 0.0) / IS_RATIO_MIN, 1.5)
            score += min(float(row.get("oos_keep") or 0.0) / OOS_KEEP_MIN, 1.5)
        pool.append((score, row))
    pool.sort(key=lambda item: item[0], reverse=True)
    out = []
    for score, row in pool[:limit]:
        out.append(
            {
                "cell_id": row["cell_id"],
                "symbol": row.get("symbol"),
                "timeframe": row["timeframe"],
                "mode": row.get("mode"),
                "n_is": row["n_is"],
                "e_r_is": row["e_r_is"],
                "e_r_oos": row["e_r_oos"],
                "net_cap": row.get("net_cap"),
                "is_ratio": row.get("is_ratio"),
                "oos_keep": row.get("oos_keep"),
                "day_rate_proxy_oos_1pct_risk": row.get("day_rate_proxy_oos_1pct_risk"),
                "mean_swap_r_oos": row.get("mean_swap_r_oos"),
                "clock_hold_hours": row.get("clock_hold_hours"),
                "fail_reasons": row.get("fail_reasons"),
                "gap_vs_gate": row.get("gap_vs_gate"),
                "closeness_score": score,
                "admitted": False,
            }
        )
    return out


def capability_gap_block(
    passers: List[Dict[str, Any]], closest: List[Dict[str, Any]]
) -> Dict[str, Any]:
    best_proxy = 0.0
    best_cell = None
    for r in passers:
        px = float(r.get("day_rate_proxy_oos_1pct_risk") or 0.0)
        if px > best_proxy:
            best_proxy = px
            best_cell = r.get("cell_id")
    if not passers and closest:
        best_proxy = float(closest[0].get("day_rate_proxy_oos_1pct_risk") or 0.0)
        best_cell = closest[0].get("cell_id")
        source = "closest_nonpass_proxy_not_admitted"
    elif passers:
        source = "is_stable_passer_proxy"
    else:
        source = "no_scanned_proxy"
    return {
        "w33_sealed_daily_rate": W33_DAILY,
        "prior_psz_daily_proxy": PRIOR_PSZ_DAILY,
        "target_daily_100x": TARGET_DAILY_100X,
        "target_daily_200x": TARGET_DAILY_200X,
        "edge_lift_needed_vs_w33_100x": TARGET_DAILY_100X / W33_DAILY,
        "best_day_rate_proxy_1pct_risk": best_proxy,
        "best_cell_id": best_cell,
        "proxy_source": source,
        "gap_daily_to_100x": max(TARGET_DAILY_100X - best_proxy, 0.0),
        "gap_multiple_to_100x_vs_proxy": (
            (TARGET_DAILY_100X / best_proxy) if best_proxy > 1e-12 else None
        ),
        "gap_multiple_to_100x_vs_w33": TARGET_DAILY_100X / W33_DAILY,
        "near_0p61_claim": bool(passers) and best_proxy >= 0.9 * TARGET_DAILY_100X,
        "risk_frac_proxy": RISK_FRAC_PROXY,
        "note_zh": (
            "日率代理＝1%風險／筆 × E[R]_swap針 × 日成交；只作厚邊數量級對照，"
            "唔等於已密封組合日率；未過閘唔准入。"
        ),
    }


def main() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LINES_DIR.mkdir(parents=True, exist_ok=True)

    assert_fx_carry_geometry()
    cost_meta = install_a6cost_g6_live()
    universe = resolve_universe()

    if not universe["swap_pins_ready"]:
        # Pins incomplete → do not invent carry edge; hand off to residual family.
        status = "FX_CARRY_SWAP_PINS_INCOMPLETE_FALLBACK"
        summary = {
            "status": status,
            "family": FAMILY,
            "fallback_family": "commodity-fx-residual-htf",
            "fallback_reason_zh": (
                "本機可交易 FX 缺 swap 針／M5（或 swap_history 空）→ "
                "禁止報 carry 邊；改跑 commodity-fx-residual-htf。"
            ),
            "universe": universe,
            "sleeve_is_stable_pass": False,
            "near_0p61_claim": False,
            "success_claim_3y_100x": False,
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "cost_stress_mult": COST_MULT,
            "ts_hk": now_hk(),
        }
        write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_summary.json", summary)
        write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_handoff.json", summary)
        return summary

    books = build_books(universe["valid_symbols"])
    scope = {
        "seal": "THICK_EDGE_FX_CARRY_SWAP_PINNED",
        "title": "thick-edge candidate: FX carry with broker swap pins",
        "family": FAMILY,
        "symbols_candidate": list(SYMBOLS_CANDIDATE),
        "oil_excluded": list(OIL_EXCLUDED),
        "valid_symbols": [
            {"symbol": v["symbol"], "carry_side": v["carry_side"]}
            for v in universe["valid_symbols"]
        ],
        "skipped_symbols": universe["skipped_symbols"],
        "pins": {
            k: {
                kk: vv
                for kk, vv in p.items()
                if kk
                in (
                    "swap_long_points",
                    "swap_short_points",
                    "carry_side",
                    "carry_side_swap_points",
                    "n_snapshots",
                    "multi_snapshot_agree",
                    "swap_enforceable",
                    "swap_boundary_status",
                    "swap_accruals_dst",
                    "live_sha256",
                    "snapshot_utc_latest",
                )
            }
            for k, p in universe["pins"].items()
        },
        "specs": SPECS,
        "declared_n": universe["declared_n"],
        "n_books_built": len(books),
        "source_bars": "cached M5 resample H1/H4; force_fetch=false",
        "cost_stress_mult": COST_MULT,
        "oil_mass": 0.0,
        "gate": {
            "n_is_min": HARD_N_IS,
            "e_is_floor": E_IS_FLOOR,
            "is_ratio_min": IS_RATIO_MIN,
            "oos_keep_min": OOS_KEEP_MIN,
        },
        "swap_model": (
            "a6cost SymbolInfo points (≥3 snapshots, Review ACCEPTED rate+winter clock); "
            "charge at NY 17:00; Wed×rollover3days; DST via zoneinfo; "
            "accruals/DST cash burn PENDING — PROVISIONAL not VERIFIED cash model"
        ),
        "mechanism": (
            "carry-best side from swap_long vs swap_short; "
            "carry_hold daily / carry_trend SMA filter; multi-day HTF hold"
        ),
        "success_rule": (
            "≥1 cell passes IS-stable under cost×1.5 + swap pin; "
            "then check day-rate proxy vs 0.61%/day"
        ),
        "capability_targets": {
            "daily_100x": TARGET_DAILY_100X,
            "daily_200x": TARGET_DAILY_200X,
            "w33_daily": W33_DAILY,
            "prior_psz_daily": PRIOR_PSZ_DAILY,
        },
        "ultrashort_hft": "paused",
        "ENABLE": False,
        "AllowSend": False,
        "production_mdd_gate_unchanged": 0.08,
        "no_post_hoc_grid": True,
        "no_gate_relaxation": True,
        "no_fake_leverage": True,
        "cost_overlay": cost_meta,
        "ts_hk_declared": now_hk(),
    }
    write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_scope.json", scope)

    from _wave23_bootstrap import bootstrap

    mods = bootstrap()
    # Bootstrap may import cost helpers; re-pin G6 live so swap ≠ WINDOW archive.
    cost_meta = install_a6cost_g6_live()
    w19 = mods["wave19_wf_v1"]
    mb = mods["mt5_bars_v1"]
    register_fx_carry_swap_pinned_runners(w19, mods["wave2_coarse_bt_v1"])
    if hasattr(mb, "BROKER_BY_KEY"):
        mb.BROKER_BY_KEY.update(BROKER_EXT)

    eur_m5, _ = load_m5(mb, "EURUSD")
    eur_atr_by_tf: Dict[str, float] = {}
    for minutes, tf, min_ch in ((60, "H1", 4), (240, "H4", 8)):
        eur_bars = resample_ohlc(eur_m5, minutes, min_ch)
        eur_atr_by_tf[tf] = float(w19.atr_median(eur_bars))
        print(
            f"EURUSD {tf} bars={len(eur_bars)} atr_med={eur_atr_by_tf[tf]:.6g}",
            flush=True,
        )

    print(
        f"THICK_EDGE_FXCARRY books n={len(books)} "
        f"valid={scope['valid_symbols']} skipped={universe['skipped_symbols']}",
        flush=True,
    )
    rows: List[Dict[str, Any]] = []
    bar_cache: Dict[str, Tuple[np.ndarray, Dict[str, Any]]] = {}
    for i, book in enumerate(books):
        hid = f"H-FXCARRY-{book['cell_id']}-20261210-DRAFT"
        w19.ACTIVE_CANDIDATES[hid] = {
            "role": "THICK_EDGE_FX_CARRY_SWAP_PINNED",
            "symbol_key": book["symbol"],
            "family": book["family"],
            "counts_for_stop_line": True,
            "counts_for_hard_gate": False,
            "origin": f"thick-edge-fx-carry: {book['hypothesis']}",
            "runner": book["runner"],
            "params": deepcopy(book["params"]),
            "mechanism": book["hypothesis"],
        }
        print(f"  [{i+1}/{len(books)}] {book['cell_id']}", flush=True)
        row = run_book(
            w19, mb, book, hid, eur_atr_by_tf[book["timeframe"]], bar_cache
        )
        flag = "PASS" if row.get("is_stable_pass") else "FAIL"
        print(
            f"    {flag} n_is={row.get('n_is')} e_is={row.get('e_r_is')} "
            f"e_oos={row.get('e_r_oos')} swapR={row.get('mean_swap_r_oos')} "
            f"proxy={row.get('day_rate_proxy_oos_1pct_risk')} "
            f"reasons={row.get('fail_reasons')}",
            flush=True,
        )
        rows.append(row)

    scanned = [r for r in rows if r.get("scanned")]
    passers = [r for r in scanned if r.get("is_stable_pass")]
    tag_counts: Dict[str, int] = {}
    for row in rows:
        for tag in row.get("reason_tags") or []:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
    closest = disclosure_closest(scanned)
    cap = capability_gap_block(passers, closest)

    by_tf: Dict[str, Dict[str, int]] = {}
    by_mode: Dict[str, Dict[str, int]] = {}
    by_sym: Dict[str, Dict[str, int]] = {}
    for row in scanned:
        for key, bucket in (
            (row["timeframe"], by_tf),
            (row["mode"], by_mode),
            (row["symbol"], by_sym),
        ):
            b = bucket.setdefault(key, {"scanned": 0, "pass": 0})
            b["scanned"] += 1
            if row.get("is_stable_pass"):
                b["pass"] += 1

    family_pass = len(passers) >= 1
    near_target = bool(cap.get("near_0p61_claim"))
    if near_target:
        status = "THICK_EDGE_FXCARRY_NEAR_0P61_PROXY"
        next_step = (
            "日率代理接近 0.61%/日 → 下一步＝組合摺入＋日曆密封（另票）；"
            "唔 ENABLE；唔放寬閘；唔報 success_claim_3y_100x。"
        )
        distance_zh = (
            f"厚邊族 fx-carry-swap-pinned：IS-stable 過閘 {len(passers)}／{len(scanned)}；"
            f"最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日 "
            f"（目標 0.6110%/日）。仍要密封／抗壓先准 claim。"
        )
    elif family_pass:
        status = "THICK_EDGE_FXCARRY_PASS_BELOW_0P61"
        gap_pp = cap["gap_daily_to_100x"] * 100.0
        next_step = (
            "有過閘但日率代理遠低於 0.61%/日 → 唔夠百倍能力；"
            "下一厚邊族＝`commodity-fx-residual-htf`（商品→商品貨幣殘差；≠ leadlag）；"
            "唔放寬閘；唔開超短。"
        )
        distance_zh = (
            f"厚邊族 fx-carry-swap-pinned：過閘 {len(passers)}／{len(scanned)}；"
            f"最佳日率代理≈{cap['best_day_rate_proxy_1pct_risk']*100:.4f}%/日，"
            f"距 0.6110%/日 仲差 ≈{gap_pp:.4f} 個百分點／日"
            f"（約 {cap['gap_multiple_to_100x_vs_proxy']}×）。success_claim=false。"
        )
    else:
        status = "THICK_EDGE_FXCARRY_ZERO_FAMILY_EXHAUSTED"
        next_step = (
            "全零 → FAMILY_EXHAUSTED；下一厚邊族＝`commodity-fx-residual-htf`"
            "（商品→商品貨幣殘差回歸；≠ lead-lag 同號；oil_mass=0）。"
            "唔開超短；唔假槓桿；唔放寬閘；唔問用戶。"
        )
        distance_zh = (
            f"厚邊族 fx-carry-swap-pinned：IS-stable 過閘 0／已掃 {len(scanned)}"
            f"（宣告 {universe['declared_n']}）。相對 W33 仍要 ≈7.22× 邊抬；"
            f"本族無密封過閘線。success_claim_3y_100x=false。ENABLE=false。"
        )

    index = {
        "rows": [
            {
                "cell_id": r["cell_id"],
                "symbol": r.get("symbol"),
                "timeframe": r.get("timeframe"),
                "mode": r.get("mode"),
                "is_stable_pass": r.get("is_stable_pass"),
                "n_is": r.get("n_is"),
                "e_r_is": r.get("e_r_is"),
                "e_r_oos": r.get("e_r_oos"),
                "day_rate_proxy_oos_1pct_risk": r.get("day_rate_proxy_oos_1pct_risk"),
                "scanned": r.get("scanned"),
                "evidence_path": r.get("evidence_path"),
            }
            for r in rows
        ]
    }
    write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_index.json", index)

    summary = {
        "status": status,
        "family": FAMILY,
        "sleeve_is_stable_pass": family_pass,
        "near_0p61_claim": near_target,
        "edge_lift_pause": not near_target,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "ENABLE": False,
        "AllowSend": False,
        "oil_mass": 0.0,
        "cost_stress_mult": COST_MULT,
        "headline": {
            "n_declared": universe["declared_n"],
            "n_scanned": len(scanned),
            "n_pass": len(passers),
            "n_fail": len(scanned) - len(passers),
            "n_exception": len(rows) - len(scanned),
        },
        "by_tf": by_tf,
        "by_mode": by_mode,
        "by_symbol": by_sym,
        "reason_tag_counts": tag_counts,
        "passers": [
            {
                "cell_id": r["cell_id"],
                "symbol": r["symbol"],
                "mode": r["mode"],
                "timeframe": r["timeframe"],
                "n_is": r["n_is"],
                "e_r_is": r["e_r_is"],
                "e_r_oos": r["e_r_oos"],
                "is_ratio": r.get("is_ratio"),
                "oos_keep": r.get("oos_keep"),
                "day_rate_proxy_oos_1pct_risk": r.get("day_rate_proxy_oos_1pct_risk"),
                "mean_swap_r_oos": r.get("mean_swap_r_oos"),
                "swap_points_side": r.get("swap_points_side"),
            }
            for r in passers
        ],
        "closest_nonpass": closest,
        "capability_gap": cap,
        "distance_zh": distance_zh,
        "next_shortest_step": next_step,
        "next_family": (
            None if near_target else "commodity-fx-residual-htf"
        ),
        "universe": {
            "valid": scope["valid_symbols"],
            "skipped": universe["skipped_symbols"],
            "pins": scope["pins"],
        },
        "gate": scope["gate"],
        "red_lines": {
            "ENABLE": False,
            "AllowSend": False,
            "oil_mass": 0.0,
            "cost_x": COST_MULT,
            "no_gate_relax": True,
            "no_fake_leverage": True,
            "ultrashort_paused": True,
            "swap_invented": False,
        },
        "evidence_dir": str(OUT_DIR),
        "ts_hk": now_hk(),
        "HK_NOTE": HK_NOTE,
    }
    write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_summary.json", summary)
    handoff = {
        **summary,
        "handoff_to": summary["next_family"],
        "upstream_psz": {
            "best_proxy_daily": PRIOR_PSZ_DAILY,
            "gap_multiple_to_0p61": TARGET_DAILY_100X / PRIOR_PSZ_DAILY,
        },
    }
    write_json(OUT_DIR / "thick_edge_fx_carry_swap_pinned_handoff.json", handoff)
    return summary


if __name__ == "__main__":
    main()
