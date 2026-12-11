# inventory-pressure-proxy-shock-htf — Track2 Q2AR（非指標・庫存）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ar-inventory-pressure-proxy-shock-htf-a730`（stack on Q2AQ／#534）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #530 ASP：**ZERO 0／24**
- #534 LDU：**PRESCREEN_FAIL 0／6**

## 機制

- `side = sign(close−open)`；`signed_tv = side · tick_volume`
- `ipp_raw = sum(signed_tv, look) / max(sum(TV, look), 1)`（淨有向活動份額＝庫存壓力代理）
- demean → IppFail／Clear／Both
- ≠ LDU；≠ ASP；≠ QSP；≠ BAB；≠ ECP；≠ HHR；≠ MOM；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW 入場重開；≠ RACB；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`maker-skew-proxy-shock-htf`。
