# quote-absolute-return-volume-change-disagreement-proxy-shock-htf — Track2 Q2HB

整理時間：2026-12-12 12:13（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hb-quote-absolute-return-volume-change-disagreement-proxy-shock-htf-a730`  
Base：`cursor/q2ha-quote-absolute-return-volume-rank-gap-proxy-shock-htf-a730`  
Seal parent：`041e23038a70558479c86621ba2bc28fb56f8264`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈1.0000 is not a daily rate and is not the seal. Handed for local seal.

## 上游
- #1083 QARVRG：PRESCREEN_FAIL 0／6；full 24 skipped；all six cells e_is≤0；best nonpass ≈0.0065%/日 not admitted；sealed `041e23038a70558479c86621ba2bc28fb56f8264`
- merge-base of this tip with that seal equals `041e2303`
- #1083 stays sealed. #1082, #1069, #1067, and #1033 stay unsealed. None of those heads is an ancestor of this tip.

## 機制
- Live series：inside WIN=24, share of comparable bars whose absolute close-step change and tick-volume change disagree in sign
- A comparable bar has a nonzero step change and a nonzero volume change
- 0 = the two changes always share a sign；1 = the two changes always disagree
- Need at least 8 comparable bars, otherwise the bar stays unset
- `compute_qarvcd_z_level` calls `quote_absolute_return_volume_change_disagreement_series`. Rank gap, Spearman, peak lag, and QHVARS exist only as peer helpers.
- Modes：QarvcdFail／QarvcdClear／QarvcdBoth
- Geometry assert：GEOM_OK. Early ≈1.0000 is a geometry probe, not a daily rate.
- Geometry：early ≈1.0000，late ≈0.0000，std ≈0.4889
- vs QARVRG mean abs ≈0.3936 corr ≈0.508
- vs Spearman mean abs ≈0.8085 corr ≈−0.519
- vs UVRC mean abs ≈0.5211 corr ≈0.544
- vs unsigned volume-return corr mean abs ≈1.1837 corr ≈0.017
- vs QARVPL mean abs ≈0.4754 corr ≈0.018
- vs QHVARS mean abs ≈0.4849 corr ≈−0.487
- vs QVPS mean abs ≈0.4709 corr ≈0.003
- vs QARTC mean abs ≈0.4847 corr ≈0.394
- vs QVCUR mean abs ≈0.4972 corr ≈0.005
- vs QVTC mean abs ≈0.4840 corr ≈−0.004
- vs QCDVG mean abs ≈33.9215 corr ≈0.005

## 成績
Local seal has not returned. No daily rate is claimed from geometry.

## Evidence
Cloud geometry probe only. Local reseal runs on DESKTOP-PKSLKH3.
