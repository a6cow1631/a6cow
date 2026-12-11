# abs-return-autocorr-proxy-shock-htf — Track2 Q2CW（非指標・絕對回報自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cw-abs-return-autocorr-proxy-shock-htf-a730`（stack on Q2CV／#741）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #741 RAC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0285%/d 唔入）；claimable flat
- **禁**：≠RAC；MEANREV_STAT；≠RACB

## 機制（≠RAC；禁 MEANREV_STAT）

- lag-1 中心化自相關：`ρ = mean((|r|−μ)(|r|_lag−μ)) / var(|r|)`；demean → AracFail／Clear／Both
- ≠ RAC（signed r 自相關）；唔係 MEANREV_STAT sleeve

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs RAC path divergence）；**待本機預篩密封**。下一＝`signed-volume-abs-return-crosscorr-proxy-shock-htf`。
