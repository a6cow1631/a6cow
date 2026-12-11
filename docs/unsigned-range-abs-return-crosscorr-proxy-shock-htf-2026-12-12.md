# unsigned-range-abs-return-crosscorr-proxy-shock-htf — Track2 Q2DC（非指標・R×|r|）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2dc-unsigned-range-abs-return-crosscorr-proxy-shock-htf-a730`（stack on Q2DB／#764）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #764 SRRC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0592%/d 唔入）；seal `286b787d`；claimable flat
- **禁**：≠RAC／ARAC／RNGAC／MRC／SRRC；MEANREV_STAT；≠RACB；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RAC／ARAC／RNGAC／MRC／SRRC）

- lag-1 中心化：`R=(H−L)/mid`；`ρ = mean((R−μ_R)(|r|_lag−μ_|r|)) / √(var_R·var_|r|)`；demean → UrarcFail／Clear／Both
- ≠ SRRC（Sr×r_lag）；≠ MRC（r×R_lag）；≠ RAC／ARAC／RNGAC

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`range-vol-crosscorr-proxy-shock-htf`。
