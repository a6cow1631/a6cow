# mid-range-crosscorr-proxy-shock-htf — Track2 Q2DA（非指標・mid×range 交叉相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2da-mid-range-crosscorr-proxy-shock-htf-a730`（stack on Q2CZ／#758）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #758 RNGAC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0632%/d 唔入）；claimable flat
- **禁**：≠RAC／ARAC／RNGAC；MEANREV_STAT；≠RACB；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RAC／ARAC／RNGAC）

- lag-1 中心化交叉相關：`r=Δmid/mid_lag`；`R=(H−L)/mid`；`ρ = mean((r−μ_r)(R_lag−μ_R)) / √(var_r·var_R)`；demean → MrcFail／Clear／Both
- ≠ RAC（signed r AC）；≠ ARAC（|r| AC）；≠ RNGAC（R AC）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**（M5／H1→24）。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`signed-range-return-crosscorr-proxy-shock-htf`。
