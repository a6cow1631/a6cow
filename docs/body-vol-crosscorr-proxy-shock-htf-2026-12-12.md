# body-vol-crosscorr-proxy-shock-htf — Track2 Q2DF（非指標・body×vol）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2df-body-vol-crosscorr-proxy-shock-htf-a730`（stack on Q2DE／#774）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #774 WVOLC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0256%/d 唔入）；seal `58be1d57`；claimable flat
- **禁**：≠RVOLC／WVOLC；MEANREV_STAT；≠RACB；≠BAR_PATTERN；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RVOLC／WVOLC）

- lag-1 中心化：`B=|C−O|/mid`；`ρ = mean((B−μ_B)(V_lag−μ_V)) / √(var_B·var_V)`；demean → BvolcFail／Clear／Both
- ≠ RVOLC（R×V_lag）；≠ WVOLC（W×V_lag）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`close-loc-vol-crosscorr-proxy-shock-htf`。
