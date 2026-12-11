# 本機返機 CTCRC 解阻劇本 — 2026-12-11

整理時間：2026-12-11 17:00（香港時間 UTC+8）  
Tracker：**AC-445**（父 **AC-131**；接 **AC-444／PR#363** tip）  
Branch：`cursor/local-return-ctcrc-runbook-92e3`（stack on PR#363）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑 24 格。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**；`success_claim*=false`。

Evidence：`research/evidence/local_return_ctcrc_unblock_2026_12_11/`  
狀態：`RUNBOOK_SEALED_AWAITING_LOCAL_BARS`（雲端無密封 bar；劇本可執行）

---

## 一句人話

**雲端再加運維殼＝0× 抬日率。** 返機後只要 `agent worker start` → 一條命令跑密封核對＋CTCRC 24 格硬閘＋後續隊列；PASS／FAIL 都留證；閘壞就停；**永遠唔 ENABLE**。

---

## 0）硬結論（必讀）

| 項 | 值 |
|---|---|
| 雲端運維殼日率抬升空間 | **0× more**（L2–L4b 已收口；再加殼唔抬邊） |
| 下一真抬邊 | **本機密封 Exness M5 100k＋wave runtime → CTCRC 隊列** |
| 可宣稱 | **≈0.2782%/日**（唔郁） |
| ENABLE／AllowSend | **false** |
| success_claim* | **false** |
| 假跑 24 格 | **禁止** |

---

## 1）返機最短（複製即跑）

本機路徑：`C:\workspace\a6cow`

```powershell
cd C:\workspace\a6cow
agent worker start
git fetch origin
git checkout cursor/local-return-ctcrc-runbook-92e3
# 或：已合併主線／stack tip 之後用主線

powershell -ExecutionPolicy Bypass -File .\scripts\local_return_ctcrc_queue.ps1
```

等價：

```cmd
cd /d C:\workspace\a6cow
scripts\local_return_ctcrc_queue.cmd
```

或（Git Bash／WSL；本機仍以 ps1 為準）：

```bash
cd /c/workspace/a6cow
bash scripts/local_return_ctcrc_queue.sh
```

腳本會自動：

1. 核對四市密封 M5 sha ＋ wave `LOAD_ORDER`（`.py`／`.pyc`）  
2. 跑 **CTCRC** 24 格（硬閘；唔放寬）  
3. 無論 PASS／FAIL 寫證據 → 跟住 **CTCARC → QRSARC → OTCRC → OTCARC → CTORC → CTOARC → MLPTIS → HHSO**  
4. **閘壞／仍 BLOCKED／screen_ran=false／ENABLE 被開** → 立即停  
5. 全程 `ENABLE=false`；唔會 OrderSend

---

## 2）隊列順序（唔改）

| # | 碼 | Runner |
|---:|---|---|
| 1 | CTCRC | `lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py` |
| 2 | CTCARC | `run_close_to_close_abs_return_crosscorr_htf_v1.py` |
| 3 | QRSARC | `run_quoted_relative_spread_abs_return_crosscorr_htf_v1.py` |
| 4 | OTCRC | `run_open_to_close_return_crosscorr_htf_v1.py` |
| 5 | OTCARC | `run_open_to_close_abs_return_crosscorr_htf_v1.py` |
| 6 | CTORC | `run_close_to_open_return_crosscorr_htf_v1.py` |
| 7 | CTOARC | `run_close_to_open_abs_return_crosscorr_htf_v1.py` |
| 8 | MLPTIS | `run_multi_lag_ptis_return_crosscorr_htf_v1.py` |
| 9 | HHSO | `run_holding_horizon_cost_wall_stack_opt_htf_v1.py` |

**結果解讀：**

- `PASS`／`FAIL`（有掃完 24 格、硬閘完好）→ **記錄證據，繼續下一族**  
- `GATE_FAIL`／`BLOCKED`／`WIRE_FAIL` → **停**（唔放寬、唔跳過、唔假填）

注意：MLPTIS／HHSO 現時 scaffold 喺「有 bar 但未接全屏」時會 `WIRE_FAIL` 停——正確；唔好改 runner 去假跑。

---

## 3）密封 bar 針（唔准改）

目錄：`research\evidence\wave32_nonoil_2026_12_09\bars\`

| 檔 | sha256 |
|---|---|
| `EURUSD_M5_6c37ad6319af.npz` | `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` |
| `GBPUSD_M5_60a1e904aba4.npz` | `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a` |
| `XAUUSD_M5_d9213a8896ae.npz` | `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea` |
| `XAGUSD_M5_ca2670432792.npz` | `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27` |

Wave：`_wave23_bootstrap.LOAD_ORDER` 全套（見 checklist）。成本：`lib\a6cost\exness_cost_params_v1.json`。

---

## 4）可選：一次打 LFS 包（解雲端）

```powershell
cd C:\workspace\a6cow
powershell -ExecutionPolicy Bypass -File .\scripts\pack_sealed_bars_for_lfs.ps1
```

`.gitattributes` **已** track `research/evidence/sealed_cloud_pack_*/**/*.{npz,pyc,tgz,meta.json}`。之後：

```powershell
git add .gitattributes research/evidence/sealed_cloud_pack_*
git commit -m "chore: sealed Exness M5 100k + wave runtime pack for cloud CTCRC"
git push -u origin HEAD
```

---

## 5）LFS／劇本就緒缺口（本輪收口）

| 缺口 | 狀態 |
|---|---|
| `git_lfs_track_not_configured_in_tree` | **已關**（加入 `.gitattributes`） |
| pack／autostart／checklist | 已有；autostart 指向本隊列 |
| 本機解阻一鍵腳本 | **已加** `local_return_ctcrc_queue.{ps1,cmd,sh}` ＋ orchestrator |
| 密封 npz／wave pyc 本體 | **仍本機 only**（雲端唔可以造；唔用公開行情頂替） |

核對：

```powershell
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python lib\a6research\scripts\check_sealed_lfs_readiness_v1.py
# 期望本機：READY_FOR_CTCRC；雲端：local_only_gaps 有 bar／wave，tree_config_ready=true
```

雲端預檢（唔假跑）：

```bash
PYTHONPATH=lib python3 lib/a6research/scripts/run_local_return_ctcrc_queue_v1.py --preflight-only
```

---

## 6）證據路徑

| 產物 | 路徑 |
|---|---|
| 隊列 summary／handoff | `research/evidence/local_return_ctcrc_unblock_2026_12_11/` |
| 每步 log | `…/logs/{CTCRC,CTCARC,…}.log` |
| 各族原屏 | `research/evidence/thick_edge_*`（各 runner 自寫） |
| 就緒核對 | `research/evidence/sealed_lfs_readiness_2026_12_11/` |

---

## 7）紅線

- 唔 ENABLE；唔 OrderSend  
- 唔放寬閘；唔改密封 sha  
- 唔用 Dukascopy／公開 CSV／重拉唔同窗頂替  
- 唔宣稱 0／24 而未真屏  
- 唔把雲端運維殼當日率抬升  
- `success_claim*=false` 直至另票密封抗壓

---

## 8）三句收束

1. **雲端運維日率空間＝0×**；再 scaffold 唔抬邊。  
2. 返機一鍵：`scripts\local_return_ctcrc_queue.ps1`（核對→CTCRC→隊列；閘壞即停）。  
3. **下一真抬邊＝本機密封 bar 真屏**；可宣稱仍 ≈0.2782%/日。
