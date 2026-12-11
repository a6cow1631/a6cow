# aroon-shock-htf — Track2 Q2AH

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ah-aroon-shock-htf-a730`（stack on Q2AG／#506）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #503 ROC：**PASS_BELOW 1／24 ≈0.0391%/日（唔升級）**
- #505 MOM：**PRESCREEN_FAIL 0／6**
- #506 ADX-DI：**PRESCREEN_FAIL 0／6**

## 機制

- `AroonUp=100*(look−bars_since_HH)/look`；`AroonDown=100*(look−bars_since_LL)/look`
- `aroon_raw=AroonUp−AroonDown`；demean → AroonFail／Clear／Both
- ≠ ADX±DI（Wilder DM）；≠ MOM；≠ ROC；≠ DPO；≠ Fisher／MEANREV；≠ Donchian／Keltner width；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`vortex-shock-htf`。
