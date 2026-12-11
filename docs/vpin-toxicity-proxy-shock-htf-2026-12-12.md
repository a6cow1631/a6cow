# vpin-toxicity-proxy-shock-htf — Track2 Q2BZ（非指標・volume-clock VPIN 毒性）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bz-vpin-toxicity-proxy-shock-htf-a730`（stack on Q2BY／#660）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #657 MPD：**ZERO_FAMILY_EXHAUSTED 0／24**
- #660 ABR：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0715%/d 唔入；claimable flat）
- **禁**：outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `s=V·(2·CLV−1)`；等量桶 `V_bucket=median(V)·BUCKET_BARS`（BUCKET_BARS=5）
- 桶毒性 `τ=|Σs|/ΣV` 映回棒；`vpt=mean(τ, look)`；demean → VptFail／Clear／Both
- ≠ FTX 固定窗 body 毒性；≠ vpin-toxicity-proxy climax／fade；≠ ABR |s|/range；≠ OFI；≠ absorption-delta；≠ Amihud；≠ VDE；≠ SFL；≠ MPD；≠ MQD；≠ BKP／MSK；≠ TAI；≠ IPP；≠ MKO；≠ ASP；≠ QIB；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`roll-cov-proxy-shock-htf`。
