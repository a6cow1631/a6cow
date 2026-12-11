# 雲端非 bar 第一性原理地圖＋SKIP 批量 — 2026-12-11

整理時間：2026-12-11 17:05（香港時間 UTC+8）  
對齊：**AC-427** → **AC-440** L2 → **AC-441** L3 → **AC-443** L4 → **AC-444** L4b；父 **AC-131**  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**禁假跑 24 格**；可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**。

## 一句

**古典 HL／log-range 格已閉合 → L1／L2／L3／L4 已鎖 → 本輪 L4b＝VSHC／CMHG（scaffold＋煙測）；同構表親繼續 SKIP、唔重開 PAUSE。** 本機上線先跑 CTCRC 隊列；**唔**假抬日率。

---

## 1）格狀態總覽

| 狀態 | 含義 | 雲端可做 |
|---|---|---|
| `FAMILY_EXHAUSTED`／`*_PAUSE` | 已真屏 0／24 或未達 0.61% | 只讀地圖；禁重開 |
| `FAMILY_SKIPPED_ISOMORPHIC` | 幾何同構；唔開格 | **可批量 SKIP** |
| `BLOCKED_SELF_HOSTED` | scaffold／geom 已證 ≠；欠密封 bar | 等本機／LFS 包 |
| 未開非同構 | 第一性原理候選 | 可書面鎖名；真屏要 bar |

### 1.1 已閉合：古典 HL／log-range 格

- QRSRC／QRSARC 路徑＋Parkinson／ABD（×r／×|r|）已 SKIP≅  
- GK／YZ／RS／Meilijson 全格已 PAUSE（含 OC／overnight 項；**≠** 純 HL）  
- CTC／OTC／CTO ×{r,|r|}＝**NOT_ISOMORPHIC** 但全部 `BLOCKED_SELF_HOSTED`

### 1.2 本輪批量 SKIP（幾何；未跑 24 格；唔宣稱 0／24）

| 族 | 碼 | ≅ | σ |
|---|---|---|---|
| `hl-range-return-crosscorr-htf` | HLRC | QRSRC | `(H−L)/M × r` |
| `hl-range-abs-return-crosscorr-htf` | HLARC | QRSARC | `(H−L)/M × \|r\|` |
| `log-hl-range-return-crosscorr-htf` | LHLRC | Parkinson≅ABD≅QRSRC | `ln(H/L)×r`（正尺度） |
| `log-hl-range-abs-return-crosscorr-htf` | LHLARC | PARKARC≅ABDARC≅QRSARC | `ln(H/L)×\|r\|` |
| `garman-klass-oc-free-hl-only-return-crosscorr-htf` | GKHLRC | Parkinson≅QRSRC | 去掉 OC 後 GK→`ln(H/L)` 正尺度 |
| `garman-klass-oc-free-hl-only-abs-return-crosscorr-htf` | GKHARC | PARKARC≅QRSARC | 同上 ×\|r\| |

標記檔：`docs/HL_RANGE_*_SKIP`、`docs/LOG_HL_RANGE_*_SKIP`、`docs/GARMAN_KLASS_OC_FREE_HL_ONLY_*_SKIP`。

**規則：** 任何對已 SKIP／PAUSE 特徵做正仿射／改名／截斷同構，直接 SKIP；唔開格、唔假跑。

---

## 2）本機密封隊列（返機最短）

1. **CTCRC**（PR#336）→ 2. **CTCARC** → 3. **QRSARC** → 4–7. **OTC／CTO** ×{r,|r|}  
全部 `NOT_ISOMORPHIC`；要密封 Exness M5 100k＋wave runtime。詳見 `docs/sealed-bar-lfs-pack-checklist-2026-12-11.md`。

---

## 3）屏後第一性原理下一層（鎖名；未開格）

### 3.1 L1（OHLC 回報互相關隊列之後；多數已 scaffold）

| 優先 | 族／工包 | 點解唔同構 | 要 bar？ | 雲端狀態 |
|---:|---|---|---|---|
| 1 | `multi-lag-ptis-return-crosscorr-htf` | ≠ lag-1 PTISRC；測 lag≥2／衰減 | 要 | geom OK；`BLOCKED_SELF_HOSTED` |
| 2 | `pass-below-sleeve-reweight-survivability-htf` | 打唔死小強：回撤條件權重／復原；≠ 新 σ | 真屏要；煙測可用 trades | trades smoke OK |
| 3 | `feature-interaction-ptis-x-ctc-htf` | 雙特徵交互；僅 CTC 真屏後 | 要 | `FROZEN_AWAIT_CTCRC` |
| 4 | `holding-horizon-cost-wall-stack-opt` | 持倉期／成本牆疊優；≠ 重開 HCW 入場 | 要 | scaffold；`BLOCKED_SELF_HOSTED` |

### 3.2 L2（L1 之後；AC-440 鎖名＋scaffold）

| 優先 | 族／工包 | 點解唔同構 | 要 bar？ | 雲端狀態 |
|---:|---|---|---|---|
| 5 | `orthogonal-sleeve-stack-optimizer-htf`（OSSO） | 袖組合權重／corr 閘；≠ 新 σ | 多 passer 要 | scaffold＋單元測 |
| 6 | `drawdown-path-survivability-htf`（DPS） | 沉水時間×深度；≠ 峰值 MDD only | 24 情景要 | trades smoke OK |
| 7 | `edge-half-life-monitor-htf`（EHL） | 邊衰減診斷；唔 mint 日率 | 後置 | **鎖名 only** |

### 3.3 L3（L2 之後；AC-441 鎖名＋scaffold）

| 優先 | 族／工包 | 點解唔同構 | 要 bar？ | 雲端狀態 |
|---:|---|---|---|---|
| 8 | `portfolio-risk-budget-allocator-htf`（PRBA） | ≠ ERS／RVB／OSSO；濃度硬頂＋多樣性軟底 | 多 passer 要 | scaffold＋單元測 |
| 9 | `edge-decay-staleness-gate-htf`（EDSG） | ≠ 日曆 PAUSE；EHL 可行動閘 | 密封 OOS 要 | scaffold＋單元測 |
| 10 | `execution-cost-wall-adaptive-htf`（ECWA） | ≠ HCW 入場；≠ HHSO 持倉期 | 密封成交要 | scaffold＋單元測 |
| 11 | `cockroach-equity-band-transition-s0-s1-htf`（CEBT） | ≠ 1k ERS 階梯；S0↔S1 滯後 dry-run | 真帳戶要 | dry-run 煙測 OK |

### 3.4 L4（L3 之後；AC-443 鎖名＋scaffold）

| 優先 | 族／工包 | 點解唔同構 | 要 bar？ | 雲端狀態 |
|---:|---|---|---|---|
| 12 | `session-order-risk-sequencer-htf`（SORS） | ≠ SESSION_RANGE_PAUSE 入場；≠ PRBA／schedule shell | 密封多時段要 | scaffold＋單元測 |
| 13 | `kill-switch-ladder-dryrun-htf`（KSLD） | ≠ ERS／hub DD ladder；ops halt intents | 真運維要 | dry-run 煙測 OK |
| 14 | `paper-soak-integrity-auditor-htf`（PSIA） | ≠ DPS／SURV／CEBT；浸泡帶故障→freeze 建議 | 真浸泡要 | smoke＋單元測 |
| 15 | `multi-source-equity-reconcile-freeze-htf`（MSER） | ≠ hub sync 改名；feed$ 對帳→RISK_FREEZE | 真多源要 | smoke＋單元測 |
| 16 | `vps-self-heal-restart-contract-htf`（VSHC） | ≠ heartbeat 改名；完整重啟契約 | VPS 本機要 | scaffold＋dry-run 煙測（AC-444） |
| 17 | `capacity-margin-headroom-gate-htf`（CMHG） | ≠ hub A／B headroom 會計；保證金容量閘 | 真帳戶要 | scaffold＋單元／煙測（AC-444） |

### 3.5 SKIP（唔開格；唔當 0／24）

| 族 | ≅ | 原因 |
|---|---|---|
| `ptis-lag1-signed-return-crosscorr-rename` | PTISRC | lag=1／正仿射（AC-440） |
| `ptis-lag1-abs-return-crosscorr-rename` | PTISARC | lag=1 ×\|r\|／正仿射（AC-440） |
| `multi-sleeve-correlation-throttle-htf` | OSSO | corr_max 准入集相同（AC-441） |
| `osso-soft-throttle-rename-htf` | OSSO | 改名／軟硬閘同構（AC-441） |
| `edge-decay-calendar-gate-htf` | THICK_EDGE_CALENDAR_PAUSE | 日曆入場重開禁（AC-441） |
| `hcw-entry-cost-wall-reopen-htf` | HCW 入場 | 禁重開；改 ECWA（AC-441） |
| `ers-day-rate-scaled-budget-htf` | fake leverage | scale≠日率宣稱路徑（AC-441） |
| `session-range-entry-reopen-htf` | SESSION_RANGE_PAUSE | 時段 range 入場重開禁（AC-443） |
| `asia-london-ny-orb-entry-rename-htf` | SESSION_RANGE_PAUSE | ORB 改名同入場族（AC-443） |
| `ers-dd-ladder-as-kill-switch-htf` | ERS／hub DD ladder | DD scale≠ops kill；改 KSLD（AC-443） |
| `self-heal-heartbeat-rename-htf` | hub heartbeat | 改名唔算新機制；VSHC 留 L4b（AC-443） |
| `hub-headroom-gap-as-day-rate-htf` | fake leverage | gap_x≠日率宣稱路徑（AC-443） |

**禁：** 重開 preferences 內所有 `*_PAUSE`；禁假槓桿抬日％；禁把 SKIP 當 0／24。

---

## 4）雲端同時推進（無 bar）

| 產物 | 路徑 |
|---|---|
| 本地圖 | `docs/cloud-nonbar-first-principles-map-2026-12-11.md` |
| 下一機制雲端推進（AC-440） | `docs/next-mechanism-cloud-push-2026-12-11.md` |
| L3 機制層 scaffold（AC-441） | `docs/l3-mechanism-cloud-scaffold-2026-12-11.md` |
| L4 機制層 scaffold（AC-443） | `docs/l4-mechanism-cloud-scaffold-2026-12-11.md` |
| **L4b VSHC／CMHG scaffold（AC-444）** | **`docs/vshc-cmhg-cloud-scaffold-2026-12-11.md`** |
| 細本 ERS 紙推 | `docs/equity-risk-scale-small-capital-paper-2026-12-11.md` |
| LFS 預製包清單 | `docs/sealed-bar-lfs-pack-checklist-2026-12-11.md` |
| 返機＋autostart | `docs/local-return-to-run-autostart-2026-12-11.md` |
| 交易大腦 S0→S5 中樞對齊 | `docs/trading-brain-minimal-hub-s0-s5-2026-12-11.md` |
| Evidence | `…/l4_mechanism_cloud_pack_…`／`l4b_vshc_cmhg_cloud_pack_2026_12_11/` |

---

## 5）紅線

ENABLE=false；唔假跑；唔放寬閘；可宣稱維持 ≈0.2782%/日；`success_claim_3y_100x=false`。
