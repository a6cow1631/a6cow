"""Local-return CTCRC→… queue orchestrator (Windows C:\\workspace\\a6cow).

Flow: verify sealed bars + wave runtime → CTCRC 24-cell (hard gates) →
record PASS/FAIL evidence → CTCARC → QRSARC → OTC/CTO ×{r,|r|} →
MLPTIS → HHSO. Stop on gate / integrity fail. Never ENABLE. Never fake screens.

Cloud may run --preflight-only (no bars) to seal the runbook itself.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "local_return_ctcrc_unblock_2026_12_11"
CLAIMABLE = 0.002782
TARGET = 0.00611

# Hard red lines — never relaxed by this orchestrator.
os.environ["A6COW_ENABLE"] = "false"
os.environ["A6COW_ALLOW_SEND"] = "false"
os.environ.setdefault("PYTHONPATH", str(LIB))

QUEUE: List[Dict[str, Any]] = [
    {
        "code": "CTCRC",
        "family": "close-to-close-return-crosscorr-htf",
        "script": "run_close_to_close_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_close_to_close_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_close_to_close_return_crosscorr_htf_2026_12_10",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "CTCARC",
        "family": "close-to-close-abs-return-crosscorr-htf",
        "script": "run_close_to_close_abs_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_close_to_close_abs_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_close_to_close_abs_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "QRSARC",
        "family": "quoted-relative-spread-abs-return-crosscorr-htf",
        "script": "run_quoted_relative_spread_abs_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_quoted_relative_spread_abs_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_quoted_relative_spread_abs_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "OTCRC",
        "family": "open-to-close-return-crosscorr-htf",
        "script": "run_open_to_close_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_open_to_close_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_open_to_close_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "OTCARC",
        "family": "open-to-close-abs-return-crosscorr-htf",
        "script": "run_open_to_close_abs_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_open_to_close_abs_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_open_to_close_abs_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "CTORC",
        "family": "close-to-open-return-crosscorr-htf",
        "script": "run_close_to_open_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_close_to_open_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_close_to_open_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "CTOARC",
        "family": "close-to-open-abs-return-crosscorr-htf",
        "script": "run_close_to_open_abs_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_close_to_open_abs_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_close_to_open_abs_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
    },
    {
        "code": "MLPTIS",
        "family": "multi-lag-ptis-return-crosscorr-htf",
        "script": "run_multi_lag_ptis_return_crosscorr_htf_v1.py",
        "summary_glob": "thick_edge_multi_lag_ptis_return_crosscorr_htf_*summary.json",
        "evidence_dir": "thick_edge_multi_lag_ptis_return_crosscorr_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
        "scaffold_may_unwired": True,
    },
    {
        "code": "HHSO",
        "family": "holding-horizon-cost-wall-stack-opt",
        "script": "run_holding_horizon_cost_wall_stack_opt_htf_v1.py",
        "summary_glob": "thick_edge_holding_horizon_cost_wall_stack_opt_htf_*summary.json",
        "evidence_dir": "thick_edge_holding_horizon_cost_wall_stack_opt_htf_2026_12_11",
        "n_declared_expect": 24,
        "requires_full_screen": True,
        "scaffold_may_unwired": True,
    },
]


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def write_json(path: Path, obj: Dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(h + "\n", encoding="utf-8")
    return h


def _n_declared(summary: Dict[str, Any]) -> Optional[int]:
    if summary.get("n_declared") is not None:
        return int(summary["n_declared"])
    headline = summary.get("headline") or {}
    if isinstance(headline, dict) and headline.get("n_declared") is not None:
        return int(headline["n_declared"])
    return None


def _n_scanned(summary: Dict[str, Any]) -> Optional[int]:
    if summary.get("n_scanned") is not None:
        return int(summary["n_scanned"])
    headline = summary.get("headline") or {}
    if isinstance(headline, dict) and headline.get("n_scanned") is not None:
        return int(headline["n_scanned"])
    return None


def _screen_ran(summary: Dict[str, Any]) -> bool:
    if "screen_ran" in summary:
        return bool(summary.get("screen_ran"))
    scanned = _n_scanned(summary)
    return bool(scanned and scanned > 0)


def classify_outcome(summary: Dict[str, Any], step: Dict[str, Any]) -> Tuple[str, str]:
    """Return (outcome, reason). outcome in PASS|FAIL|GATE_FAIL|BLOCKED|WIRE_FAIL."""
    status = str(summary.get("status") or "")
    if summary.get("ENABLE") is True or summary.get("AllowSend") is True:
        return "GATE_FAIL", "ENABLE_or_AllowSend_true"
    if summary.get("gate_relaxed") is True:
        return "GATE_FAIL", "gate_relaxed_true"
    if summary.get("success_claim") is True and not summary.get("success_claim_3y_100x"):
        # success_claim alone without sealed hit path is suspicious; hard rule keeps both false unless hit
        pass
    if bool(summary.get("blocked")) or "BLOCKED_SELF_HOSTED" in status:
        return "BLOCKED", "still_blocked_self_hosted_or_missing_bars"
    if not _screen_ran(summary):
        if step.get("scaffold_may_unwired"):
            return "WIRE_FAIL", "scaffold_screen_not_wired_or_screen_ran_false"
        return "GATE_FAIL", "screen_ran_false"
    expect_n = step.get("n_declared_expect")
    got_n = _n_declared(summary)
    if expect_n is not None and got_n is not None and got_n != expect_n:
        return "GATE_FAIL", f"n_declared_mismatch_want_{expect_n}_got_{got_n}"

    # Screen completed under hard gates — PASS = any IS-stable passer; FAIL = exhausted 0 pass.
    family_pass = bool(summary.get("sleeve_is_stable_pass"))
    n_pass = summary.get("n_pass")
    if n_pass is None:
        headline = summary.get("headline") or {}
        if isinstance(headline, dict):
            n_pass = headline.get("n_pass")
    if "HIT_0P61" in status or bool(summary.get("success_claim_3y_100x")):
        return "PASS", "hit_or_near_target_screen_ok"
    if family_pass or (isinstance(n_pass, int) and n_pass >= 1):
        return "PASS", "family_passers_below_or_at_target"
    if "FAMILY_EXHAUSTED" in status or "PASS_BELOW" in status:
        # PASS_BELOW without passers shouldn't happen; exhausted → FAIL record, continue
        if "FAMILY_EXHAUSTED" in status:
            return "FAIL", "family_exhausted_0_pass"
        return "PASS", "pass_below_0p61"
    if isinstance(n_pass, int) and n_pass == 0:
        return "FAIL", "zero_passers_after_screen"
    return "PASS", "screen_completed_hard_gates"


def find_summary(step: Dict[str, Any]) -> Optional[Path]:
    ev = ROOT / "research" / "evidence" / step["evidence_dir"]
    if not ev.is_dir():
        return None
    matches = sorted(ev.glob(step["summary_glob"]), key=lambda p: p.stat().st_mtime, reverse=True)
    return matches[0] if matches else None


def run_readiness() -> Dict[str, Any]:
    script = LIB / "a6research" / "scripts" / "check_sealed_lfs_readiness_v1.py"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(LIB)
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
    )
    summary_path = (
        ROOT
        / "research"
        / "evidence"
        / "sealed_lfs_readiness_2026_12_11"
        / "sealed_lfs_readiness_summary.json"
    )
    payload: Dict[str, Any] = {}
    if summary_path.is_file():
        payload = json.loads(summary_path.read_text(encoding="utf-8"))
    payload["_readiness_exit"] = proc.returncode
    payload["_readiness_stdout"] = (proc.stdout or "")[-2000:]
    payload["_readiness_stderr"] = (proc.stderr or "")[-2000:]
    return payload


def run_family(step: Dict[str, Any]) -> Dict[str, Any]:
    script = LIB / "a6research" / "scripts" / step["script"]
    if not script.is_file():
        return {
            "code": step["code"],
            "outcome": "GATE_FAIL",
            "reason": "runner_script_missing",
            "script": str(script),
        }
    env = os.environ.copy()
    env["PYTHONPATH"] = str(LIB)
    env["A6COW_ENABLE"] = "false"
    env["A6COW_ALLOW_SEND"] = "false"
    log_path = OUT / "logs" / f"{step['code']}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    # Force UTF-8 pipe decode — Windows cp950 chokes on box-drawing / zh in runner logs.
    env.setdefault("PYTHONIOENCODING", "utf-8")
    env.setdefault("PYTHONUTF8", "1")
    try:
        proc = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=None,
        )
    except Exception as exc:  # noqa: BLE001 — record and stop; never fake
        log_path.write_text(f"EXCEPTION\n{exc}\n", encoding="utf-8")
        return {
            "code": step["code"],
            "family": step["family"],
            "outcome": "WIRE_FAIL" if step.get("scaffold_may_unwired") else "GATE_FAIL",
            "reason": f"runner_exception:{type(exc).__name__}:{exc}",
            "script": str(script),
        }

    log_path.write_text(
        f"exit={proc.returncode}\n--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}\n",
        encoding="utf-8",
    )
    # Runner exit codes often encode success_claim_3y_100x — ignore for queue continue.
    # Integrity is decided from summary JSON only.
    summary_path = find_summary(step)
    if summary_path is None or not summary_path.is_file():
        err_tail = (proc.stderr or proc.stdout or "")[-800:]
        wireish = step.get("scaffold_may_unwired") or "not wired" in err_tail.lower()
        return {
            "code": step["code"],
            "family": step["family"],
            "outcome": "WIRE_FAIL" if wireish else "GATE_FAIL",
            "reason": "summary_missing_after_run",
            "runner_exit": proc.returncode,
            "log": str(log_path),
            "stderr_tail": err_tail,
        }
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    outcome, reason = classify_outcome(summary, step)
    return {
        "code": step["code"],
        "family": step["family"],
        "outcome": outcome,
        "reason": reason,
        "runner_exit": proc.returncode,
        "status": summary.get("status"),
        "screen_ran": _screen_ran(summary),
        "n_declared": _n_declared(summary),
        "n_scanned": _n_scanned(summary),
        "n_pass": summary.get("n_pass")
        if summary.get("n_pass") is not None
        else (summary.get("headline") or {}).get("n_pass"),
        "ENABLE": summary.get("ENABLE"),
        "gate_relaxed": summary.get("gate_relaxed"),
        "success_claim": summary.get("success_claim"),
        "success_claim_3y_100x": summary.get("success_claim_3y_100x"),
        "summary_path": str(summary_path),
        "log": str(log_path),
    }


def preflight_pack() -> Dict[str, Any]:
    """Cloud-safe: seal runbook presence without claiming a 24-cell screen."""
    scripts_ok = []
    for step in QUEUE:
        p = LIB / "a6research" / "scripts" / step["script"]
        scripts_ok.append({"code": step["code"], "script": step["script"], "present": p.is_file()})
    pack_ps1 = (ROOT / "scripts" / "pack_sealed_bars_for_lfs.ps1").is_file()
    queue_ps1 = (ROOT / "scripts" / "local_return_ctcrc_queue.ps1").is_file()
    queue_cmd = (ROOT / "scripts" / "local_return_ctcrc_queue.cmd").is_file()
    queue_sh = (ROOT / "scripts" / "local_return_ctcrc_queue.sh").is_file()
    gitattributes = ROOT / ".gitattributes"
    lfs_ok = False
    if gitattributes.is_file():
        txt = gitattributes.read_text(encoding="utf-8", errors="ignore")
        lfs_ok = "sealed_cloud_pack" in txt and "filter=lfs" in txt
    readiness = run_readiness()
    return {
        "kind": "local_return_ctcrc_queue_preflight",
        "status": "RUNBOOK_SEALED_AWAITING_LOCAL_BARS",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "cloud_ops_day_rate_headroom": 0,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "queue": [{"code": s["code"], "family": s["family"]} for s in QUEUE],
        "runners_present": scripts_ok,
        "all_runners_present": all(r["present"] for r in scripts_ok),
        "pack_script_ps1": pack_ps1,
        "queue_ps1": queue_ps1,
        "queue_cmd": queue_cmd,
        "queue_sh": queue_sh,
        "git_lfs_track_configured": lfs_ok,
        "ready_for_ctcrc_local": bool(readiness.get("ready_for_ctcrc_local")),
        "readiness_gaps": readiness.get("gaps") or [],
        "missing_modules": readiness.get("missing_modules") or [],
        "note_zh": (
            "雲端運維殼日率抬升空間＝0×；本 runbook 只解阻本機密封屏。"
            "缺密封 bar／wave 時唔假跑 24 格。"
        ),
        "ts_hk": now_hk(),
    }


def main(argv: Optional[List[str]] = None) -> Dict[str, Any]:
    args = list(argv if argv is not None else sys.argv[1:])
    preflight_only = "--preflight-only" in args
    OUT.mkdir(parents=True, exist_ok=True)

    if preflight_only:
        summary = preflight_pack()
        sha = write_json(OUT / "local_return_ctcrc_queue_summary.json", summary)
        write_json(
            OUT / "local_return_ctcrc_queue_handoff.json",
            {
                "status": summary["status"],
                "cloud_ops_day_rate_headroom": 0,
                "ready_for_ctcrc_local": summary["ready_for_ctcrc_local"],
                "gaps": summary["readiness_gaps"],
                "summary_sha256": sha,
                "ts_hk": now_hk(),
            },
        )
        print(json.dumps({k: summary[k] for k in ("status", "ready_for_ctcrc_local", "readiness_gaps", "cloud_ops_day_rate_headroom")}, indent=2))
        return summary

    readiness = run_readiness()
    steps_out: List[Dict[str, Any]] = []
    stop_reason: Optional[str] = None
    final_status = "QUEUE_COMPLETE"

    if not readiness.get("ready_for_ctcrc_local"):
        final_status = "STOPPED_PRECONDITION"
        stop_reason = "sealed_bars_or_wave_runtime_not_ready"
        summary = {
            "kind": "local_return_ctcrc_queue",
            "status": final_status,
            "stop_reason": stop_reason,
            "ENABLE": False,
            "AllowSend": False,
            "fake_24_cell": False,
            "gate_relaxed": False,
            "success_claim": False,
            "success_claim_3y_100x": False,
            "cloud_ops_day_rate_headroom": 0,
            "claimable_holds_ptisrc": CLAIMABLE,
            "readiness": {
                "status": readiness.get("status"),
                "gaps": readiness.get("gaps"),
                "missing_modules": readiness.get("missing_modules"),
                "ready_for_ctcrc_local": False,
            },
            "steps": [],
            "queue_codes": [s["code"] for s in QUEUE],
            "ts_hk": now_hk(),
            "headline_zh": (
                "本機密封 bar／wave 未就緒 → 隊列停喺前置核對；"
                "唔假跑 24 格。可宣稱維持 ≈0.2782%/日。"
                "雲端運維殼日率抬升空間＝0×。"
            ),
        }
        sha = write_json(OUT / "local_return_ctcrc_queue_summary.json", summary)
        write_json(
            OUT / "local_return_ctcrc_queue_handoff.json",
            {
                "status": final_status,
                "stop_reason": stop_reason,
                "summary_sha256": sha,
                "ts_hk": now_hk(),
            },
        )
        print(json.dumps({"status": final_status, "stop_reason": stop_reason, "gaps": readiness.get("gaps")}, indent=2))
        raise SystemExit(2)

    for step in QUEUE:
        row = run_family(step)
        steps_out.append(row)
        write_json(OUT / f"step_{step['code']}.json", row)
        outcome = row.get("outcome")
        if outcome in ("GATE_FAIL", "BLOCKED", "WIRE_FAIL"):
            final_status = f"STOPPED_{outcome}"
            stop_reason = f"{step['code']}:{row.get('reason')}"
            break
        # PASS or FAIL of edge search → record and continue
        continue

    if final_status == "QUEUE_COMPLETE":
        stop_reason = None

    summary = {
        "kind": "local_return_ctcrc_queue",
        "status": final_status,
        "stop_reason": stop_reason,
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "success_claim": False,
        "success_claim_3y_100x": False,
        "cloud_ops_day_rate_headroom": 0,
        "claimable_holds_ptisrc": CLAIMABLE,
        "target_0p61": TARGET,
        "gap_x": round(TARGET / CLAIMABLE, 2),
        "steps": steps_out,
        "completed_codes": [s["code"] for s in steps_out if s.get("outcome") in ("PASS", "FAIL")],
        "ts_hk": now_hk(),
        "headline_zh": (
            f"本地返機 CTCRC 隊列狀態＝{final_status}；"
            f"停因＝{stop_reason or 'none'}；"
            "閘唔放寬；ENABLE=false；可宣稱維持 ≈0.2782%/日；"
            "雲端運維殼日率抬升空間＝0×——下一真抬邊要本機密封 bar。"
        ),
        "red_lines": {
            "ENABLE_false": True,
            "AllowSend_false": True,
            "no_gate_relax": True,
            "no_fake_24_cell": True,
            "success_claim_false": True,
        },
    }
    sha = write_json(OUT / "local_return_ctcrc_queue_summary.json", summary)
    write_json(
        OUT / "local_return_ctcrc_queue_handoff.json",
        {
            "status": final_status,
            "stop_reason": stop_reason,
            "completed_codes": summary["completed_codes"],
            "cloud_ops_day_rate_headroom": 0,
            "summary_sha256": sha,
            "ts_hk": now_hk(),
        },
    )
    print(
        json.dumps(
            {
                "status": final_status,
                "stop_reason": stop_reason,
                "completed_codes": summary["completed_codes"],
                "cloud_ops_day_rate_headroom": 0,
            },
            indent=2,
        )
    )
    if final_status != "QUEUE_COMPLETE":
        raise SystemExit(2)
    return summary


if __name__ == "__main__":
    main()
