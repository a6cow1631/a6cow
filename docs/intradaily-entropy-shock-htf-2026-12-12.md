# intradaily-entropy-shock-htf — Track2 Q2J

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2j-ies-shock-htf-a730`（stack on Q2H／#471 sealed tip）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #471 LNHP：**PRESCREEN_FAIL 0／6**
- #472 CLVS：**SKIP** ≅ track1 #446

## 機制（密封前鎖死）

- Prefer tick_volume → volume → HL proxy
- LOOK 內按 UTC hour：`p_h = V_h / ΣV`；`H = −Σ p_h ln p_h`
- demean；`ies_z`／`ies_level` → IesFail／Clear／Both
- ≠ path-entropy（binary up／down sign H）；≠ CLV；≠ LNHP；≠ MEANREV_STAT；≠ SESSION_RANGE

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`force-index-shock-htf`。
