# fill-toxicity-proxy-shock-htf — Track2 Q2AV（非指標・成交毒性）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2av-fill-toxicity-proxy-shock-htf-a730`（stack on Q2AU／#557）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #552 QIB：**ZERO 0／24**
- #557 TAI：**PRESCREEN_FAIL 0／6**

## 機制

- 窗內 `V_buy = Σ TV (close>open)`；`V_sell = Σ TV (close<open)`
- `ftx_raw = |V_buy − V_sell| / max(V_buy + V_sell, 1)`（VPIN 式毒性強度）
- demean → FtxFail／Clear／Both
- ≠ TAI；≠ IPP（有號份額）；≠ ASP；≠ QIB；≠ MSK；≠ LDU；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`markout-proxy-shock-htf`。
