# 多源權益對帳→風險凍結 — multi-source-equity-reconcile-freeze-htf — 2026-12-11

整理時間：2026-12-11 17:00（香港時間 UTC+8）  
性質：**L4 設計＋scaffold**（雲端；**未跑 24 格**）  
對齊：AC-443；父 AC-131  
**ENABLE=false**；閘唔放寬；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**MSER＝對帳 broker／paper／ledger 權益；漂移超閾值 → RISK_FREEZE（擋風險上調）；≠ hub sync 改名、唔 mint 日率。**

---

## 0）點解唔同構

| 對照 | 點解 ≠ |
|---|---|
| hub multi_source_sync | sync＝freeze 文件／ERS／equity 是否夠做 tick；MSER＝多 feed $ 對帳＋凍結 |
| CEBT | CEBT＝S0↔S1 滯後；MSER＝跨源漂移凍結 |
| PSIA | PSIA＝單流浸泡故障；MSER＝跨源 $ |

## 1）紅線

ENABLE=false；唔假跑；唔放寬閘；success_claim*=false。
