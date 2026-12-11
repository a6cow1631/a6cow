# range-vol-crosscorr-proxy-shock-htf — Track2 Q2DD（非指標・range×vol）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2dd-range-vol-crosscorr-proxy-shock-htf-a730`（stack on Q2DC／#768）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #768 URARC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0957%/d 唔入）；seal `1c8fed0d`；claimable flat
- **禁**：≠RAC／ARAC／RNGAC／MRC／SRRC／URARC；MEANREV_STAT；≠RACB；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RAC／ARAC／RNGAC／MRC／SRRC／URARC）

- lag-1 中心化：`R=(H−L)/mid`；`ρ = mean((R−μ_R)(V_lag−μ_V)) / √(var_R·var_V)`；demean → RvolcFail／Clear／Both
- ≠ URARC（R×|r|_lag）；≠ UVARC（V×|r|_lag）；≠ RAC／ARAC／RNGAC／MRC／SRRC

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`wick-vol-crosscorr-proxy-shock-htf`。
