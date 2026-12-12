# quote-absolute-step-change-size-rise-share-proxy-shock-htf — Track 2 Q2HH

整理時間：2026-12-12 12:52（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hh-quote-absolute-step-change-size-rise-share-proxy-shock-htf-a730`  
Mechanism commit：`a665640b0312c451962d3d7655d421e7fd857a12`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal. Handed for local seal only.

## 上游
- #1100 QASCSP：PRESCREEN_FAIL 0／6；full 24 not run；sealed `947486ab03ce8633c6ffbf0ed019eace5cc5fbff`
- Best nonpass ≈0.0805%/day not admitted.
- Merge-base equals that #1100 seal.
- #1100 stays sealed. Do not replace #1100.
- #1104 change-size skew is held unsealed. This branch is not stacked on #1104.
- #1098, #1093, and #1090 stay sealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：inside WIN=24, share of consecutive absolute close-step change-size pairs where the later size is strictly larger
- Change size is `abs(abs(c[k]-c[k-1]) - abs(c[k-1]-c[k-2]))`
- Need at least 8 comparable pairs
- 1 = every later change size is larger；0 = no later change size is larger
- This is a rise count. It is not a skew, kurtosis, jump, dispersion, or lag-1 correlation.
- `compute_qascsr_z_level` calls `quote_absolute_step_change_size_rise_share_series`.
- Not QASCSP #1100 change-size persistence. Not QASCSD #1098 change-size dispersion. Not CSSD #1085 close-step size dispersion. Not QASCRS #1093 reversal share. Not CSHR #1076 shrink share. Not QARVCMG #1090 magnitude gap. Not QARVCD #1087 sign disagreement. Not QARVRG #1083 rank gap. Not QARVPL #1079 peak lag. Not return autocorrelation.
- Modes：QascsrFail／QascsrClear／QascsrBoth
- Geometry assert：GEOM_OK. Early ≈0.8000, late ≈0.2000, std ≈0.2943. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| QASCSP #1100 change-size persistence | ≈0.2916 | ≈0.0120 |
| QASCSD #1098 change-size dispersion | ≈0.2846 | ≈0.0022 |
| QASCRS #1093 reversal share | ≈0.5122 | ≈0.0344 |
| CSHR #1076 shrink share | ≈0.2910 | ≈0.0737 |
| CSSD #1085 close-step size dispersion | ≈0.3057 | ≈−0.3376 |
| QARVCMG #1090 magnitude gap | ≈0.2941 | ≈−0.0343 |
| QARVCD #1087 sign disagreement | ≈0.4507 | ≈0.0392 |
| QARVRG #1083 rank gap | ≈0.3234 | ≈0.0665 |
| QARVPL #1079 peak lag | ≈0.3152 | ≈0.0617 |
| Spearman of volume and absolute return | ≈0.7857 | ≈0.0155 |
| UVAC | ≈0.2793 | ≈0.1197 |
| UVRC | ≈0.2801 | ≈0.0863 |
| return autocorrelation | ≈0.4830 | ≈0.0128 |
| QVSK volume skew | ≈0.5271 | ≈0.0169 |

Nearest sealed series it is not: CSSD #1085 close-step size dispersion, corr ≈−0.3376. QASCSP #1100 is the previous live series and corr ≈0.0120.

## 成績
Local DESKTOP-PKSLKH3 reseal, 2026-12-12 12:56（香港時間 UTC+8）.
Geometry is not a daily rate and is not the seal. Cloud tip has no committed screen evidence.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QASCSRHTF_PRQASCSRSEEN_FAIL`（runner status string；gate is n_is≥50 ∧ e_is>0, hits 0/6） |
| 最佳非過閘日率代理 | ≈**0.0576%/日**（XAUUSD H1 QascsrClear，n_is=68，e_is=−0.0411，e_oos=+0.3394；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is ≤ 0.

## Cloud vs local
- Cloud：tip handed without a committed prescreen result. Not a seal. Geometry is not a seal.
- Local：prescreen fail 0／6. This is the seal.

## Evidence
`research/evidence/thick_edge_quote_absolute_step_change_size_rise_share_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qascsr_seal_run.log`
