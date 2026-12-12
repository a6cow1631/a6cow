# quote-post-high-close-step-mass-proxy-shock-htf — Track 2 Q2HK

整理時間：2026-12-12 16:10 之後（香港時間 UTC+8）  
Branch：`cursor/q2hk-quote-post-high-close-step-mass-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal. Handed for local seal only.

## 上游
- #1106 QASCSR：PRESCREEN_FAIL 0／6；full 24 not run；sealed `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`
- Best nonpass ≈0.0576%/day not admitted.
- Merge-base equals that #1106 seal.
- #1106 stays sealed. Do not replace #1106.
- #1104 change-size skew is held unsealed. This branch is not stacked on #1104.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, find the last bar whose close equals the window close high.
- Window mass is the sum of the 23 absolute close steps between consecutive window closes.
- A bar's mass is the absolute close step that ends on that bar.
- The live series is the share of that mass on bars strictly after the peak.
- Newest-bar peak scores 0. Oldest-bar peak scores 1.
- Windows need fully finite closes and a positive step sum.
- `compute_qphm_z_level` calls `quote_post_high_close_step_mass_series`.
- Not close-path high-low timing. Not newer-half span share. Not peak lag. Not time centroid. Not body-center travel. Not #1106 rise share. Not #1128 modal share.
- Modes：QphmFail／QphmClear／QphmBoth
- Geometry assert：GEOM_OK. Early ≈0.7986, late ≈0.2296, std ≈0.3601. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| QBCT body-center travel | ≈0.3584 | ≈0.0292 |
| QASCSR #1106 change-size rise share | ≈0.3217 | ≈−0.0140 |
| QASCRS reversal share | ≈0.3207 | ≈0.0133 |
| CSHR shrink share | ≈0.3864 | ≈0.0259 |
| CSSD close-step size dispersion | ≈0.3674 | ≈0.0128 |
| QCPT close-path tortuosity | ≈0.3405 | ≈−0.0232 |
| QARTC absolute-return time centroid | ≈0.3116 | ≈0.0005 |
| QFI refresh intensity | ≈0.5036 | undefined, peer variance 0 |

Nearest finite sealed peer on this geometry path: QBCT body-center travel, corr ≈0.0292.

## Rolling level
Local Wave32 H1 rolling-level hold did not fire. Note: `internal/quote-step-post-high-mass-local-level-2026-12-12.md`.
- EURUSD std ≈0.0962, IQR ≈0.1490, near-median share ≈0.080
- XAUUSD std ≈0.0976, IQR ≈0.1498, near-median share ≈0.074

## Cloud screen
Not run on this VM. The runner imports `a6research.wave23_er_push_v1`, and that module is not in this checkout or in `origin/main`. `wave33_is_stable_v1` is also absent. No wave32 M5 npz cache is present. Public bars were not downloaded. Prescreen hits are not reported. Full 24 was not opened.

## 成績
Local seal has not run. Claimable stays ≈0.2782%/day. ENABLE=false.
