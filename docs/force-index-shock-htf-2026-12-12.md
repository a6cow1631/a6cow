# force-index-shock-htf — Track2 Q2K

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2k-fi-shock-htf-a730`（stack on Q2J／#475）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- Prefer tick_volume → volume → HL proxy
- `fi_raw = log(close/close_prev) · V`
- demean；`fi_z`／`fi_level` → FiFail／Clear／Both
- ≠ IES hour-volume Shannon；≠ LNHP；≠ TVA；≠ CLV；≠ MEANREV_STAT；≠ SESSION_RANGE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`ease-of-movement-shock-htf`。
