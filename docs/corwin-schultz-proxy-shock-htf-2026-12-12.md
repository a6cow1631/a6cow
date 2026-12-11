# corwin-schultz-proxy-shock-htf — Track2 Q2CB（非指標・Corwin–Schultz HL 價差）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2cb-corwin-schultz-proxy-shock-htf-a730`（stack on Q2CA／#664）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #662 VPT：**ZERO_FAMILY_EXHAUSTED 0／24**
- #664 RCV：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0156%/d 唔入；claimable flat）
- **禁**：outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- Corwin–Schultz（2012）兩棒 HL：`β`／`γ`／`α` → `S=2(e^α−1)/(1+e^α)`（無效／S<0 → 0）
- `csp=mean(S, look)`；demean → CspFail／Clear／Both
- ≠ CS climax／fade HTF；≠ RCV Roll −g1；≠ roll-effective-spread；≠ ESP／RSP／BAB；≠ VPT；≠ FTX；≠ ABR；≠ Kyle；≠ Amihud；≠ VDE；≠ SFL；≠ MPD；≠ OFI；≠ TAI；≠ IPP；≠ MKO；≠ ASP；≠ QIB；≠ BKP／MSK；≠ MQD；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`edge-spread-proxy-shock-htf`。
