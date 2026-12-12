# quote-close-dominant-harmonic-share-proxy-shock-htf — Track 2 Q2HM

整理時間：2026-12-12 16:57（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hm-quote-close-dominant-harmonic-share-proxy-shock-htf-a730`  
Open tip：`e67a4ad937af4d07f4910bb06767258fd0d44000`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. The missing cloud modules and cache are not a hold and not a seal. Geometry is not a daily rate and is not the seal. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1145 QPHM：PRESCREEN_FAIL 0／6；full 24 not run；sealed `700e9c4b91f58095c5abef02882399915359c910`
- Best nonpass ≈0.0277%/day not admitted.
- Accepted head `38648fec4897254da157cc98d46054cb25e3185e`.
- This tip merge-base equals that accepted head. Git base equals that head.
- GitHub stack：attached above #1145, position 2 of 2. Stack object number 1153. Stack object base is the #1106 seal `7c4caff10ec627c5ca4ef162e19d45e5b5d2c1b1`.
- #1145 stays sealed. Do not replace #1145.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, demean the closes and take the real FFT.
- The live series is the largest non-DC power divided by the sum of non-DC powers.
- A zero-variance window scores 0. Windows need fully finite closes.
- `compute_qcdhs_z_level` calls `quote_close_dominant_harmonic_share_series`. The strategy calls that level at line 7992.
- Identity reprint on the sealed series：sine = 1, period-2 = 1, straight line ≈0.6093, static parabola ≈0.9267, two equal tones = 0.50, zero-variance = 0.
- Not a higher-order fit residual ratio. Not a cubic or later polynomial residual. Not a quadratic-coefficient bow. Not a residual-from-line share. Not a linear residual-to-span ratio. Not a run length. Not a reversal delay. Not a post-high share. Not adjacent-window size expansion.
- Modes：QcdhsFail／QcdhsClear／QcdhsBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late ≈0.2361, std ≈0.3806. Geometry is not a daily rate and is not the seal.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local recheck on the sealed series. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

| Peer | mean abs | corr |
|---|---|---|
| QASCSP change-size persistence | ≈0.2177 | ≈0.9759 |
| prior-close containment | ≈0.2344 | ≈0.9550 |
| range-touch entropy | ≈0.3094 | ≈0.6390 |
| QBCT body-center travel | ≈0.3707 | ≈−0.0913 |
| QPHM #1145 post-high close-step mass | ≈0.4718 | ≈−0.3435 |

Nearest sealed peer on this geometry path: QASCSP change-size persistence, mean abs ≈0.2177. Mean abs stays at or above 0.20. 79 single-symbol sealed screens were compared. Geometry hold hits 0.

Sealed Wave32 H1 books, same live series. These figures are descriptive. The standing gate that cleared the class is the geometry-path mean abs gate. On the sealed books, change-size persistence mean abs is ≈0.2248 on EURUSD and ≈0.2234 on XAUUSD. #1145 post-high close-step mass mean abs is ≈0.3495 and ≈0.3600. Pearson corr versus those peers stays near zero. Several other [0,1] quote screens sit nearer in mean abs on the live books, nearest ≈0.1610 on EURUSD and ≈0.1579 on XAUUSD. Those live-book mean abs figures are not the geometry gate that handed the class.

## Rolling level
Local recheck on the sealed wave32 books, strategy level from `compute_qcdhs_z_level`. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8272, median ≈0.1399, std ≈0.0425, IQR ≈0.0593, near-median share ≈0.174. Not nearly constant.
- XAUUSD H1：n=8269, median ≈0.1333, std ≈0.0449, IQR ≈0.0653, near-median share ≈0.162. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Desk check：`internal/quote-step-close-harmonic-share-local-level-2026-12-12.md`. Accepted strategy-level std, IQR, and near-median share match that check.

## 成績
Local rerun. The missing cloud screen is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=211 e_is=−0.0955；Clear n_is=35 e_is=−0.3029；Both n_is=222 e_is=−0.0479。XAUUSD H1 Fail n_is=225 e_is=+0.0021；Clear n_is=36 e_is=−0.4874；Both n_is=237 e_is=−0.1433。XAUUSD Fail admits the local gate n_is≥50 and e_is>0. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QCDHSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0712%/日** `XAUUSD-QCDHSHTF-H4-QcdhsFail-L12-M1-R18-TS18` n_is=134 e_is=−0.0064 e_oos=+0.1739 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| ENABLE | false |
| runner next_family | `next-class-chosen-at-seal`（本席未開） |

XAUUSD H1 Fail is the admitted prescreen cell. It does not pass IS-stable：e_is knife <0.03, e_oos≤0, OOS decay.

## Evidence
`research/evidence/thick_edge_quote_close_dominant_harmonic_share_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qcdhs_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
#1128, #1104, and #1101 stay out of ancestry. #1128 stays held. No second Track 2 mechanism was opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 16:57 HKT.
Seal commit：`f1018a9f7a2863ae8dbec807f456747431a68308`. The following commit records this SHA. The seal commit is not moved.
