# ulcer-index-shock-htf — Track2 Q2N

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2n-ulcer-shock-htf-a730`（stack on Q2M／#484）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #482 EOM：**ZERO_FAMILY_EXHAUSTED 0／24**（預篩 1／6；近失≈0.0631%）
- #484 CMF：**PRESCREEN_FAIL 0／6**

## 機制（密封前鎖死）

- LOOK 內 peak＝max(close)；`dd% = 100·(close−peak)/peak`
- `UI = sqrt(mean(dd%²))`；demean；`ulcer_z`／`ulcer_level` → UlcerFail／Clear／Both
- ≠ CMF；≠ EOM；≠ FI；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`mass-index-shock-htf`。
