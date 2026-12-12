# quote-absolute-return-volume-change-disagreement-proxy-shock-htf — Track2 Q2HB

整理時間：2026-12-12 12:16（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hb-quote-absolute-return-volume-change-disagreement-proxy-shock-htf-a730` · PR #1087  
Tip SHA：`211d542a04222a2b98c63f521b7b464b34213916`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈1.0000 is not a daily rate and is not the seal. This note records the local reseal.

## 上游
- #1083 QARVRG：PRESCREEN_FAIL 0／6；sealed `041e23038a70558479c86621ba2bc28fb56f8264`
- merge-base of this tip with that seal equals `041e23038a70558479c86621ba2bc28fb56f8264`
- #1082, #1084, #1085, #1074, #1071, #1069, #1067, and #1033 are not ancestors. #1082 stays unsealed.

## 機制
- Live series：inside WIN=24, share of comparable bars whose absolute close-step change and tick-volume change disagree in sign
- Comparable means both changes are nonzero. Need at least 8 comparable bars.
- 0 = the two changes always share a sign；1 = the two changes always disagree
- `compute_qarvcd_z_level` calls `quote_absolute_return_volume_change_disagreement_series`
- Not #1084 close-volume step-sign agreement, not #1083 rank gap, not Spearman of those ranks, not UVRC, and not peak lag
- Modes：QarvcdFail／QarvcdClear／QarvcdBoth
- Geometry assert：GEOM_OK. Early ≈1.0000 remains a geometry probe.

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QARVCDHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.1537%/日**（XAUUSD H1 QarvcdBoth，n_is=255，e_is=+0.0191，e_oos=+0.2006；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were XAUUSD H1 QarvcdFail, QarvcdClear, and QarvcdBoth. Those three cells later failed the admission book: knife e_is, n_is<100, or IS≪OOS. No cell passed.

## Evidence
`research/evidence/thick_edge_quote_absolute_return_volume_change_disagreement_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qarvcd_seal_run.log`
