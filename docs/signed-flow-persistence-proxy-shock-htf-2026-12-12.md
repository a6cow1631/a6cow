# signed-flow-persistence-proxy-shock-htf — Track2 Q2BW（非指標・同號 signed-flow 持續率）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2bw-signed-flow-persistence-proxy-shock-htf-a730`（stack on Q2BV／#649）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #646 OVD：**PRESCREEN_FAIL 0／6**
- #649 BNP：**PRESCREEN_FAIL 0／6**（claimable flat）
- **禁**：`outside-bar-proxy`（BAR_PATTERN_PAUSE：outside／inside／NR7／WR7）

## 機制

- `CLV=(C−L)/max(H−L,ε)`；`s=V·(2·CLV−1)`；`σ=sign(s)`
- `same=1` if `σ[i]=σ[i−1]≠0` else `0`；`sfl=mean(same, look)`；demean → SflFail／Clear／Both
- ≠ TSA climax；≠ SVP run_len；≠ TAI；≠ OFI；≠ IPP；≠ FTX；≠ MKO；≠ ASP；≠ QIB；≠ MSK；≠ BKP；≠ BNP；≠ OVD；≠ WKI；≠ REP；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ quote-slope-htf；≠ RACB；≠ cross-breadth；≠ HistVol；≠ ATR-pct；≠ catalog；≠ HCW

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`microprice-deviation-proxy-shock-htf`。
