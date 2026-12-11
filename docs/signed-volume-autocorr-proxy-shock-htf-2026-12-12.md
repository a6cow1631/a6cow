# signed-volume-autocorr-proxy-shock-htf — Track2 Q2CP（非指標・簽署量滯後 1 自相關）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cp-signed-volume-autocorr-proxy-shock-htf-a730`（stack on Q2CO／#709）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #709 TSA：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0862%/d 唔入）；claimable flat
- **禁**：≠TSA sign-only；≠#654 SFL same-sign rate；MEANREV_STAT；HIGHER_MOMENT_JUMP；BAR_PATTERN

## 機制（≠TSA／SFL）

- Lillo–Farmer on **signed volume**：`ρ = mean(s·s_lag) / mean(s²)`；demean → SvacFail／Clear／Both
- ≠ TSA（`ρ` of `sign(s)` only）；≠ SFL（mean(same-sign rate)）；≠ SVP run_len；≠ classic SvacFade／With／Both

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過（含 vs TSA／SFL path divergence）；**待本機預篩密封**。下一＝`unsigned-volume-autocorr-proxy-shock-htf`。
