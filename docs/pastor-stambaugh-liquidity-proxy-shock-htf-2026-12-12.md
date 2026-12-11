# pastor-stambaugh-liquidity-proxy-shock-htf — Track2 Q2CG（非指標・PS L=−γ demean-z）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cg-pastor-stambaugh-liquidity-proxy-shock-htf-a730`（stack on Q2CF／#681）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #678 FZS：**PRESCREEN_FAIL 0／6**
- #681 AIL：**PRESCREEN_FAIL 0／6**（claimable flat）
- **禁**：HIGHER_MOMENT_JUMP_PAUSE；edge-spread（≅ESP）；BAR_PATTERN_PAUSE

## 機制

- Pastor–Stambaugh（2003）`r_{t+1}∼θ+φr+γ·sign(r)·V`；`L=−γ`（PS_WIN=20）；demean → PslFail／Clear／Both
- ≠ classic `pastor-stambaugh-liquidity-htf`（PsFade／With／Both climax→fade）
- ≠ AIL；≠ LDU；≠ FZS；≠ RQT；≠ KYL；≠ CSP；≠ RCV；≠ ESP

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`effective-tick-proxy-shock-htf`。
