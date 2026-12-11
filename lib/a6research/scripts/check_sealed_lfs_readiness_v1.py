"""Cloud/local readiness check vs sealed-bar-lfs-pack-checklist (no fake bars).

Reports gaps for: sealed M5 npz sha, wave LOAD_ORDER modules, pack script,
autostart notes. Never relaxes gates; never invents screen results.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[3]
HK = timezone(timedelta(hours=8))
OUT = ROOT / "research" / "evidence" / "sealed_lfs_readiness_2026_12_11"

SEALED = {
    "EURUSD_M5_6c37ad6319af.npz": (
        "d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12"
    ),
    "GBPUSD_M5_60a1e904aba4.npz": (
        "331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a"
    ),
    "XAUUSD_M5_d9213a8896ae.npz": (
        "81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea"
    ),
    "XAGUSD_M5_ca2670432792.npz": (
        "6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27"
    ),
}

LOAD_ORDER = [
    "mt5_bars_v1",
    "cost_screen_v1",
    "wave1_registry",
    "wave2_coarse_bt_v1",
    "wave3_iterate_v1",
    "wave4_robust_v1",
    "wave5_revise_v1",
    "wave6_wf_v1",
    "wave7_wf_v1",
    "wave8_wf_v1",
    "wave9_wf_v1",
    "wave10_wf_v1",
    "wave11_wf_v1",
    "wave12_wf_v1",
    "wave13_wf_v1",
    "wave14_combo_v1",
    "wave15_limit_grid_v1",
    "wave16_champ_combo_v1",
    "wave17_wf_v1",
    "wave18_4line_combo_v1",
    "wave19_wf_v1",
    "wave20_5line_combo_v1",
    "wave21_limit_grid_v1",
    "wave23_er_push_v1",
    "wave33_is_stable_v1",
    "wave34_family_strats_v1",
    "_wave23_bootstrap",
]


def now_hk() -> str:
    return datetime.now(HK).strftime("%Y-%m-%d %H:%M:%S")


def write_json(path: Path, obj: Dict[str, Any]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, indent=2, ensure_ascii=False) + "\n"
    path.write_text(raw, encoding="utf-8")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(path.suffix + ".sha256").write_text(h + "\n")
    return h


def module_present(name: str) -> Dict[str, Any]:
    a6r = ROOT / "lib" / "a6research"
    py = a6r / f"{name}.py"
    py_scripts = a6r / "scripts" / f"{name}.py"
    cache = a6r / "__pycache__"
    pycs = list(cache.glob(f"{name}.cpython-*.pyc")) if cache.is_dir() else []
    ok = py.is_file() or py_scripts.is_file() or bool(pycs)
    return {
        "module": name,
        "ok": ok,
        "py": py.is_file(),
        "py_scripts": py_scripts.is_file(),
        "pyc_count": len(pycs),
    }


def check_bars() -> List[Dict[str, Any]]:
    bars = ROOT / "research" / "evidence" / "wave32_nonoil_2026_12_09" / "bars"
    rows: List[Dict[str, Any]] = []
    for name, want in SEALED.items():
        path = bars / name
        if not path.is_file():
            rows.append(
                {
                    "file": name,
                    "present": False,
                    "sha_ok": False,
                    "want_sha256": want,
                    "got_sha256": None,
                }
            )
            continue
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append(
            {
                "file": name,
                "present": True,
                "sha_ok": got == want,
                "want_sha256": want,
                "got_sha256": got,
            }
        )
    return rows


def main() -> Dict[str, Any]:
    bars = check_bars()
    mods = [module_present(n) for n in LOAD_ORDER]
    pack_ps1 = (ROOT / "scripts" / "pack_sealed_bars_for_lfs.ps1").is_file()
    checklist = (ROOT / "docs" / "sealed-bar-lfs-pack-checklist-2026-12-11.md").is_file()
    autostart_notes = (
        ROOT / "docs" / "local-return-to-run-autostart-2026-12-11.md"
    ).is_file()
    autostart_cmd = (ROOT / "scripts" / "local_autostart_worker_notes.cmd").is_file()
    queue_ps1 = (ROOT / "scripts" / "local_return_ctcrc_queue.ps1").is_file()
    queue_cmd = (ROOT / "scripts" / "local_return_ctcrc_queue.cmd").is_file()
    queue_runner = (
        ROOT / "lib" / "a6research" / "scripts" / "run_local_return_ctcrc_queue_v1.py"
    ).is_file()
    runbook_doc = (
        ROOT / "docs" / "local-return-ctcrc-unblock-runbook-2026-12-11.md"
    ).is_file()
    gitattributes = ROOT / ".gitattributes"
    lfs_tracked = False
    if gitattributes.is_file():
        txt = gitattributes.read_text(encoding="utf-8", errors="ignore")
        lfs_tracked = "sealed_cloud_pack" in txt and "filter=lfs" in txt

    bars_ok = all(r["present"] and r["sha_ok"] for r in bars)
    mods_ok = all(m["ok"] for m in mods)
    missing_mods = [m["module"] for m in mods if not m["ok"]]
    ready_for_ctcrc = bars_ok and mods_ok

    gaps: List[str] = []
    if not bars_ok:
        gaps.append("sealed_m5_npz_missing_or_sha_mismatch")
    if not mods_ok:
        gaps.append("wave_load_order_modules_missing")
    if not lfs_tracked:
        gaps.append("git_lfs_track_not_configured_in_tree")
    if not autostart_notes:
        gaps.append("autostart_notes_doc_missing")
    if not pack_ps1:
        gaps.append("pack_sealed_bars_for_lfs.ps1_missing")
    if not queue_ps1 or not queue_runner:
        gaps.append("local_return_ctcrc_queue_runbook_missing")
    if not runbook_doc:
        gaps.append("local_return_ctcrc_unblock_runbook_doc_missing")

    # Tree-config gaps (LFS track / runbook) vs local-only gaps (bars / wave pyc).
    tree_gaps = [
        g
        for g in gaps
        if g
        in (
            "git_lfs_track_not_configured_in_tree",
            "autostart_notes_doc_missing",
            "pack_sealed_bars_for_lfs.ps1_missing",
            "local_return_ctcrc_queue_runbook_missing",
            "local_return_ctcrc_unblock_runbook_doc_missing",
        )
    ]
    local_only_gaps = [
        g
        for g in gaps
        if g
        in (
            "sealed_m5_npz_missing_or_sha_mismatch",
            "wave_load_order_modules_missing",
        )
    ]

    summary = {
        "kind": "sealed_lfs_readiness",
        "status": "READY_FOR_CTCRC" if ready_for_ctcrc else "GAPS_REMAIN",
        "ENABLE": False,
        "AllowSend": False,
        "fake_24_cell": False,
        "gate_relaxed": False,
        "ready_for_ctcrc_local": ready_for_ctcrc,
        "bars_ok": bars_ok,
        "wave_modules_ok": mods_ok,
        "missing_modules": missing_mods,
        "bars": bars,
        "modules_ok_count": sum(1 for m in mods if m["ok"]),
        "modules_total": len(mods),
        "pack_script_ps1": pack_ps1,
        "checklist_doc": checklist,
        "autostart_notes_doc": autostart_notes,
        "autostart_cmd_stub": autostart_cmd,
        "queue_ps1": queue_ps1,
        "queue_cmd": queue_cmd,
        "queue_runner": queue_runner,
        "runbook_doc": runbook_doc,
        "git_lfs_tracked_hint": lfs_tracked,
        "gaps": gaps,
        "tree_config_gaps": tree_gaps,
        "local_only_gaps": local_only_gaps,
        "tree_config_ready": len(tree_gaps) == 0,
        "cloud_ops_day_rate_headroom": 0,
        "local_shortest_queue": [
            "agent worker start",
            "powershell -ExecutionPolicy Bypass -File .\\scripts\\local_return_ctcrc_queue.ps1",
            "# optional pack for cloud: powershell -File .\\scripts\\pack_sealed_bars_for_lfs.ps1",
        ],
        "claimable_holds_ptisrc": 0.002782,
        "docs": [
            "docs/sealed-bar-lfs-pack-checklist-2026-12-11.md",
            "docs/local-return-to-run-autostart-2026-12-11.md",
            "docs/local-return-ctcrc-unblock-runbook-2026-12-11.md",
        ],
        "ts_hk": now_hk(),
    }
    sha = write_json(OUT / "sealed_lfs_readiness_summary.json", summary)
    write_json(
        OUT / "sealed_lfs_readiness_handoff.json",
        {
            "status": summary["status"],
            "ready_for_ctcrc_local": ready_for_ctcrc,
            "gaps": gaps,
            "summary_sha256": sha,
            "ts_hk": now_hk(),
        },
    )
    return summary


if __name__ == "__main__":
    s = main()
    print(json.dumps({k: s[k] for k in ("status", "gaps", "ready_for_ctcrc_local", "missing_modules")}, indent=2))
    raise SystemExit(0 if s.get("ready_for_ctcrc_local") else 2)
