# quote-absolute-return-volume-change-magnitude-gap-proxy-shock-htf — Track2 Q2HC

整理時間：2026-12-12 12:19（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hc-quote-absolute-return-volume-change-magnitude-gap-proxy-shock-htf-a730`  
Base：`cursor/q2hb-quote-absolute-return-volume-change-disagreement-proxy-shock-htf-a730`  
Seal parent：`3ef6bd5efc1ba9c4f5b04d0b99561e50f6fb8d8d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈0.6234 is not a daily rate and is not the seal. Handed for local seal.

## 上游
- #1087 QARVCD：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 3／6；full 24 ran；best nonpass ≈0.1537%/日 not admitted；sealed `3ef6bd5efc1ba9c4f5b04d0b99561e50f6fb8d8d`
- merge-base of this tip with that seal equals `3ef6bd5e`
- #1087 stays sealed. #1088, #1082, #1069, #1067, and #1033 stay unsealed. None of those heads is an ancestor of this tip.

## 機制
- Live series：inside WIN=24, mean absolute difference between the absolute close-step change size and the tick-volume change size, each scaled by its own window mean
- A comparable bar has a nonzero step change and a nonzero volume change
- 0 = the two change sizes stay in the same proportion；larger = the change sizes diverge
- Need at least 8 comparable bars, otherwise the bar stays unset
- `compute_qarvcmg_z_level` calls `quote_absolute_return_volume_change_magnitude_gap_series`. Change-sign disagreement, rank gap, Spearman, peak lag, and QHVARS exist only as peer helpers.
- Modes：QarvcmgFail／QarvcmgClear／QarvcmgBoth
- Geometry assert：GEOM_OK. Early ≈0.6234 is a geometry probe, not a daily rate.
- Geometry：early ≈0.6234，late ≈0.1667，std ≈0.3158
- vs QARVCD mean abs ≈0.5449 corr ≈0.313
- vs QARVRG mean abs ≈0.4598 corr ≈−0.780
- vs Spearman mean abs ≈0.4925 corr ≈0.783
- vs UVRC mean abs ≈0.2408 corr ≈0.616
- vs unsigned volume-return corr mean abs ≈1.0808 corr ≈0.140
- vs QARVPL mean abs ≈0.4314 corr ≈−0.250
- vs QHVARS mean abs ≈0.2589 corr ≈0.701
- vs QVPS mean abs ≈0.3442 corr ≈0.005
- vs QARTC mean abs ≈0.2734 corr ≈−0.018
- vs QRCPVC mean abs ≈0.4576 corr ≈−0.041

## 成績
Local seal has not returned. No daily rate is claimed from geometry.

## Evidence
Cloud geometry probe only. Local reseal runs on DESKTOP-PKSLKH3.
