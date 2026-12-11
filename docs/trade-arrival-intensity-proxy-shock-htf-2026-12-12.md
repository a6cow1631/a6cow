# trade-arrival-intensity-proxy-shock-htf — Track2 Q2AU（非指標・到達強度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2au-trade-arrival-intensity-proxy-shock-htf-a730`（stack on Q2AT／#552）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #547 MSK：**PRESCREEN_FAIL 0／6**
- #552 QIB：**ZERO 0／24**

## 機制

- `tai_bar = TV / max(mean(TV, look), 1) − 1`（相對 tick 到達強度）
- demean → TaiFail／Clear／Both
- ≠ QIB；≠ MSK；≠ IPP；≠ LDU；≠ ASP；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`fill-toxicity-proxy-shock-htf`。
