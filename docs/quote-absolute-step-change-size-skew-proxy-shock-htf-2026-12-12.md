# quote-absolute-step-change-size-skew-proxy-shock-htf — Track 2 Q2HG

整理時間：2026-12-12 12:49（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hg-quote-absolute-step-change-size-skew-proxy-shock-htf-a730`  
Mechanism commit：`43bfb93c0c68d0fb0178496c06509e2aac92c6c7`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal. Handed for local seal only.

## 上游
- #1100 QASCSP：PRESCREEN_FAIL 0／6；full 24 not run；sealed `947486ab03ce8633c6ffbf0ed019eace5cc5fbff`
- Best nonpass ≈0.0805%/day not admitted.
- Merge-base equals that #1100 seal.
- #1100 stays sealed. Do not replace #1100.
- #1098, #1093, and #1090 stay sealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：inside WIN=24, `abs(skew) / (1 + abs(skew))` of absolute close-step change sizes
- Change size is `abs(abs(c[k]-c[k-1]) - abs(c[k-1]-c[k-2]))`
- Skew is population skew `mean(((x - mean) / std) ** 3)`
- Need at least 8 change sizes and std > 1e-12
- 0 = a symmetric change-size distribution；nearer 1 = a one-sided change-size distribution
- `compute_qascsk_z_level` calls `quote_absolute_step_change_size_skew_series`.
- Not QASCSP #1100 change-size persistence. Not QASCSD #1098 change-size dispersion. Not CSSD #1085 close-step size dispersion. Not QASCRS #1093 reversal share. Not CSHR #1076 shrink share. Not QARVCMG #1090 magnitude gap. Not QARVCD #1087 sign disagreement. Not QARVRG #1083 rank gap. Not QARVPL #1079 peak lag. Not return autocorrelation. Not QVSK volume skew.
- Modes：QascskFail／QascskClear／QascskBoth
- Geometry assert：GEOM_OK. Early ≈0.6215, late ≈0.0000, std ≈0.3046. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| QASCSP #1100 change-size persistence | ≈0.3679 | ≈−0.0548 |
| QASCSD #1098 change-size dispersion | ≈0.3026 | ≈−0.6557 |
| QASCRS #1093 reversal share | ≈0.6182 | ≈−0.4040 |
| CSHR #1076 shrink share | ≈0.3094 | ≈0.3878 |
| CSSD #1085 close-step size dispersion | ≈0.2960 | ≈0.2078 |
| QARVCMG #1090 magnitude gap | ≈0.3200 | ≈−0.6059 |
| QARVCD #1087 sign disagreement | ≈0.6116 | ≈−0.0505 |
| QARVRG #1083 rank gap | ≈0.4329 | ≈0.0959 |
| QARVPL #1079 peak lag | ≈0.3820 | ≈−0.2068 |
| Spearman of volume and absolute return | ≈0.5093 | ≈−0.1011 |
| UVAC | ≈0.2992 | ≈0.1287 |
| UVRC | ≈0.3743 | ≈−0.1132 |
| return autocorrelation | ≈0.3053 | ≈−0.1696 |
| QVSK volume skew | ≈0.3942 | ≈0.0198 |

Nearest sealed series it is not: QASCSD #1098 change-size dispersion, corr ≈−0.6557. QASCSP #1100 is the previous live series and corr ≈−0.0548. Magnitude gap corr ≈−0.6059.

## 成績
Local seal has not been run. This tip is handed for local seal. Geometry is not a daily rate.
