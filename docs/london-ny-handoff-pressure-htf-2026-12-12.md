# london-ny-handoff-pressure-htf — Track2 Q2H

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2h-lnhp-shock-htf-a730`（stack on Q2G／#466）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #464 SOI：**PRESCREEN_FAIL 0／6**
- #466 TRVA：**PRESCREEN_FAIL 0／6**

## 機制（密封前鎖死）

- Handoff＝UTC hour ∈ [15, 18)（窄於 SOI overlap [13,17)）
- Prefer tick_volume → volume → HL proxy
- `p_on = Σ(sign(c−o)·V)_handoff / ΣV_handoff`
- `p_off` 同理 off-handoff；`pressure = p_on − p_off`
- demean；`lnhp_z`／`lnhp_level` → LnhpFail／Clear／Both
- ≠ SOI unsigned on／off volume ratio；≠ TRVA same-hour RVOL；≠ MEANREV_STAT；≠ SESSION_RANGE；≠ RVOL thrust

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`close-location-value-shock-htf`。
