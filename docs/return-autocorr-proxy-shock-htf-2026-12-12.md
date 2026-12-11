# return-autocorr-proxy-shock-htf — Track2 Q2CV（非指標・回報自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cv-return-autocorr-proxy-shock-htf-a730`（stack on Q2CU／#737）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #737 UVRC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0350%/d 唔入）；claimable flat
- **禁**：MEANREV_STAT 統計均值回歸族再開；≠RACB；≠UVRC／UVAC／SVRC／TSARC

## 機制（微結構 lag-1 return ρ；≠MEANREV_STAT）

- lag-1 中心化自相關：`ρ = mean((r−μ)(r_lag−μ)) / var(r)`；r=Δmid/mid；demean → RacFail／Clear／Both
- 唔係 mean-reversion fade-of-level／OU／z-score-to-mean sleeve
- ≠ UVRC（V×r_lag）；≠ UVAC（V 自相關）；≠ RACB

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs UVRC／UVAC path divergence）；**待本機預篩密封**。下一＝`abs-return-autocorr-proxy-shock-htf`。
