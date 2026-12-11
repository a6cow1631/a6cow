# 正交袖疊加優化 — orthogonal-sleeve-stack-optimizer-htf — 2026-12-11

整理時間：2026-12-11 23:32（香港時間 UTC+8）  
性質：**下一機制層 L2 本機開跑**（OSSO 表親相關閘；**唔係 24 格 σ 屏**）  
對齊：AC-448；上游 HHSO 3／24 PASS_BELOW；父 AC-131  
**ENABLE=false**；閘唔放寬；**禁**把日率相加；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**OSSO＝對已過閘袖做 corr_max=0.45 表親閘＋等權；本輪對 HHSO 3 條 XAUUSD H1 模式：kept=1／drop=2；唔升級 claimable。**

---

## 0）點解唔同構／唔重開 PAUSE

| 對照 | 點解 ≠ |
|---|---|
| PAUSE 微結構格 | 唔產新 κ／ι／PTIS／價差 σ |
| CTC/OTC/CTO OHLC 微變 | 唔重開剛耗盡格 |
| ERS | ERS 改每單 risk_fraction；OSSO 改袖組合權重 |
| Survivability reweight | SURV 係回撤條件縮放；OSSO 係相關閘選袖 |
| 假槓桿 | 權重總和＝1；唔放大名義槓桿扮日率 |

---

## 1）本機成績（HHSO 過閘線）

| 項 | 值 |
|---|---|
| 輸入袖 | 3（HhsoTight／Base／Wide @ XAUUSD H1） |
| pairwise \|ρ\| | ≈0.81–0.94 |
| kept | **1**（`hhso-…-HhsoBase-TS48`） |
| dropped | Tight／Wide（表親衝突） |
| claimable_upgraded | **false** |
| claimable | **PTISRC ≈0.2782%/日** |
| status | `OSSO_LOCAL_HHSO_COUSIN_GATE` |

Evidence：`research/evidence/orthogonal_sleeve_stack_opt_2026_12_11/orthogonal_sleeve_stack_opt_hhso_cousin_gate.json`  
Run：`python lib/a6research/scripts/run_osso_hhso_cousin_gate_v1.py`

---

## 2）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `orthogonal-sleeve-stack-optimizer-htf`（碼 **OSSO**） |
| corr_max | 0.45 |
| 權重 | corr 閘後等權（a priori；禁 OOS 調） |
| 日率宣稱 | **只**保留 PTISRC 可宣稱針；`stacked_day_rate_claim=false` |

---

## 3）紅線

ENABLE=false；唔假跑；唔放寬閘；雙軌日率唔相加；success_claim*=false。

## 4）下一最短

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一厚邊機制＝**SURV**（`pass-below-sleeve-reweight-survivability-htf`）— 對 PASS_BELOW 袖做回撤條件權重；≠ OSSO／≠ 新 σ。  
3. 禁再開 PAUSE 族；禁 CTC/OTC/CTO OHLC 微變；禁 MLPTIS follow-on lag 當抬邊捷徑。
