# fisher-transform-shock-htf — Track2 Q2AD

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ad-fisher-transform-shock-htf-a730`（stack on Q2AC／#501）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #499 TRIX：**PASS_BELOW 1／24 ≈0.0805%/日（唔升級）**
- #500 CMO：**PRESCREEN_FAIL 0／6**
- #501 DPO：tip 已開／推；**待本機密封**

## 機制

- Ehlers Fisher（close-only rolling min／max of close；唔用 high／low bars）
- `raw=clip(2*((c−minC)/(maxC−minC)−0.5), ±0.999)`
- `val=0.33*raw+0.67*val_prev`；`fish=0.5*ln((1+val)/(1−val))+0.5*fish_prev`
- demean → FishFail／Clear／Both
- ≠ DPO；≠ CMO；≠ TRIX；≠ PPO；≠ MACD；≠ RSI；≠ HL／log-range；≠ HistVol；≠ TSI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`roc-shock-htf`。
