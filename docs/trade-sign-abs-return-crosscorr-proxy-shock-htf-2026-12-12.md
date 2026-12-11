# trade-sign-abs-return-crosscorr-proxy-shock-htf — Track2 Q2CT（非指標・交易符號×絕對回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ct-trade-sign-abs-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CS／#730）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #730 TSRC：**ZERO_FAMILY_EXHAUSTED 0／24**；claimable flat
- **禁**：≠TSRC／SVRC 同構；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠TSRC／SVRC）

- lag-1 中心化互相關：`ρ = mean((σ−μ_σ)(|r_lag|−μ_|r|)) / √(var_σ·var_|r|)`；σ=sign(s)；demean → TsarcFail／Clear／Both
- ≠ TSRC（σ×r_lag）；≠ SVRC（s×r_lag）；≠ TSA；≠ return-AC alone；≠ classic TsarcFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs TSRC／SVRC path divergence）；**待本機預篩密封**。下一＝`unsigned-volume-return-crosscorr-proxy-shock-htf`。
