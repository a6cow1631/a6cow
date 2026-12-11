# unsigned-volume-autocorr-proxy-shock-htf — Track2 Q2CQ（非指標・未簽署量滯後 1 中心化自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cq-unsigned-volume-autocorr-proxy-shock-htf-a730`（stack on Q2CP／#713）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #713 SVAC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0771%/d 唔入）；claimable flat
- **禁**：≠SVAC／TSA／SFL 同構；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠SVAC／TSA／SFL）

- 中心化 lag-1：`μ=mean(V)`；`ρ = mean((V−μ)(V_lag−μ)) / mean((V−μ)²)`；demean → UvacFail／Clear／Both
- ≠ SVAC（簽署量非中心 ρ）；≠ TSA（符號 ρ）；≠ SFL（same-sign rate）；≠ VAI／RVOL；≠ classic UvacFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs SVAC／TSA／SFL path divergence）；**待本機預篩密封**。下一＝`signed-volume-return-crosscorr-proxy-shock-htf`。
