# unsigned-volume-abs-return-crosscorr-proxy-shock-htf — Track2 Q2CY（非指標・無符號量×絕對回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cy-unsigned-volume-abs-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CX／#750）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #750 SVARC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.1134%/d 唔入）；claimable flat
- **禁**：≠SVARC／UVRC／ARAC 同構；MEANREV_STAT

## 機制（≠SVARC／UVRC／ARAC）

- lag-1 中心化互相關：`ρ = mean((V−μ_V)(|r_lag|−μ_|r|)) / √(var_V·var_|r|)`；demean → UvarcFail／Clear／Both
- ≠ SVARC（s×|r_lag|）；≠ UVRC（V×r_lag）；≠ ARAC（|r| 自相關）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs SVARC／UVRC／ARAC path divergence）；**待本機預篩密封**。下一＝`range-autocorr-proxy-shock-htf`。
