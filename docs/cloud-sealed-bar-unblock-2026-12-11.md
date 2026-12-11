# 雲端密封 bar 解阻清查 — 2026-12-11

整理時間：2026-12-11 15:10（香港時間 UTC+8）  
Tracker：**AC-427**（父 **AC-131**；對齊 **AC-417** CTCRC／PR#336）  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；禁假跑；禁放寬閘；唔宣稱 0／24。  
可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**。

## 結論（一句）

**雲端不可重建、不可真跑 CTCRC 24 格密封。** 缺密封 Exness M5 100k npz 本體 ＋ wave2／6／9／12／19／`mt5_bars` 源碼／pyc；self-hosted＝0。PR#336 維持 `BLOCKED_SELF_HOSTED`。

---

## 1）清查結果

| 來源 | 密封 Exness M5 100k npz | wave2／6／9／12／19／`mt5_bars` | 備註 |
|---|---|---|---|
| 本 run 工作樹（PR#336 tip） | **無** | **無**（`__pycache__` 亦無對應 pyc） | `wave32…/bars/` 目錄唔存在 |
| Git LFS | **無**（無 `.gitattributes`／無 LFS 追蹤） | — | — |
| GitHub Releases | **空**（0 releases） | — | — |
| Actions artifacts | **無**（只得 Pages deploy workflow） | — | — |
| App secrets | **空** | — | 無可綁 bar 包密鑰 |
| Self-hosted workers | **0 connected** | — | 用戶離線；唔催 ENV |
| `A6COW-System` | **0 npz** | 無 a6research wave 棧 | 只有 collector／H1 export 骨架 |
| Git 歷史 blob | 僅 **US30／USTEC M5** npz ＋多市 **M1** npz；**EUR／GBP／XAU／XAG 密封 100k M5 npz 從未入庫** | **wave1–21／`mt5_bars` 從未 commit**；wave23＋曾喺 `1fb44996`（旁支）出現，**唔喺 PR#336 祖先** | 證據 JSON 只留路徑＋sha |

### 1.1 密封針（PTISRC／厚邊共用；本機路徑）

| 檔名 | bars_sha256 | git |
|---|---|---|
| `EURUSD_M5_6c37ad6319af.npz` | `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` | **缺本體** |
| `GBPUSD_M5_60a1e904aba4.npz` | `331cc5604f270785601ec4aa3e6790df3aeb29fc5f46a05680f7bb600242679a` | **缺本體** |
| `XAUUSD_M5_d9213a8896ae.npz` | `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea` | **缺本體** |
| `XAGUSD_M5_ca2670432792.npz` | `6cd1334c29e511de6de41208592d885cfefef756ae78d2fccea41e6bd40b8f27` | **缺本體** |

預期本機目錄：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars\`

### 1.2 Bootstrap 硬依賴（`_wave23_bootstrap.LOAD_ORDER`）

雲端缺：`mt5_bars_v1`、`wave2_coarse_bt_v1`、`wave6_wf_v1`、`wave9_wf_v1`、`wave12_wf_v1`、`wave19_wf_v1`（同 wave1–21 鏈）。  
文件有過本機 `.py` sha（例：`mt5_bars`／`wave2`／`wave6`／`wave9`／`wave12`／`wave19`），但 **無源碼、無 pyc 可還原路徑**。  
旁支可取回 wave23＋工具模組，**仍唔夠**跑密封屏（缺 bar loader＋WF 核）。

### 1.3 CTCRC 現況（PR#336）

- Geom：`NOT_ISOMORPHIC`（已 scaffold；唔 SKIP）  
- `screen_ran=false`；`n_scanned=0`；`n_declared=24`  
- **唔宣稱 0／24**  
- Run（本機）：`python lib/a6research/scripts/run_close_to_close_return_crosscorr_htf_v1.py`

---

## 2）最短解阻（按優先）

**唔問用戶空轉。** 用戶返機／worker 上線即執行；其餘雲端做非 bar。

### A（最短真屏）— 本機一鍵 CTCRC

本機已有密封 npz ＋ `__pycache__`／源碼時：

```powershell
cd C:\workspace\a6cow
git fetch origin
git checkout cursor/close-to-close-return-crosscorr-htf-37fa
$env:PYTHONPATH = "C:\workspace\a6cow\lib"
python lib\a6research\scripts\run_close_to_close_return_crosscorr_htf_v1.py
```

前置：`agent worker start`（self-hosted）；MT5 可唔開（`force_fetch=false`／prefer-cache）。

### B（一次解雲端）— 預製密封 bar＋runtime 包

喺本機打一個 **sha 對針** 包，推上 Git LFS／Release／App Secret（擇一），之後 cloud 可真跑：

1. 四市密封 M5 npz（上表 sha 必須吻合）  
2. `lib/a6research/__pycache__/` 內 bootstrap `LOAD_ORDER` 全套 pyc（或直接 commit 對應 `.py`）  
3. `lib/a6cost/exness_cost_params_v1.json`（已有部分喺 git）  
4. 一鍵：`scripts/cloud_sealed_ctcrc_once.sh`（checkout PR#336 tip → 解包 → `PYTHONPATH=lib` → run CTCRC）

**禁止**：用公開行情／重拉唔同窗／改 sha／放寬閘 冒充密封。

### C（遠端喚醒限制）

- Self-hosted 而家 **無法**由 cloud 遠端開機；要本機電源＋`agent worker start`。  
- 可選：本機開機腳本登入後自動 `agent worker start`（用戶自設；本輪唔催）。

---

## 3）雲端可繼續（非 bar；唔假跑）

閘唔放寬；ENABLE=false；可宣稱仍 ≈0.2782%/日。

| 類 | 可做 | 唔做 |
|---|---|---|
| 厚邊族設計 | 由已密封 JSON／PAUSE 地圖第一性原理揀下一非同構層；幾何／SKIP 書面 | 唔宣稱 0／24；唔跑假 bar |
| 能力／本金 | EquityRiskScale／紙倉路徑／日率→三年倍數算帳（鎖 PTISRC） | 唔改生產 MDD 硬閘 |
| 產品核 | W33 凍核文件、部署清單、操控台延後項 | 唔 ENABLE |
| 解阻工程 | 寫 B 包清單、sha 核對腳本、PR 更新 | 唔把 meta／M1 當密封 M5 |

**本機上線後最短隊列：** ① CTCRC 24 格（PR#336）→ ② CTCARC → ③ 其餘已 scaffold 而 `BLOCKED_SELF_HOSTED` 族按證據地圖。

---

## 4）本輪產物

| 項 | 路徑／連結 |
|---|---|
| 本檔（store） | `/cursor/stores/bc-16bb2ccb-ebc1-4f5a-993f-f30e4d36c5de/docs/cloud-sealed-bar-unblock-2026-12-11.md` |
| 本檔（repo） | `docs/cloud-sealed-bar-unblock-2026-12-11.md` |
| Evidence | `research/evidence/cloud_sealed_bar_unblock_2026_12_11/` |
| CTCRC PR | https://github.com/a6cow1631/a6cow/pull/336（仍 blocked） |

**Verdict：**`CLOUD_SEALED_UNREBUILDABLE`／維持 `BLOCKED_SELF_HOSTED`；**未**跑 24 格；**未**放寬；**ENABLE=false**。
