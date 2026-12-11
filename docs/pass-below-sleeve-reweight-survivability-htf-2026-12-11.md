# 打唔死小強 — pass-below-sleeve-reweight-survivability-htf 設計 — 2026-12-11

整理時間：2026-12-11 15:35（香港時間 UTC+8）  
性質：**設計契約**（雲端書面；**未跑 24 格**；≠ ENABLE）  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**；期望≠保證。

## 一句

**唔開新微結構 σ；對已 `PASS_BELOW_0P61` 袖做回撤條件權重／復原優先，令資金未歸零時仍有機會爬返。** 真屏要密封 bar；本檔只鎖接口同紅線。

---

## 0）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend=false | ✓ |
| 唔放寬 IS-stable／cost×1.5／oil_mass=0 | ✓ |
| 唔把權重「算高」日率冒充 0.61% | ✓ |
| 唔重開已 PAUSE 微變族 | ✓ |
| 生產 MDD 8% 不改；研究檔可用 40% 模擬 | ✓ |
| ≠ 新 PTIS／CTC／報價 σ | ✓ |

---

## 1）機制（第一性原理）

輸入：已過閘／可宣稱袖集合（至少含 PTISRC session_order；可加 ortho+AR 基底）。

狀態機（每交易日收盤後）：

1. `equity`／`peak` → `mdd = 1 − equity/peak`  
2. **權重縮放** `w_i`：  
   - `mdd < degrade_start`：名義權重（session_order 或 eqw）  
   - `degrade_start ≤ mdd < hard`：線性縮到 `min_scale`（對齊 ERS 研究檔 30%→40%）  
   - `mdd ≥ hard`：停新開；只允許減倉／復原模式  
3. **復原優先**：當 `equity < peak` 且 `mdd` 下降連續 N 日，把權重偏向歷史 OOS 日率穩、相關低嘅袖（corr_max 仍 0.45）  
4. 輸出：當日可交易袖權重向量＋事件碼（`SURV_SCALE_DOWN`／`SURV_RECOVERY`／`SURV_HARD_STOP`）

對齊：`lib/a6port/equity_risk_scale.py`（風險預算）＋本層（**袖選擇權重**）；兩者正交——ERS 改每單風險分數；本層改「邊啲袖開波」。  
$1k／打唔死小強紙上契約：`docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md`（RESEARCH_40 + seed=$1000 對稱縮放）。

---

## 2）成功口徑（真屏時）

| 指標 | 要求 |
|---|---|
| 主測 | session_order／reweight 後 OOS 日率 |
| 存活 | 合成路徑注入 −40% 峰值回撤後，終值＞0 且恢復期有界（紙上） |
| 抬升 | 相對凍結 PTISRC 疊加：唔強制 ≥0.61；若抬升負且無存活增益 → `FAMILY_EXHAUSTED` |
| 宣稱 | 未過密封唔升級；可宣稱底線仍 ≈0.2782%/日 |

宣告格（預留）：唔用 4×2×3 微結構格；改用 **權重方案 × 回撤情景 × 袖子集** 預先鎖 24 本（另票填表）。本輪**唔**填假結果。

---

## 3）依賴

| 依賴 | 狀態 |
|---|---|
| 密封 Exness M5 100k | 缺 → 真屏 blocked |
| 已存在 passer trades JSON | 部分喺 git（PTISRC cand_*）— 可做**無新 bar** 紙上權重回放（另票） |
| ERS 模組 | 已有 |

**最短雲端下一刀（可選）：** 只用已提交 `cand_ptisrc-*_trades.json` 做權重回放煙測——**唔**當 24 格密封屏。

---

## 4）接口草稿

```text
survivability_reweight(
  sleeves: list[SleeveState],
  equity: float,
  peak: float,
  profile: {degrade_start: 0.30, hard: 0.40, min_scale: 0.50, corr_max: 0.45},
) -> {weights, event, block_new_entries}
```

ENABLE 必須 false；`block_new_entries` 喺 hard 時 true。

---

## 5）下一步

1. 本機／LFS 包 → CTCRC 真屏  
2. 可選：trades-only survivability 煙測  
3. 真 bar 後開正式 24 情景格  
