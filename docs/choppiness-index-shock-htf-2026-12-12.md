# choppiness-index-shock-htf — Track2 Q2P

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2p-chop-shock-htf-a730`（stack on Q2O／#487）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #486 Ulcer：**ZERO_FAMILY_EXHAUSTED 0／24**
- #487 Mass：**PRESCREEN_FAIL 0／6**

## 機制（密封前鎖死）

- `CHOP = 100 · log10(ΣTR / (maxH−minL)) / log10(LOOK)`
- demean；`chop_z`／`chop_level` → ChopFail／Clear／Both
- ≠ Mass；≠ Ulcer；≠ path-entropy；≠ BAR_PATTERN；≠ MEANREV_STAT；≠ SESSION_RANGE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`true-strength-index-shock-htf`。
