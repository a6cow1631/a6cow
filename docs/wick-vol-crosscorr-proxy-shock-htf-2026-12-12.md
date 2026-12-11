# wick-vol-crosscorr-proxy-shock-htf — Track2 Q2DE（非指標・wick×vol）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2de-wick-vol-crosscorr-proxy-shock-htf-a730`（stack on Q2DD／#771）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #771 RVOLC：**PASS_BELOW_0P61 2／24**（best≈0.0462%/d ≪0.611 唔入）；seal `b6100944`；claimable flat
- **禁**：≠RVOLC／prior range-vol family；MEANREV_STAT；≠RACB；≠wick-imbalance；≠ATR／HistVol／Keltner／Donchian

## 機制（≠RVOLC／prior）

- lag-1 中心化：`W=((H−L)−|C−O|)/mid`；`ρ = mean((W−μ_W)(V_lag−μ_V)) / √(var_W·var_V)`；demean → WvolcFail／Clear／Both
- ≠ RVOLC（full R×V_lag）；≠ URARC／MRC／SRRC／RNGAC

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`body-vol-crosscorr-proxy-shock-htf`。
