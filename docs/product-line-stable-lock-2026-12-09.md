# 產品線穩態鎖定 — 2026-12-09

整理時間：2026-12-09 12:58（香港時間 UTC+8）  
Tracker：**AC-130**  
性質：**產品線鎖定（雙軌·產品側）** — **≠ 研究十萬主軌**、**≠ 生產 ENABLE**、**≠ 密封十萬 claim**  
**ENABLE=false**；**AllowSend=false**；**生產 Portfolio MDD 8% 硬閘一字不改**  
期望≠保證。

---

## 一句

**產品可交付基線＝Wave33 真 bar IS 穩閘三線（EUR／XAU／XAG）＋已建系統模組（EquityRiskScale／degrade－taper）；誠實回報天花板約 2 萬級中位（×1.5≈18.9k）。油 OOS 溢價／刀鋒 IS／未密封十萬數字一律排除出產品。唔 ENABLE。**

狀態：`PRODUCT_LINE_STABLE_LOCKED`。  
`RESEARCH_PRODUCT=true` ≠ `ENABLE`。

---

## 0）紅線（執行必守）

| # | 約束 | 狀態 |
|---|---|---|
| R1 | `ENABLE=false`／`AllowSend=false` | **硬** |
| R2 | 生產 8% LOCKFILE／EVENTS **唔**為假十萬而改 | **硬** |
| R3 | 期望≠保證；中位≠保證 | **硬** |
| R4 | 產品 claim **唔**用油 OOS 溢價／刀鋒 IS／IS≪OOS | **硬** |
| R5 | 十萬升級只准研究線密封證據；本檔**唔升級** | **硬** |
| R6 | `RESEARCH_PRODUCT` 標記 ≠ 真下單 | **硬** |

---

## 1）鎖定邊幾條穩態線（產品）

閘（與 Wave33 同一條）：`n_is≥100` ∧ `e_is≥0.03` ∧ `is_ratio≥0.60` ∧ `oos_keep≥0.50`。

### 1.1 入產品（`RESEARCH_PRODUCT=true`）

| 市 | cell_id | e_is | e_oos | oos_keep | 角色 |
|---|---|---:|---:|---:|---|
| EURUSD | `EURUSD-K0p50-TS72-SS1p25-RR2p000-AF0p50` | 0.157 | 0.139 | 0.89 | 產品線 |
| XAUUSD | `XAUUSD-K0p00-TS72-SS1p00-RR2p500-AFNA` | 0.107 | 0.119 | 1.11 | 產品線 |
| XAGUSD | `XAGUSD-UKFIX-BOTH-N12-LONG-NYSHORT-K0-TS72-RR2p5`（WF draft 同機制） | 0.166 | 0.085 | 0.51 | 產品線 |

組合：日頻等權三槽；`oil_mass=0`。  
來源針：Wave33 真 bar 冠軍重測；上游 G-11-14／EA LineTable 對齊 EUR／XAU／XAG knobs。

### 1.2 仍喺 EA 五線表、但**唔**當產品穩態

| 市 | 點解排除出產品 claim |
|---|---|
| USTEC | Wave33 真 bar：`oos_keep≈0.006`（OOS 崩） |
| US30 | Wave33 真 bar：`oos_keep≈0.39`（唔過 0.50） |

EA Demo／煙測可繼續掛 G-11-14 五線鎖定稿；**產品回報敘事只准用 §1.1 三線**。

### 1.3 研究過閘但**唔**入產品（Wave34）

Donchian 三本（金 H1 N24、日經 M15 N48、日經 H1 N55）只屬研究 passer；摺入聯合／密封＝0，且最佳×1.5≈16.2k **低過**產品基線。**唔升級、唔替換 §1.1。**

---

## 2）系統模組（產品執行層）

產品線交付＝策略線 ＋ 下列模組；**全部仍受 R1–R2 約束**。

| 模組 | 做乜 | 產品 knobs（對照／可交付） | 禁做 |
|---|---|---|---|
| **EquityRiskScale** | `risk_fraction × equity × scale`（唔盲目經紀槓桿） | seed≈10k；base_risk **1%**；scale∈[0.5, **3**]；權益每 +25% → +0.25 scale | 為湊十萬抬 base_risk／改 8% |
| **MDD degrade** | 接近硬閘線性收 scale | degrade **6%** → hard **8%** → floor／硬停新開 | 把生產 hard 改成 40% |
| **過程層（研究校準凍結）** | early degrade／taper／floor（W30 精神） | 產品對照用 8% 線；爆發 40% 只屬**研究分帳** | 把 40% 寫入生產 EVENTS |
| **OrderGate／DryRun** | Validate→PaperFill\|Reject | `AllowSend=false`；無 OrderSend | 開真倉 |

爆發研究軌（MDD≈40%／risk≈5%）見 `docs/explosive-40pct-maintrack-2026-12-09.md`（store）——**研究線**，唔係本產品鎖定。

---

## 3）誠實回報天花板（產品可講）

| 包 | 條件 | p50（誠實） | P(≥100k) | 產品講法 |
|---|---|---:|---:|---|
| **產品基線（去油穩態 3）** | cost×1.5；W33 最佳微搜 | ≈**18.9k** | ≈0 | **接受約 2 萬級中位** |
| 產品＋8%／risk1%／scale≤3（ER 粗扇） | 正式 E_R 量級 | ≈12–13k | ≈0 | 對照；唔講十萬 |
| 爆發 40%＋risk5%（研究） | 分帳模擬 | ≈20.6k | ≈13.9% | **研究機會**；≠產品保證 |
| 滿油 OOS 傾斜對照 | oil 主導 | ≈100.4k（硬停≈25%） | — | **排除**（假槓桿） |

**產品對外／對內可執行敘事：**  
「穩態三線＋風險倍數／degrade 系統；三年粗中位約兩萬級；**唔保證**；**未 ENABLE**。」

**禁止敘事：**「已達十萬／密封已過／可開真倉／油對照 100k 係產品成績。」

---

## 4）明確排除嘅假槓桿

| 排除項 | 原因 |
|---|---|
| 油 OOS 溢價／oil tilt／oil_mass>0 主 claim | IS 穩態 0；中位靠溢價，硬停爆笠 |
| W32 US500 刀鋒 IS（≈0.0085） | 新閘拒絕 |
| IS≪OOS 幸運邊 | `is_ratio`／`oos_keep` 閘擋 |
| 過程微搜 scale 硬湊 100k | 基線邊細；湊數≠密封 |
| 生產 8%→40% 當已交付 | 未過閘、未准 ENABLE |
| Wave34 Donchian 摺入當產品升級 | 聯合／密封失敗且中位更差 |
| `g_11_14_pass`／`RESEARCH_PRODUCT` 當 ENABLE | 旗標≠真下單 |

---

## 5）可執行清單（下游照做）

1. **產品 claim 只引用 §1.1 三線 cell_id**；USTEC／US30／油／Donchian 唔入產品回報。  
2. **系統交付**跟 §2：EquityRiskScale＋6%→8% degrade；DryRun；`AllowSend=false`。  
3. **回報文案**用 §3：約 2 萬級中位；期望≠保證。  
4. **研究十萬**另線推進；密封∧抗壓同時過先准升級 claim；**唔**改本鎖定。  
5. 任何想改生產 8%／ENABLE／AllowSend → **硬拒絕**，交用戶親簽。

機器針：`research/product/product_line_stable_lock_2026_12_09.json`  
證據摘要：`research/evidence/product_line_stable_lock_2026_12_09/`

---

## 6）上游對齊

| 來源 | 用嚟做咩 |
|---|---|
| Wave33 IS 穩態 | 產品三線＋去油天花板 ≈18.9k |
| Wave34 Donchian | 確認換族未抬產品天花板；唔入產品 |
| G-11-14／Portfolio EA 鎖定 | knobs／Demo 煙測對齊；五線表保留但產品只認三線 |
| EquityRiskScale 模組 | 產品執行模組 |
| Explosive 40% 主軌 | **研究線**分帳；唔寫入產品硬閘 |

---

**PRODUCT_LINE_STABLE_LOCKED。RESEARCH_PRODUCT≠ENABLE。三線＋degrade／權益倍數；誠實≈2萬級。殺油溢價假槓桿。生產 8% 不改。ENABLE=false。AllowSend=false。期望≠保證。**

*完。*
