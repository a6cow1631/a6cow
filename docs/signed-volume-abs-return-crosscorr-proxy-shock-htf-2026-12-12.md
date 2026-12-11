# signed-volume-abs-return-crosscorr-proxy-shock-htf — Track2 Q2CX（非指標・簽署量×絕對回報互相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cx-signed-volume-abs-return-crosscorr-proxy-shock-htf-a730`（stack on Q2CW／#744）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #744 ARAC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.1129%/d 唔入）；claimable flat
- **禁**：≠ARAC／TSARC／SVRC 同構；MEANREV_STAT

## 機制（≠ARAC／TSARC／SVRC）

- lag-1 中心化互相關：`ρ = mean((s−μ_s)(|r_lag|−μ_|r|)) / √(var_s·var_|r|)`；demean → SvarcFail／Clear／Both
- ≠ ARAC（|r| 自相關）；≠ TSARC（σ×|r_lag|）；≠ SVRC（s×r_lag）

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs ARAC／TSARC／SVRC path divergence）；**待本機預篩密封**。下一＝`unsigned-volume-abs-return-crosscorr-proxy-shock-htf`。
