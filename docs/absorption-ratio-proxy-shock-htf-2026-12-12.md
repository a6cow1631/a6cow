# absorption-ratio-proxy-shock-htf — Track2 Q2BY（非指標・|signed-vol|/range 吸收強度）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2by-absorption-ratio-proxy-shock-htf-a730`（stack on Q2BX／#657）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #654 SFL：**ZERO_FAMILY_EXHAUSTED 0／24**
- #657 MPD：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0942%/d 唔入；claimable flat）
- **禁**：outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `CLV=(C−L)/max(H−L,ε)`；`s=V·(2·CLV−1)`；`abr_bar=|s|/max(H−L,ε)`
- `abr=mean(abr_bar, look)`；demean → AbrFail／Clear／Both
- ≠ absorption-delta 雙閘；≠ Amihud |r|/V；≠ VDE；≠ SFL；≠ MPD；≠ MQD；≠ BKP／MSK；≠ TAI；≠ OFI；≠ IPP；≠ FTX；≠ MKO；≠ ASP；≠ QIB；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`vpin-toxicity-proxy-shock-htf`。
