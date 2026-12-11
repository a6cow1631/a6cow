# gap-vol-crosscorr-proxy-shock-htf — Track2 Q2DH（非指標・gap×vol）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2dh-gap-vol-crosscorr-proxy-shock-htf-a730`（stack on Q2DG／#780）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #780 CLVOLC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.1172%/d 唔入；`_safe_sim` harden OK）；seal `d8a49254`；claimable flat
- **禁**：≠RVOLC／WVOLC／BVOLC／CLVOLC；≠OPENING_GAP；MEANREV_STAT；≠RACB

## 機制（≠RVOLC／WVOLC／BVOLC／CLVOLC）

- lag-1 中心化：`G=(O−C_prev)/mid`；`ρ = mean((G−μ_G)(V_lag−μ_V)) / √(var_G·var_V)`；demean → GvolcFail／Clear／Both
- ≠ OPENING_GAP session sleeve；continuous bar-gap×vol ρ only；`_safe_sim` retained

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`signed-gap-return-crosscorr-proxy-shock-htf`。
