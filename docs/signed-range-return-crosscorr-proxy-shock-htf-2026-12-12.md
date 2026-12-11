# signed-range-return-crosscorr-proxy-shock-htf — Track2 Q2DB（非指標・signed-range×return）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2db-signed-range-return-crosscorr-proxy-shock-htf-a730`（stack on Q2DA／#761）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #761 MRC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0823%/d 唔入）；claimable flat
- **禁**：≠RAC／ARAC／RNGAC／MRC；MEANREV_STAT；≠RACB；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RAC／ARAC／RNGAC／MRC）

- lag-1 中心化：`Sr=sign(r)·(H−L)/mid`；`ρ = mean((Sr−μ)(r_lag−μ_r)) / √(var_Sr·var_r)`；demean → SrrcFail／Clear／Both
- ≠ MRC（unsigned R_lag × mid-return）；≠ RAC／ARAC／RNGAC

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`unsigned-range-abs-return-crosscorr-proxy-shock-htf`。
