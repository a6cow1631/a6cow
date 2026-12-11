# trade-sign-return-crosscorr-proxy-shock-htf — Track2 Q2CS（非指標・交易符號×回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cs-trade-sign-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CR／#725）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #725 SVRC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0351%/d 唔入）；claimable flat
- **禁**：≠SVRC／TSA 同構；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠SVRC／TSA）

- lag-1 中心化互相關：`ρ = mean((σ−μ_σ)(r_lag−μ_r)) / √(var_σ·var_r)`；σ=sign(s)；demean → TsrcFail／Clear／Both
- ≠ SVRC（s×r_lag）；≠ TSA（σ 自相關）；≠ UVAC／SVAC；≠ return-AC alone；≠ abs-return XC；≠ classic TsrcFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs SVRC／TSA path divergence）；**待本機預篩密封**。下一＝`trade-sign-abs-return-crosscorr-proxy-shock-htf`。
