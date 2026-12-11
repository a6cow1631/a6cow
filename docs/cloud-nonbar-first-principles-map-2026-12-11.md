# 雲端非 bar 第一性原理地圖＋SKIP 批量 — 2026-12-11

整理時間：2026-12-11 15:20（香港時間 UTC+8）  
對齊：**AC-427** 解阻後雲端續工；父 **AC-131**  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**禁假跑 24 格**；可宣稱維持 **PTISRC ≈0.2782%/日**；距 0.61% ≈ **2.20×**。

## 一句

**古典 HL／log-range 格已閉合 → 再批量 SKIP 6 個同構族（唔開格）。** 本機上線先跑 CTCRC 隊列；屏後第一性原理下一層＝多滯後 PTIS／過閘袖存活權重／特徵交互／持倉期成本牆疊優——**唔**重開已 PAUSE 微結構格。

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

| 優先 | 族／工包 | 點解唔同構 | 要 bar？ |
|---:|---|---|---|
| 1 | `multi-lag-ptis-return-crosscorr-htf` | ≠ lag-1 PTISRC；測 lag≥2／衰減 | 要 |
| 2 | `pass-below-sleeve-reweight-survivability-htf` | 打唔死小強：回撤條件權重／復原；≠ 新 σ | 要 |
| 3 | `feature-interaction-ptis-x-ctc-htf` | 雙特徵交互；僅 CTC 真屏後 | 要 |
| 4 | `holding-horizon-cost-wall-stack-opt` | 持倉期／成本牆疊優；≠ 重開 holding-cost-wall 微變；**scaffold 已上（HHSO；BLOCKED）** | 要 |

**禁：** 重開 preferences 內所有 `*_PAUSE`；禁假槓桿抬日％；禁把 SKIP 當 0／24。

---

## 4）雲端同時推進（無 bar）

| 產物 | 路徑 |
|---|---|
| 本地圖 | `docs/cloud-nonbar-first-principles-map-2026-12-11.md` |
| 細本 ERS 紙推 | `docs/equity-risk-scale-small-capital-paper-2026-12-11.md` |
| LFS 預製包清單 | `docs/sealed-bar-lfs-pack-checklist-2026-12-11.md` |
| 交易大腦 S0→S5 中樞對齊 | `docs/trading-brain-minimal-hub-s0-s5-2026-12-11.md` |
| Evidence | `research/evidence/cloud_nonbar_map_pack_2026_12_11/` |

---

## 5）紅線

ENABLE=false；唔假跑；唔放寬閘；可宣稱維持 ≈0.2782%/日；`success_claim_3y_100x=false`。
