# supertrend-shock-htf — Track2 Q2AJ（經典指標目錄末格）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2aj-supertrend-shock-htf-a730`（stack on Q2AI／#508）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #507 Aroon：**PRESCREEN_FAIL 0／6**（proxy≈0.135 未過閘）
- #508 Vortex：**PRESCREEN_FAIL 0／6**（proxy=0）

## 機制

- ATR(look)；`bands=(H+L)/2 ± 3·ATR`；經典 Supertrend flip line
- `st_raw=(close−ST)/ATR`；demean → StFail／Clear／Both
- ≠ VTX；≠ Aroon；≠ ADX±DI；≠ Donchian／Keltner width；≠ Fisher／MEANREV；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 硬切（密封後）

**本族＝經典指標目錄末格。** 之後禁止再開 RSI／MACD／ADX／Aroon／Vortex／Stoch／CCI／Ichimoku 等目錄指標。  
下一層必須非指標資訊源：跨市／持倉／執行／regime。  
鎖名：`cross-breadth-shock-htf`（panel 同向 breadth；跨市；≠ dispersion／corr／β／risk-on-off）。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。
