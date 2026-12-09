---
cursor:
  subagentId: "bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7"
---

# 第三十七波 · 族 I basket-resid-mom（混合籃殘差動能）真 bar — 2026-12-09

整理時間：2026-12-09 20:27（香港時間 UTC+8）  
Tracker：**AC-137**（父 **AC-131**）  
誰做：本機 self-hosted `bc-f1507d02-c16f-5c25-bc5d-8f90fb182ed7`（`C:\workspace\a6cow`）  
講法：繁中人話  
性質：**RESEARCH_ONLY 研究線族 I 真 bar** — **≠ 正式 G-PORT**、**≠ 生產閘**  
**ENABLE=false**；**AllowSend=false**；**oil_mass=0**。期望≠保證。

---

## 一句

**族 G／H 耗盡後，族 I `basket-resid-mom` 開跑前鎖 `declared_n=6`（L×k；FX＋指數＋金屬混合籃；成本鍵齊），真 bar 掃齊 6／6，IS 穩過閘＝0。`FAMILY_EXHAUSTED=true`。連續三族耗盡 → `RESEARCH_LINE_PAUSE=true`。`success_claim=false`。唔報十萬。**

狀態：`I_BASKET_RESID_MOM_FAMILY_EXHAUSTED_ZERO`。

---

## 0）紅線

ENABLE=false。AllowSend=false。生產 8% 不改。唔寫 EVENTS。oil_mass=0。**唔同** E3 純 FX 截面 raw 動能；唔重跑 E3／D／E／F。

---

## 1）鎖定

| 項 | 鎖死值 |
|---|---|
| 機制 | D1：資產 L 日回報 − 等權籃均值＝殘差；殘差排序頂／底 k 多空 |
| 籃 | EURUSD／GBPUSD／AUDUSD／USDCHF／USDCAD／EURJPY ＋ US30／USTEC／US500／JP225 ＋ XAUUSD／XAGUSD（開跑驗證 cache∧cost；油排除） |
| 網格 | L∈{5,10,20}；k∈{1,2} → **6** 本 |
| 成本 | live a6cost；每腿 ×1.5／ATR |
| `declared_n` | **6** |
| 線閘 | n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50（n_is＝組合日數） |

---

## 2）結果

| 量 | 值 |
|---|---:|
| 宣告／已掃 | 6／6 |
| IS 穩 | **0** |
| FAMILY_EXHAUSTED | true |
| RESEARCH_LINE_PAUSE | **true**（G＋H＋I 連續耗盡） |
| success_claim | false |

最近刀鋒：L10／k1 e_is≈0.009（仍 <0.03）且 OOS 負。

---

## 3）證據

- `C:\workspace\a6cow\research\evidence\wave37_basket_resid_mom_2026_12_09\`
- 日誌：`wave37_basket_resid_mom_2026_12_09_run.log`

*完。*
