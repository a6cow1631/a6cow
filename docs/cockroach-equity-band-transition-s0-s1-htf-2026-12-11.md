# 小強權益帶過渡 S0↔S1 — cockroach-equity-band-transition-s0-s1 — 2026-12-11

整理時間：2026-12-11 16:50（香港時間 UTC+8）  
性質：**L3 dry-run scaffold**（雲端）  
對齊：AC-441；「打唔死小強」  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 一句

**CEBT＝紙上權益穿越鎖死 S0（$10k）↔S1（$50k）時用滯後緩衝過渡；唔開倉、唔 mint 日率。**

| 對照 | ≠ |
|---|---|
| cockroach 1k ERS | 只改 risk_budget$ 階梯 |
| stage_band_label | 即時標籤、無滯後 |
| CEBT | enter／exit buffer＋dry-run intent |

本機真 AccountInfo → `BLOCKED_SELF_HOSTED`。  
碼：`lib/a6port/cockroach_equity_band_transition.py`
