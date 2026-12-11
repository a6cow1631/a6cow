# unsigned-volume-return-crosscorr-proxy-shock-htf — Track2 Q2CU（非指標・無符號量×回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cu-unsigned-volume-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CT／#734）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #734 TSARC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.1462%/d 唔入）；claimable flat
- **禁**：≠TSARC／SVRC／UVAC 同構；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠TSARC／SVRC／UVAC）

- lag-1 中心化互相關：`ρ = mean((V−μ_V)(r_lag−μ_r)) / √(var_V·var_r)`；demean → UvrcFail／Clear／Both
- ≠ TSARC（σ×|r_lag|）；≠ SVRC（s×r_lag）；≠ UVAC（V 自相關）；≠ classic UvrcFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs TSARC／SVRC／UVAC path divergence）；**待本機預篩密封**。下一＝`return-autocorr-proxy-shock-htf`。
