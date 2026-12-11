# roll-cov-proxy-shock-htf — Track2 Q2CA（非指標・Roll lag-1 報酬共變）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2ca-roll-cov-proxy-shock-htf-a730`（stack on Q2BZ／#662）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #660 ABR：**ZERO_FAMILY_EXHAUSTED 0／24**
- #662 VPT：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0191%/d 唔入；claimable flat）
- **禁**：outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `dp=close[t]−close[t−1]`；`g1=Cov(dp, dp_lag)` over `COV_WIN=12`
- `rcv_bar=max(−g1, 0)`；`rcv=mean(rcv_bar, look)`；demean → RcvFail／Clear／Both
- ≠ roll-effective-spread climax／fade；≠ ESP／RSP／BAB；≠ VPT；≠ FTX；≠ ABR；≠ Kyle；≠ Amihud；≠ VDE；≠ SFL；≠ MPD；≠ OFI；≠ TAI；≠ IPP；≠ MKO；≠ ASP；≠ QIB；≠ BKP／MSK；≠ MQD；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`corwin-schultz-proxy-shock-htf`。
