# 密封 bar＋runtime 預製包清單（返機一次上傳 LFS）— 2026-12-11

整理時間：2026-12-11 15:20（香港時間 UTC+8）  
目的：用戶返機後 **一次** 打好 sha 對針包 → Git LFS／Release，之後 cloud 可真跑 CTCRC；**唔**用公開行情冒充密封。  
**ENABLE=false**；禁改 sha；禁放寬閘。

---

## 1）必收：密封 M5 100k npz（四市）

本機目錄：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars\`

| 檔名 | 必備 sha256 |
|---|---|
| `EURUSD_M5_6c37ad6319af.npz` | `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` |
| `GBPUSD_M5_60a1e904aba4.npz` | `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a` |
| `XAUUSD_M5_d9213a8896ae.npz` | `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea` |
| `XAGUSD_M5_ca2670432792.npz` | `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27` |

可選一併打包：同目錄 `*.meta.json`（方便 provenance）。

---

## 2）必收：bootstrap runtime（pyc 或 .py）

`_wave23_bootstrap.LOAD_ORDER` 全套（缺一不可）：

`mt5_bars_v1` · `cost_screen_v1` · `wave1_registry` · `wave2_coarse_bt_v1` · `wave3_iterate_v1` · `wave4_robust_v1` · `wave5_revise_v1` · `wave6_wf_v1` · `wave7_wf_v1` · `wave8_wf_v1` · `wave9_wf_v1` · `wave10_wf_v1` · `wave11_wf_v1` · `wave12_wf_v1` · `wave13_wf_v1` · `wave14_combo_v1` · `wave15_limit_grid_v1` · `wave16_champ_combo_v1` · `wave17_wf_v1` · `wave18_4line_combo_v1` · `wave19_wf_v1` · `wave20_5line_combo_v1` · `wave21_limit_grid_v1`

路徑優先：

1. `C:\workspace\a6cow\lib\a6research\<name>.py`（有源碼更好）  
2. 否則 `C:\workspace\a6cow\lib\a6research\__pycache__\<name>.cpython-*.pyc`

另建議：`wave23_er_push_v1`／`wave33_is_stable_v1`／`wave34_family_strats_v1`（CTCRC import；旁支可補，本機通常已有）。

成本：`C:\workspace\a6cow\lib\a6cost\exness_cost_params_v1.json`（git 可能已有；仍核對）。

---

## 3）一鍵打包（本機 PowerShell）

```powershell
cd C:\workspace\a6cow
git fetch origin
git checkout cursor/cloud-nonbar-map-pack-dfcb   # 或已合併主線
powershell -ExecutionPolicy Bypass -File .\scripts\pack_sealed_bars_for_lfs.ps1
```

腳本會：

1. 核對四市 npz sha（錯即 abort）  
2. 收集 LOAD_ORDER 對應 `.py`／`.pyc`  
3. 寫出 `research/evidence/sealed_cloud_pack_<date>/MANIFEST.json`＋`pack.tgz`  
4. 打印下一步 LFS 指令

---

## 4）上傳 LFS（本機）

```powershell
cd C:\workspace\a6cow
# 首次
git lfs install
git lfs track "research/evidence/sealed_cloud_pack_*/**/*.npz"
git lfs track "research/evidence/sealed_cloud_pack_*/**/*.pyc"
git lfs track "research/evidence/sealed_cloud_pack_*/**/*.tgz"
git add .gitattributes research/evidence/sealed_cloud_pack_* MANIFEST 相關檔
git commit -m "chore: sealed Exness M5 100k + wave runtime pack for cloud CTCRC"
git push -u origin HEAD
```

替代：GitHub Release 掛 `pack.tgz`（資產下載後 cloud 解壓到相同相對路徑）。

---

## 5）Cloud／本機驗收一鍵（有包之後）

```powershell
# 本機真屏（最短隊列：核對→CTCRC→CTCARC→…；閘壞即停）
powershell -ExecutionPolicy Bypass -File .\scripts\local_return_ctcrc_queue.ps1
```

單族（只 CTCRC）：

```powershell
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python lib\a6research\scripts\run_close_to_close_return_crosscorr_htf_v1.py
```

Cloud（解壓包後；路徑對齊 `wave32_nonoil_…/bars`＋`lib/a6research`）：

```bash
export PYTHONPATH=lib
python lib/a6research/scripts/run_local_return_ctcrc_queue_v1.py
# 或單族：
python lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py
```

驗收：`screen_ran=true`；`n_declared=24`；有真實 `n_scanned`；**唔**放寬閘；ENABLE=false。  
詳見：`docs/local-return-ctcrc-unblock-runbook-2026-12-11.md`。

`.gitattributes` 已 track `sealed_cloud_pack_*` 之 npz／pyc／tgz（LFS）；本機打包後直接 `git add` 即可。

---

## 6）禁止清單

- 用 Dukascopy／公開 CSV／重拉唔同窗頂替密封 sha  
- 缺 pyc 就「改寫簡化 runner」放寬閘  
- 宣稱 0／24 而未真屏  
- 遠端喚醒離線 PC（做唔到；只可本機 `agent worker start`）
