# quote-post-high-close-step-mass-proxy-shock-htf — Track 2 Q2HK

整理時間：2026-12-12 16:16（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hk-quote-post-high-close-step-mass-proxy-shock-htf-a730`  
Open tip：`d6313cb12d87fe15e933f15cfcd2b9d74b6868c4`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. The missing cloud modules and cache are not a hold and not a seal. Geometry is not a daily rate and is not the seal. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1106 QASCSR：PRESCREEN_FAIL 0／6；full 24 not run；sealed `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`
- Best nonpass ≈0.0576%/day not admitted.
- This tip merge-base equals that #1106 seal. Git base equals that seal.
- GitHub stack association above #1106 was refused because #1128 occupies that slot. Not stacked onto #1128.
- #1106 stays sealed. Do not replace #1106.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, find the last bar whose close equals the window close high.
- Window mass is the sum of the 23 absolute close steps between consecutive window closes.
- A bar's mass is the absolute close step that ends on that bar.
- The live series is the share of that mass on bars strictly after the peak.
- Newest-bar peak scores 0. Oldest-bar peak scores 1.
- Windows need fully finite closes and a positive step sum.
- `compute_qphm_z_level` calls `quote_post_high_close_step_mass_series`. The strategy calls that level at line 8058.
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
Local recheck on the sealed wave32 books. The hold did not fire.
- EURUSD H1：n=8272, median ≈0.2743, std ≈0.0962, IQR ≈0.1491, near-median share ≈0.081. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.2732, std ≈0.0976, IQR ≈0.1498, near-median share ≈0.074. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Prior desk check：`internal/quote-step-post-high-mass-local-level-2026-12-12.md`.

## 成績
Local rerun. The missing cloud screen is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=221 e_is=−0.1041；Clear n_is=58 e_is=−0.4469；Both n_is=233 e_is=−0.0854。XAUUSD H1 Fail n_is=223 e_is=−0.0983；Clear n_is=52 e_is=−0.1622；Both n_is=240 e_is=−0.0531。All six cells e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QPHMHTF_PRQPHMSEEN_FAIL`（runner status string；gate is n_is≥50 ∧ e_is>0, hits 0/6） |
| 最佳非過閘 | proxy ≈**0.0277%/日** `XAUUSD-QPHMHTF-H1-QphmClear-L24-M2-R48-TS48` n_is=52 e_is=−0.1622 e_oos=+0.2365 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `next-class-chosen-at-seal`（本席未開） |

## Evidence
`research/evidence/thick_edge_quote_post_high_close_step_mass_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qphm_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`.  
#1104, #1101, and #1128 stay out of ancestry. #1128 stays held. No second Track 2 mechanism was opened.  
PRESCREEN_FAIL does not upgrade claimable.  
Local seal finished 2026-12-12 16:16 HKT.
Seal commit：`700e9c4b91f58095c5abef02882399915359c910`. The pushed head records this seal SHA. The seal commit is not moved.
