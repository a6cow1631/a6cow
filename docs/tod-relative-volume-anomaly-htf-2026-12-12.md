# tod-relative-volume-anomaly-htf — Track2 Q2G

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2g-trva-shock-htf-a730`（stack on Q2F／#464）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 機制

- Prefer tick_volume → volume → HL proxy
- `rvol_tod = V[i] / mean(V same UTC hour in look)`（≠ contiguous RVOL thrust）
- demean；`trva_z`／`trva_level` → TrvaFail／Clear／Both
- ≠ SOI overlap／off；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ RVOL SKIP

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`london-ny-handoff-pressure-htf`。
