# 本機返機最短路徑＋autostart 備註 — 2026-12-11

整理時間：2026-12-11 16:40（香港時間 UTC+8）  
對齊：`docs/sealed-bar-lfs-pack-checklist-2026-12-11.md` · AC-440  
**ENABLE=false**；雲端唔可遠端開機。

## 一句

**返機＝電源＋`agent worker start`＋（可選）LFS 打包；之後先跑 CTCRC。** 本檔補 checklist 仍欠嘅 autostart／就緒核對缺口。

---

## 1）對照 checklist 缺口（本輪收緊）

| 項 | checklist | 本輪補 |
|---|---|---|
| 密封 npz sha 表 | ✓ | 就緒腳本再核：`check_sealed_lfs_readiness_v1.py` |
| LOAD_ORDER 模組 | ✓ | 同上；缺即列 `missing_modules` |
| `pack_sealed_bars_for_lfs.ps1` | ✓ | 仍係本機一鍵打包 |
| Git LFS track | 有指令 | 工作樹通常未設 → readiness 報 `git_lfs_track_not_configured_in_tree` |
| Autostart worker | 只一句「可選」 | **本檔＋`scripts/local_autostart_worker_notes.cmd` stub** |
| 就緒一鍵核對 | 無 | `python lib/a6research/scripts/check_sealed_lfs_readiness_v1.py` |

---

## 2）返機最短（人手）

```powershell
cd C:\workspace\a6cow
agent worker start
git fetch origin
# tip：next-mechanism 或已合併主線／CTCRC 枝
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python lib\a6research\scripts\check_sealed_lfs_readiness_v1.py
# 若 READY_FOR_CTCRC：
python lib\a6research\scripts\run_close_to_close_return_crosscorr_htf_v1.py
```

可選一次解雲端：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\pack_sealed_bars_for_lfs.ps1
# 再按 checklist §4 做 git lfs track + push／Release
```

---

## 3）Autostart（用戶自設；唔催）

Windows 登入後自動起 worker（示例；路徑按本機改）：

1. 複製 `scripts/local_autostart_worker_notes.cmd` → 開機啟動資料夾  
   (`shell:startup`)，或工作排程「登入時」。  
2. 檔內只應：`cd` 到 workspace → `agent worker start`（或 Cursor self-hosted 等效）。  
3. **唔**自動 ENABLE、**唔**自動 OrderSend、**唔**改閘。

雲端**做唔到**遠端開機；self-hosted=0 時只可推非 bar。

---

## 4）紅線

ENABLE=false；禁改密封 sha；禁公開行情頂替；禁放寬閘；禁假跑 24 格。
