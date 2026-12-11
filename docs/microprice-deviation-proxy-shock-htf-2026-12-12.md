# microprice-deviation-proxy-shock-htf — Track2 Q2BX（非指標・microprice−mid 偏離）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bx-microprice-deviation-proxy-shock-htf-a730`（stack on Q2BW／#654）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #649 BNP：**PRESCREEN_FAIL 0／6**
- #654 SFL：**ZERO_FAMILY_EXHAUSTED 0／24**（claimable flat）
- **禁**：outside／inside／NR7／WR7（BAR_PATTERN_PAUSE）

## 機制

- `mid=(H+L)/2`；`up=H−max(O,C)`；`dn=min(O,C)−L`
- `mp=(H·dn + L·up)/max(up+dn, ε)`；`mpd=(mp−mid)/|mid|`；mean → demean → MpdFail／Clear／Both
- ≠ MQD；≠ BKP／MSK；≠ SFL；≠ TAI；≠ OFI；≠ IPP；≠ FTX；≠ MKO；≠ ASP；≠ QIB；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`absorption-ratio-proxy-shock-htf`。
