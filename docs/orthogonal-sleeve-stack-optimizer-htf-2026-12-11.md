# 正交袖疊加優化 — orthogonal-sleeve-stack-optimizer-htf — 2026-12-11

整理時間：2026-12-11 16:40（香港時間 UTC+8）  
性質：**下一機制層 L2 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-440；父 AC-131  
**ENABLE=false**；閘唔放寬；**禁**把 W33+PTISRC 日率相加；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**OSSO＝喺已過閘／可宣稱袖之間做相關閘權重疊加；唔開新微結構 σ，亦唔假槓桿抬日％。**

---

## 0）點解唔同構／唔重開 PAUSE

| 對照 | 點解 ≠ |
|---|---|
| PAUSE 微結構格 | 唔產新 κ／ι／PTIS／價差 σ |
| ERS | ERS 改每單 risk_fraction；OSSO 改袖組合權重 |
| Survivability reweight | SURV 係回撤條件縮放；OSSO 係相關閘選袖 |
| 假槓桿 | 權重總和＝1；唔放大名義槓桿扮日率 |

---

## 1）鎖死契約

| 項 | 值 |
|---|---|
| 族 | `orthogonal-sleeve-stack-optimizer-htf`（碼 **OSSO**） |
| corr_max | 0.45（同現有袖准入） |
| 權重 | corr 閘後等權（a priori；禁 OOS 調） |
| 日率宣稱 | **只**保留 PTISRC 可宣稱針；禁 stacked_day_rate_claim |
| 真屏 | 要多 passer 密封 trades／bar → 多數情況 `BLOCKED_SELF_HOSTED_MORE_PASSERS` |

---

## 2）雲端已做

- `lib/a6port/orthogonal_sleeve_stack_opt.py`  
- Evidence：`research/evidence/orthogonal_sleeve_stack_opt_2026_12_11/`  
- 單元測試：高相關 cousin 會被 drop

---

## 3）紅線

ENABLE=false；唔假跑；唔放寬閘；雙軌日率唔相加；success_claim*=false。
