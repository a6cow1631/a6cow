# close-loc-vol-crosscorr-proxy-shock-htf — Track2 Q2DG（非指標・close-loc×vol）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2dg-close-loc-vol-crosscorr-proxy-shock-htf-a730`（stack on Q2DF／#777）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #777 BVOLC：**ZERO_FAMILY_EXHAUSTED 0／23**（近≈0.1121%/d 唔入；1 cell IndexError GBPUSD-H1-BvolcBoth）；seal `3b11bebc`；claimable flat
- **禁**：≠RVOLC／WVOLC／BVOLC；MEANREV_STAT；≠RACB；≠classic CLV；≠BAR_PATTERN

## 機制（≠RVOLC／WVOLC／BVOLC）

- lag-1 中心化：`CL=2*((C−L)/(H−L))−1`；`ρ = mean((CL−μ)(V_lag−μ_V)) / √(var_CL·var_V)`；demean → ClvolcFail／Clear／Both
- Harden：`_safe_sim` bounds＋IndexError catch（防 Both 格短序列崩）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`gap-vol-crosscorr-proxy-shock-htf`。
