# 交易大腦最小中樞（S0→S5）— 對齊鎖形態／W33／PTISRC／ERS／$1k — 2026-12-11

整理時間：2026-12-11 15:50（香港時間 UTC+8）  
性質：**設計契約**（雲端書面；**唔假跑 24 格**；≠ ENABLE；≠ 達標 claim）  
**ENABLE=false**；AllowSend=false；期望≠保證；可宣稱研究針 **PTISRC ≈0.2782%/日**；產品核凍 **W33 0.0846%/日**。

上游（形態／數字唔另造）：
- Project store：`final-evolution-form-lock-2026-12-10.md`（已鎖形態）
- `research/product/product_core_freeze_2026_12_10.json`（W33 核凍；紙倉對齊見 store `product-core-freeze-paper-equity-2026-12-10.md`）
- Project store：`capital-scale-trading-brain-design-2026-12-10.md`（兩句成功口徑；AC-147）
- `docs/equity-risk-scale-small-capital-paper-2026-12-11.md`
- `docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md`（PR#350）
- `docs/cloud-nonbar-first-principles-map-2026-12-11.md`／`docs/sealed-bar-lfs-pack-checklist-2026-12-11.md`

碼骨架（已有；本檔對齊唔重寫超市）：`lib/a6port/trading_brain.py` · `EquityRiskScale` · `product_core_freeze`

---

## 0）一句

**大腦＝薄編排中樞：每 tick 報階段（S0–S5）、服務句 1／2、凍核校驗、ERS 風險預算、DryRun 對賬。** 產品路徑用 W33 密封日率；研究路徑可宣稱用 PTISRC；$1k 種子走 cockroach 對稱縮放契約——**唔**把兩者日率混加，**唔**假槓桿抬邊。

狀態：`TRADING_BRAIN_MINIMAL_HUB_ALIGNED_2026_12_11`

---

## 1）紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend=false | ✓ |
| 生產 MDD 8% 不改；40% 只研究／紙面 | ✓ |
| 凍核三線 EUR／XAU／XAG M5；禁油／禁新族塞核 | ✓ |
| ERS＝`risk_fraction×equity×scale`；≠ broker 槓桿 | ✓ |
| 禁把 PTISRC 日率寫進產品 ENABLE 敘事 | ✓ |
| 禁假跑 24 格冒充大腦達標 | ✓ |
| `success_claim_capital_scale=false` 直至句1∧句2 實測 | ✓ |
| `EDGE_LIFT_PAUSE`：大腦唔開新微結構格填假邊 | ✓ |

---

## 2）唯一成功口徑（沿鎖；唔改）

1. **細本→大本**（權益由種子進入大本帶）  
2. **大本穩出金**（S4≈日賺 $500；S5≈日賺 $1000 邊界；產檔 MDD 未 HARD_STOP 崩）

其餘（階段表、ERS、凍核、PTISRC、HHSO、survivability）＝**服務件**。

---

## 3）雙軌日率（對齊；唔偷換）

| 軌 | 日率 | 用途 | Claim |
|---|---:|---|---|
| **產品核 W33** | **0.0846%/日** | 凍核可交付；BrainTick 預設密封針 | 產品敘事唯一 |
| **研究可宣稱 PTISRC** | **≈0.2782%/日** | 袖堆疊研究針；紙上縮短到舞台年期 | `PASS_BELOW_0.61`；≠ ENABLE |

距 0.61%/日（三年≈100×）：PTISRC 缺口 ≈**2.20×**——要真邊／真屏，唔係大腦 scale。

**禁：** 日利 = W33 + PTISRC；scale×日率；$1k 種子用假槓桿「算成」日薪舞台。

---

## 4）階段表 S0→S5（絕對權益；雙針）

階段 **目標權益標籤沿 AC-147 鎖**（S0=$10k … S5≈$1.18M）——產品／W33 會計主軸。  
PTISRC 另列「同日利所需權益」作研究對照；**唔**另開一套成功口徑。

| 階 | 目標權益（鎖） | 服務 | W33 期望日利 | PTISRC 同權益日利 | 風控／邊 |
|---|---:|---|---:|---:|---|
| **S0** | **$10k** | 句1 起點 | ~$8.46 | ~$27.82 | 產 8%；研 40% 紙；ENABLE=false；只凍核 |
| **S1** | **$50k** | 句1 爬 | ~$42 | ~$139 | ERS scale 爬升 |
| **S2** | **$100k** | 句1 中 | ~$85 | ~$278 | scale 多已封頂≤3 |
| **S3** | **$350k** | 句1 大本帶下沿 | ~$296 | ~$974 | 升階標籤≠ ENABLE |
| **S4** | **~$591k** | 句2 邊界（W33→$500） | ~$500 | ~$1,645 | 產 8% 不改 |
| **S5** | **~$1.18M** | 句2 邊界（W33→$1000） | ~$1000 | ~$3,289 | 同上 |

### 4.1 PTISRC 研究對照針（同日利；權益更低）

| 日利目標 | W33 需權益 | PTISRC 需權益 |
|---:|---:|---:|
| $500 | ≈$591k（＝鎖 S4） | ≈**$180k** |
| $1000 | ≈$1.18M（＝鎖 S5） | ≈**$359k** |

讀法：研究針下「日薪舞台」較早到——**仍係期望≠保證**；產品句 2 過閘仍以 W33 密封＋凍核為準，直至親簽改針。

### 4.2 $1k 種子路徑（對齊 cockroach／ERS）

- 契約：`docs/cockroach-1k-symmetric-scale-ers-contract-2026-12-11.md`  
- `research_1k_profile()`＝RESEARCH_40 + `seed_equity=$1000`；對稱 UP／DOWN  
- @$1k × PTISRC → 期望日利 ≈**$2.78**；3y≈$8.2k  
- **階段分類仍用絕對權益**（`classify_stage(equity)`）：$1k 仍喺 S0 以下標籤帶，未到鎖 S0=$10k 前只報「pre-S0／seed_1k」紙面狀態，**唔**改 CAPITAL_STAGES 表  
- −40% 硬停後爬返（PTISRC 紙）≈184 交易日——大腦 `serving=neither` 於 HARD_STOP

---

## 5）最小中樞接線（鎖形態）

```
凍核校驗 ──► Regime殼(CORE_ONLY) ──► 等權分配(EUR/XAU/XAG)
                                      │
感知／權益 ──► EquityRiskScale ───────┼──► DryRun／OrderGate
                                      │
                 BrainTick（S0–S5／serving／kpi 雙軌可選）
```

| 塊 | 模組 | 大腦職責 |
|---|---|---|
| 凍核 | `product_core_freeze` | `core_ok`；三 cell_id 漂移即紅 |
| 階段 | `CAPITAL_STAGES` S0–S5 | `stage_id`／`serving` |
| 風險 | `EquityRiskScale`（產 8%／研 40%／$1k 契約） | `risk_budget$`；HARD_STOP→`block_new_entries` |
| 分配 | equal-weight 三槽 | 跟 risk_budget；唔開第四市 |
| 執行 | DryRun | `AllowSend=false` 直至親簽 |
| 研究針（可選欄） | PTISRC kpi 鏡像 | **只報**；唔改產品密封欄 |

**唔做：** 策略超市、假邊菜單、自開 ENABLE、S0–S2 報句 2 已成、把 HHSO／MLPTIS／PXC 未屏結果當日率。

### BrainTick 對齊欄（沿 v1.2；本輪設計加註）

```text
BrainTick {
  success_north_star: ["small_to_large", "large_stable_output"],
  stage_id ∈ {S0…S5}, serving ∈ {compounding|stable_output|neither},
  core_ok, regime_mode:"CORE_ONLY", session_mode:"SESSION_PAUSED",
  alloc[], risk:RiskScaleSnapshot,
  exec:{dry_run:true, allow_send:false},
  kpi:{
    sealed_daily_rate: W33_0.000846,           # 產品
    expected_daily_pnl, gap_to_500, gap_to_1000,
    sentence1_progress, sentence2_ready,       # 設計旗≠claim
    # 對齊註（設計／evidence；runtime 可後加鏡像欄）:
    claimable_ptisrc_daily_rate: 0.002782,     # 研究
    seed_path: "w33_10k" | "cockroach_1k",
  },
  ENABLE:false, success_claim_capital_scale:false
}
```

---

## 6）正交服務件（大腦唔吞）

| 服務件 | 與大腦關係 |
|---|---|
| **ERS** | 必經；風險預算 |
| **Survivability reweight** | 袖權重層；正交；HARD_STOP 後復原優先 |
| **HHSO** | 持倉期疊優；入場仍凍核／已過閘袖 |
| **MLPTIS／PXC／CTCRC…** | 厚邊搜尋；解阻後真屏；過閘先可入研究針候選——**唔**自動改 W33 |

---

## 7）本機解阻後最短執行序

閘唔放寬；ENABLE=false；禁假跑。

| 步 | 動作 | 產物／閘 |
|---:|---|---|
| **1** | 本機核對密封 M5 100k sha＋wave runtime（LFS 清單） | `docs/sealed-bar-lfs-pack-checklist-2026-12-11.md` |
| **2** | 一次打包上傳 LFS／Release | cloud 可真跑 |
| **3** | **CTCRC** 真屏（PR#336 隊列頭） | 先於 CTCARC／OTC／CTO |
| **4** | 若 CTCRC 過閘 → 解凍 **PXC** 契約；否則記 PASS_BELOW／EXHAUSTED | 禁加日率混加 |
| **5** | 可選：MLPTIS lag=2 → survivability trades 回放 → HHSO（要 bar） | 各 `BLOCKED` 變可跑 |
| **6** | BrainTick 紙倉：W33 密封 ladder＋可選 PTISRC 鏡像＋`$1k` cockroach profile | `success_claim_*=false` |
| **7** | 親簽前：AllowSend 仍 false；產檔 MDD 8% 不改 | ENABLE 唔由大腦打開 |

**雲端而家可做（無 bar）：** 本設計契約＋既有 `brain_design_pack`／cockroach assert＋**BrainTick 紙上 tick 循環**（`docs/braintick-paper-loop-contract-2026-12-11.md`）——**唔**開 24 格。

---

## 8）證據／Run

- 契約 JSON：`research/evidence/trading_brain_minimal_hub_s0_s5_2026_12_11/`  
- Runner：`python lib/a6research/scripts/run_trading_brain_minimal_hub_align_v1.py`  
- BrainTick 紙循環：`docs/braintick-paper-loop-contract-2026-12-11.md` · `research/evidence/braintick_paper_loop_2026_12_11/`  
- 既有 ladder：`research/evidence/trading_brain_capital_path_2026_12_10/`  
- 單測：`lib/a6port/tests/test_trading_brain.py` · `test_cockroach_1k_symmetric_scale.py` · `test_braintick_paper_loop.py`

---

## 9）三句收束

1. 中樞要；超市唔要——S0→S5 只服務兩句成功。  
2. W33＝產品針；PTISRC＝研究可宣稱針；$1k＝ERS 對稱縮放契約——三軌對齊、唔混加。  
3. 本機解阻最短＝LFS 包 → CTCRC →（可選厚邊）→ BrainTick 紙倉；全程 ENABLE=false。
