# quote-absolute-step-change-size-modal-share-proxy-shock-htf — Track 2 Q2HI

整理時間：2026-12-12 13:20（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hi-quote-absolute-step-change-size-modal-share-proxy-shock-htf-a730`  
Mechanism commit：`cea1e5ba0504d86fe45c5dc629538adaf59ec9b4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal. Handed for local seal only.

## 上游
- #1106 QASCSR：PRESCREEN_FAIL 0／6；full 24 not run；sealed `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`
- Best nonpass ≈0.0576%/day not admitted.
- Merge-base equals that #1106 seal.
- #1106 stays sealed. Do not replace #1106.
- #1104 change-size skew is held unsealed. This branch is not stacked on #1104.
- #1100, #1098, #1093, and #1090 stay sealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：inside WIN=24, share of absolute close-step change sizes that match the most common change size
- Change size is `abs(abs(c[k]-c[k-1]) - abs(c[k-1]-c[k-2]))`
- A match uses relative tolerance 1e-6
- Need at least 9 change sizes
- 1 = every change size matches the mode；nearer 0 = the mode covers few samples
- This is a mode count. It is not a rise share, skew, kurtosis, jump, dispersion, or lag-1 correlation.
- `compute_qascms_z_level` calls `quote_absolute_step_change_size_modal_share_series`.
- Not QASCSR #1106 change-size rise share. Not QASCSP #1100 change-size persistence. Not QASCSD #1098 change-size dispersion. Not CSSD #1085 close-step size dispersion. Not QASCRS #1093 reversal share. Not CSHR #1076 shrink share. Not QARVCMG #1090 magnitude gap. Not QARVCD #1087 sign disagreement. Not QARVRG #1083 rank gap. Not QARVPL #1079 peak lag. Not return autocorrelation.
- Modes：QascmsFail／QascmsClear／QascmsBoth
- Geometry assert：GEOM_OK. Early ≈0.8333, late ≈0.2083, std ≈0.3066. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| QASCSR #1106 change-size rise share | ≈0.3162 | ≈−0.5837 |
| QASCSP #1100 change-size persistence | ≈0.2625 | ≈0.5737 |
| QASCSD #1098 change-size dispersion | ≈0.4535 | ≈−0.0934 |
| QASCRS #1093 reversal share | ≈0.4974 | ≈−0.2820 |
| CSHR #1076 shrink share | ≈0.3062 | ≈−0.2789 |
| CSSD #1085 close-step size dispersion | ≈0.3742 | ≈−0.1875 |
| QARVCMG #1090 magnitude gap | ≈0.3007 | ≈0.0553 |
| QARVCD #1087 sign disagreement | ≈0.4383 | ≈−0.0921 |
| QARVRG #1083 rank gap | ≈0.3325 | ≈0.0412 |
| QARVPL #1079 peak lag | ≈0.3130 | ≈0.0745 |
| Spearman of volume and absolute return | ≈0.8228 | ≈−0.0662 |
| UVAC | ≈0.2909 | ≈0.1087 |
| UVRC | ≈0.3311 | ≈−0.2597 |
| return autocorrelation | ≈0.4972 | ≈0.0035 |
| QVSK volume skew | ≈0.5407 | ≈0.0119 |

Nearest sealed series it is not: QASCSR #1106 change-size rise share, corr ≈−0.5837.

## 成績
Local seal not run on this cloud tip. Geometry is not a daily rate and is not the seal.

## Cloud vs local
- Cloud：tip handed without a committed prescreen result. Not a seal. Geometry is not a seal.
- Local：seal desk runs the prescreen. Claimable stays ≈0.2782%/day until a local seal says otherwise.
