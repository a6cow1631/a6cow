# amihud-illiquidity-proxy-shock-htf — Track2 Q2CF（非指標・Amihud ILLIQ demean-z）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cf-amihud-illiquidity-proxy-shock-htf-a730`（stack on Q2CE／#678）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #674 RQT：**PRESCREEN_FAIL 0／6**
- #678 FZS：**PRESCREEN_FAIL 0／6**（claimable flat）
- **禁**：HIGHER_MOMENT_JUMP_PAUSE；edge-spread（≅ESP）；BAR_PATTERN_PAUSE

## 機制

- Amihud（2002）`ILLIQ = mean(|r|/V, AMIHUD_WIN=12)`；demean over look → AilFail／Clear／Both
- ≠ classic `amihud-illiquidity-htf`（AmihudFade／With／Both climax→fade）
- ≠ LDU（look-coupled mean(|r|/V, look) demean）；≠ FZS；≠ RQT；≠ KYL；≠ CSP；≠ RCV；≠ ESP

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`pastor-stambaugh-liquidity-proxy-shock-htf`。
