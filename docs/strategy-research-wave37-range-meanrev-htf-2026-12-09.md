---
cursor:
  subagentId: "bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7"
---

# 第三十七波 · 族 H range-meanrev-htf（H1／H4 區間均值回歸）真 bar — 2026-12-09

整理時間：2026-12-09 20:26（香港時間 UTC+8）  
Tracker：**AC-137**（父 **AC-131**）  
誰做：本機 self-hosted `bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7`（`C:\workspace\a6cow`）  
講法：繁中人話  
性質：**RESEARCH_ONLY 研究線族 H 真 bar** — **≠ 正式 G-PORT**、**≠ 生產閘**  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**。期望≠保證。

---

## 一句

**族 G 耗盡後，族 H `range-meanrev-htf` 開跑前鎖 `declared_n=168`（21 市×8 規格），真 bar 掃齊 168／168，IS 穩過閘＝0。冇摺入。`FAMILY_EXHAUSTED=true`。`success_claim=false`。唔報十萬。下一：族 I `basket-resid-mom`。**

狀態：`H_RANGE_MEANREV_HTF_FAMILY_EXHAUSTED_ZERO`。

---

## 0）紅線

ENABLE=false。AllowSend=false。生產 8% 不改。唔寫 EVENTS。oil_mass=0。唔重跑 D／E／F／G。唔事後加格。

---

## 1）鎖定

| 項 | 鎖死值 |
|---|---|
| 機制 | H1／H4 prior-N 區間極值均值回歸；ATR(14)/ATR(56)<shrink 先准；突破區間＋ATR buffer＝失效出場 |
| 時框 | H1、H4 |
| 網格 | range_n∈{20,40}；shrink_max∈{0.55,0.75} → **8** 規格 |
| 常數 | fringe=0.15；invalidate_atr_buf=0.25；RR cap=1.5；每 UTC 日最多一單 |
| `declared_n` | **168** |
| 線閘 | n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50 |

---

## 2）結果

| 量 | 值 |
|---|---:|
| 宣告／已掃 | 168／168 |
| IS 穩 | **0** |
| 摺入／密封 | 無 |
| FAMILY_EXHAUSTED | true |
| success_claim | false |

多數失敗標籤：`n_is<100` 同／或 `e_is≤0`／`e_oos≤0`。

---

## 3）證據

- `C:\workspace\a6cow\research\evidence\wave37_range_meanrev_htf_2026_12_09\`
- 日誌：`wave37_range_meanrev_htf_2026_12_09_run.log`

*完。*
