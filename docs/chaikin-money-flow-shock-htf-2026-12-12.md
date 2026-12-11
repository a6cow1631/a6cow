# chaikin-money-flow-shock-htf — Track2 Q2M

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2m-cmf-shock-htf-a730`（stack on Q2L／#482）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- `mfm = CLV`；`mfv = mfm·V`；`cmf_raw = Σmfv/ΣV` over LOOK
- demean；`cmf_z`／`cmf_level` → CmfFail／Clear／Both
- ≠ single-bar CLV SKIP（#446／#472）；≠ EOM；≠ FI；≠ BAR_PATTERN；≠ MEANREV_STAT

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`ulcer-index-shock-htf`。
