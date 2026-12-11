# realized-quarticity-proxy-shock-htf — Track2 Q2CD（非指標・realized quarticity Σr⁴）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cd-realized-quarticity-proxy-shock-htf-a730`（stack on Q2CC／#670）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #667 CSP：**ZERO_FAMILY_EXHAUSTED 0／24**
- #670 KYL：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0412%/d 唔入；claimable flat）
- **禁**：edge-spread（≅ESP #620）；outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `r = close[i]/close[i−1] − 1`；`RQ = sum(r⁴, look)`；demean → RqtFail／Clear／Both
- ≠ HistVol（Σr²）；≠ HIGHER_MOMENT_JUMP（暫停目錄）；≠ KYL；≠ LDU；≠ IAS；≠ PID；≠ ABR；≠ VPT；≠ CSP；≠ RCV；≠ ESP；≠ RSP；≠ BAB；≠ FTX；≠ TAI；≠ QLT；≠ Ulcer；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`fht-zero-return-spread-proxy-shock-htf`。
