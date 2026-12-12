# quote-absolute-step-change-reversal-share-proxy-shock-htf — Track 2 Q2HD

整理時間：2026-12-12 12:24（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hd-quote-absolute-step-change-reversal-share-proxy-shock-htf-a730`  
Mechanism commit：`d19f6069cd1014935e8b8442711d940f7b10b966`
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈0.8500 is not a daily rate and is not the seal.

## 上游
- #1090 QARVCMG：ZERO_FAMILY_EXHAUSTED 0／24；sealed `da3c89d66ece1e8568fc4b56782f1bc79582cce8`
- Required merge-base is that #1090 seal. #1090 stays sealed.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：inside WIN=24, share of comparable bars whose absolute close-step change reverses sign versus the previous absolute close-step change
- A comparable bar has two consecutive nonzero step-size changes. Need at least 8 comparable bars.
- 0 = step-size changes never reverse；1 = every consecutive step-size change reverses
- `compute_qascrs_z_level` calls `quote_absolute_step_change_reversal_share_series`.
- Nearest sealed series it is not：CSHR #1076 close-step shrink share. Shrink share stays near 0.50 while reversal share switches. Also not QARVCMG #1090 change-magnitude gap, not QARVCD #1087 change-sign disagreement, not CSSR #1089 latest-step rank, not CSSD #1085 step-size dispersion, and not return autocorrelation.
- Modes：QascrsFail／QascrsClear／QascrsBoth
- Geometry assert：GEOM_OK. Early ≈0.8500, late ≈0.1250, std ≈0.3564.
- vs CSHR mean abs ≈0.3514 corr ≈0.032
- vs QARVCMG mean abs ≈0.3795 corr ≈0.003
- vs QARVCD mean abs ≈0.3504 corr ≈0.021
- vs QARVRG mean abs ≈0.3531 corr ≈0.097
- vs Spearman mean abs ≈0.6085 corr ≈−0.112
- vs UVRC mean abs ≈0.5887 corr ≈−0.090
- vs unsigned volume-return corr mean abs ≈1.1650 corr ≈−0.211
- vs QARVPL mean abs ≈0.3503 corr ≈0.141
- vs QHVARS mean abs ≈0.3584 corr ≈−0.116
- vs QRCPVC mean abs ≈0.5648 corr ≈−0.042
- vs return autocorrelation mean abs ≈1.4686 corr ≈0.674

## 成績
Local seal has not run. No daily-rate claim.

## Evidence
Awaiting local seal on DESKTOP-PKSLKH3.
