# signed-volume-return-crosscorr-proxy-shock-htf — Track2 Q2CR（非指標・簽署量×回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cr-signed-volume-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CQ／#718）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #718 UVAC：**PASS_BELOW 2／24 ≈0.0687%/d**（唔入 claimable）；claimable flat
- **禁**：≠UVAC／SVAC／TSA 同構；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠UVAC／SVAC／TSA）

- lag-1 中心化互相關：`ρ = mean((s−μ_s)(r_lag−μ_r)) / √(var_s·var_r)`；demean → SvrcFail／Clear／Both
- ≠ UVAC（V 自相關）；≠ SVAC（s 自相關）；≠ TSA（sign 自相關）；≠ return-AC alone；≠ classic SvrcFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs UVAC／SVAC／TSA path divergence）；**待本機預篩密封**。下一＝`trade-sign-return-crosscorr-proxy-shock-htf`。
