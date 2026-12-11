# PTIS×CTC 特徵交互疊加 — 設計契約 — 2026-12-11

整理時間：2026-12-11 15:35（香港時間 UTC+8）  
性質：**設計契約**（雲端書面；**未開格、未假跑**）  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。  
前置：**必須** CTCRC（PR#336）真屏完成後先開；CTC 未屏＝本契約凍結。

## 一句

**雙特徵交互：PTIS×r 高潮 ∧ CTC σ×r 高潮／淡化同向或對沖，先交集再淡化。** ≠ 單跑 PTISRC；≠ 單跑 CTCRC；≠ 權重假合併日率。

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE=false | ✓ |
| 唔放寬閘／cost×1.5／oil_mass=0 | ✓ |
| **CTC 未真屏 → 禁開本族 24 格** | ✓ |
| 禁把 PTISRC+CTCRC 日率相加冒充疊加 | ✓ |
| corr_max=0.45 袖准入仍有效 | ✓ |
| ≠ PTIS climax；≠ multi-lag PTIS（可後疊） | ✓ |

---

## 1）幾何定義（鎖名）

族名：`feature-interaction-ptis-x-ctc-htf`（碼：**PXC**）

| 符號 | 定義 |
|---|---|
| `ρ_ptis` | PTISRC 同窗 pearson（既有） |
| `ρ_ctc` | CTCRC 同窗 pearson（既有；要真屏） |
| 觸發 | `|ρ_ptis|` 同 `|ρ_ctc|` 同時 ≥ climax_mult·各自 rolling mean |
| 方向 | `sign(ρ_ptis)` 與 `sign(ρ_ctc)`：**Agree**／**Conflict**／**Both** 三模式 |
| 淡化 | 雙特徵 `|ρ|` 同時跌破 fade_frac·climax（或一強一弱規則預先鎖） |

三模式建議鎖死：

- `PxcAgreeFade`：同號高潮後雙淡化 → fade 反向  
- `PxcAgreeWith`：同號高潮後順勢  
- `PxcConflictFade`：異號高潮後以 PTIS 號為主淡化（a priori；CTC 作確認）

---

## 2）24 格（僅 CTC 真屏後）

預留：4 市 × H1／H4 × 3 模式＝24；knob 同 PTISRC／CTCRC（L／F／C／W a priori）。  
本輪**唔**宣告假 `n_scanned`。

准入疊加：須通過 IS-stable；與基底袖 corr≤0.45；主測 session_order OOS。

---

## 3）同其他工包關係

| 工包 | 關係 |
|---|---|
| PTISRC | 可宣稱底線；本族嘗試抬升 |
| CTCRC PR#336 | **硬前置** |
| MLPTIS lag≥2 | 正交；可後串，唔混入本格 |
| Survivability reweight | 本族若過閘，可入袖池畀權重層 |

---

## 4）凍結條件（而家）

```text
CTC.screen_ran == true  ∧  CTC.blocker_code != BLOCKED_SELF_HOSTED
  → 允許開 PXC scaffold runner
否則
  → 契約狀態 = FROZEN_AWAIT_CTCRC
```

現況：`FROZEN_AWAIT_CTCRC`（雲端缺密封）。

---

## 5）證據位

契約 JSON：`research/evidence/feature_interaction_ptis_x_ctc_contract_2026_12_11/`  
本機上線後先 CTCRC，再 `run_feature_interaction_ptis_x_ctc_htf_v1.py`（未實作 runner；契約先行）。
