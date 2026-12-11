# relative-volume-burst-proxy-shock-htf — Track2 Q2DI（非指標・short/long volume burst）

整理時間：2026-12-12（香港時間 UTC+8）  
Branch：`cursor/q2di-relative-volume-burst-proxy-shock-htf-a730`（stack on Q2DH／#784）  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。

## 上游

- #784 GVOLC：**ZERO_FAMILY_EXHAUSTED 0／24**（近≈0.0681%/d）；seal `53a8263e`；claimable flat
- **SKIP** `signed-gap-return-crosscorr`／任何 gap／OPENING_GAP isomorphic tip

## 機制（≠RVOL-thrust／×vol／gap）

- `B = mean(V,6) / mean(V,24)` short/long burst ratio；demean → RelvbFail／Clear／Both
- ≠ relative-volume-thrust（RVOL≥2.0 With/Fade）；≠ relative-volume-shock SKIP；≠ TOD-RVOL；≠ TVA
- ≠ #771–#784 range/wick/body/CL/gap × vol crosscorr

## 預篩

EURUSD＋XAUUSD H1；`n_is≥50 ∧ e_is>0` 先升 24 格。本機密封交 **bc-0e091b20**。`_safe_sim` retained。

## 狀態

Scaffold＋幾何 assert 過；**待本機預篩密封**。下一＝`signed-volume-burst-proxy-shock-htf`。
