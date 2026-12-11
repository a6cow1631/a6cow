# effective-tick-proxy-shock-htf — Track2 Q2CH（非指標・Holden Effective Tick demean-z）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ch-effective-tick-proxy-shock-htf-a730`（stack on Q2CG／#686）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #681 AIL：**PRESCREEN_FAIL 0／6**
- #686 PSL：**PRESCREEN_FAIL 0／6**（claimable flat）
- **禁**：≠#620 ESP／已封 spread 同構（CSP／RCV／RSP／FZS 等）；HIGHER_MOMENT_JUMP_PAUSE；BAR_PATTERN_PAUSE

## 機制

- Holden（2009）Effective Tick：`τ=median(|ΔP|>0)`；F1／F2／F4／F8；`S=τ·(1U1+2U2+4U4+8U8)`；demean → EtkFail／Clear／Both
- ≠ ESP #620（`2|c−mid|/mid` 同期有效價差）
- ≠ classic `effective-tick-htf`（EtFade／With／Both climax→fade）
- ≠ CSP；≠ RCV；≠ RSP；≠ FZS；≠ PSL；≠ AIL；≠ LDU；≠ KYL

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`holden-edge-proxy-shock-htf`。
