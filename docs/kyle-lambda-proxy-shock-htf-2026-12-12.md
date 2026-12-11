# kyle-lambda-proxy-shock-htf — Track2 Q2CC（非指標・Kyle λ=|ΔP|/|Σs|）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cc-kyle-lambda-proxy-shock-htf-a730`（stack on Q2CB／#667）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #664 RCV：**ZERO_FAMILY_EXHAUSTED 0／24**
- #667 CSP：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0236%/d 唔入；claimable flat）
- **禁**：`edge-spread-proxy`（同構 #620 ESP ZERO）；outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `s=V·(2·CLV−1)`；`W=IMPACT_WIN=4`
- `dP=close[i]−close[i−W]`；`Σs=sum(s[i−W+1…i])`；`λ=|dP|/max(|Σs|,ε)`
- `kyl=mean(λ, look)`；demean → KylFail／Clear／Both
- ≠ kyle climax／fade HTF；≠ LDU Amihud |r|/V；≠ IAS；≠ PID；≠ ABR；≠ VPT；≠ CSP；≠ RCV；≠ ESP；≠ RSP；≠ BAB；≠ FTX；≠ TAI；≠ QLT；≠ OFI；≠ IPP；≠ MKO；≠ ASP；≠ QIB；≠ BKP／MSK；≠ MQD；≠ SFL；≠ MPD；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`realized-quarticity-proxy-shock-htf`。
