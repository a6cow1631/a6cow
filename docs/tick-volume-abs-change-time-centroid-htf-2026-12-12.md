# tick-volume-abs-change-time-centroid-htf — Track 1 TVACTC

整理時間：2026-12-12 19:04（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-time-centroid-htf-3a4a`  
Local seal：ZERO_FAMILY_EXHAUSTED 0／24 after prescreen 2／6.  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1174 TVAC20：local seal PRESCREEN_FAIL 0／6；full 24 stayed closed；accepted head `cbdce2f570d94ec0b8689790980233a6671e07be`
- Seal SHA `83ef23f5079069b2ed9ccba895ad4d0986833a6c`
- Merge-base of #1174 stayed `cd318369ad56609ef23c4a5d334ef6f183038a62`
- This tip merge-base equals the #1174 head. Git base equals that head.
- #1128, #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- Twentieth-diff was not reopened. Twenty-first-diff and later differences of this absolute tick-volume series stay closed under locked H1 look=24 and tot≥3.
- Pop stays held. #1128 stays held. Last-step sign agreement stays held.
- Size-skew, kurtosis, and other higher-moment families stay closed.
- Run and sign-run features stay closed.
- Time centroid is the mass-weighted mean index of absolute tick-volume changes. It is not a rename or rescale of sealed #1146 median-time, sealed #1144 late-share, sealed #1143, sealed #1142, sealed #1141, sealed #1174, held pop share, held #1082, or the volume-time centroid.
- The written size-form hold is versus a sealed size form. The centroid level Spearman versus sealed crackle, snap, jerk, and accel size forms stayed far below 0.995. SIZE_FORM_SEALED_HITS empty.

## 機制
- Live series：sign(window close displacement) × mass-weighted mean index of look-window absolute tick-volume changes, divided by length minus one.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. Time centroid is `sum(k × |Δtv[k]|) / sum(|Δtv|) / (len−1)`.
- Sealed #1146 is the half-mass index of the same absolute changes. Sealed #1144 is the later-half share of the same absolute changes.
- Level is the rolling mean of that index. Floor 0.50.
- `compute_tvactc_z_level` takes that index and signs it by the window close displacement. The strategy calls that series.
- Generated level matches the probe series, maxdiff 0 on EURUSD and on XAUUSD. Geometry assert GEOM_OK.
- H1 look=24 is finite. H4 look=12 is also finite for this class. Local H4 finite n, min_children=4: EURUSD 2137, XAUUSD 2232.
- Modes：TvactcFail／TvactcClear／TvactcBoth
- ENABLE=false. ALLOW_SEND=false. CLAIMABLE=0.002782.

## Rolling level
Local recheck on the sealed wave32 books. H1 resample min_children=4. The hold did not fire.
- EURUSD H1：n=8297, median ≈0.499179, std ≈0.036801, IQR ≈0.044066, near-median share ≈0.2538. Not nearly constant.
- XAUUSD H1：n=8294, median ≈0.499963, std ≈0.037442, IQR ≈0.046333, near-median share ≈0.2335. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- Cloud probe n was 8295 and 8285. Local n is the seal figure.
- Probe versus generated maxdiff 0 on both books.

## Neighbor hold
Local H1 unsigned level Spearman / sampled pair inversion, seed 1175, min_children=4. Hold if |Spearman| ≥0.995 or pair inversion ≤0.01 or ≥0.99. The hold did not fire.
- Versus sealed #1146 median-time ≈0.972843 / 0.065480 and ≈0.966605 / 0.072575.
- Versus sealed #1144 late-share ≈0.989831 / 0.041600 and ≈0.989918 / 0.043450. Both Spearman values stay below 0.995. Pair inversion stays above 0.01.
- Versus sealed #1143 trough-lag ≈−0.221302 / 0.574054 and ≈−0.215089 / 0.570976.
- Versus sealed #1142 peak-lag ≈0.670896 / 0.262001 and ≈0.693558 / 0.252186.
- Versus sealed #1141 last-to-mean ≈0.854294 / 0.161700 and ≈0.850444 / 0.163500.
- Versus sealed #1174 twentieth-diff ≈0.049785 / 0.479971 and ≈0.021089 / 0.492609.
- Versus held pop share ≈−0.032600 / 0.510586 and ≈−0.041058 / 0.511724.
- Versus held #1082 volume late share ≈0.827915 / 0.181750 and ≈0.857573 / 0.161700.
- Versus volume-time centroid ≈0.836027 / 0.178300 and ≈0.863192 / 0.157500.
- Versus sealed #1150 crackle ≈0.071356 / 0.478580 and ≈−0.000563 / 0.500127.
- Versus sealed #1149 snap ≈0.046705 / 0.487077 and ≈0.041613 / 0.491348.
- Versus sealed #1148 jerk ≈0.029312 / 0.488477 and ≈0.084146 / 0.472740.
- Versus sealed #1147 accel ≈−0.017200 / 0.500454 and ≈−0.039914 / 0.513236.
- Complements of the named series stayed inside the same gates. Closest complement is 1−#1144, Spearman ≈−0.989831 / −0.989918, inversion ≈0.958400 / 0.956550.
- Spearman stayed below 0.995 and above −0.995. Pair inversion stayed above 0.01 and below 0.99. Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series.
- Centroid level versus sealed size forms: accel ≈0.069876 / 0.484800 and ≈0.027421 / 0.487500. Jerk ≈0.084537 / 0.477250 and ≈0.025262 / 0.487450. Snap ≈0.082699 / 0.476900 and ≈0.018522 / 0.489950. Crackle ≈0.082458 / 0.477700 and ≈0.022235 / 0.487650. HOLD_BOOKS, NEIGHBOR_HOLDS, and SIZE_FORM_SEALED_HITS were empty.

## 成績
Local rerun. Cloud ZERO_FAMILY_EXHAUSTED is not this seal. Local gate figures match the cloud screen. Cloud is still not the seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=121 e_is=+0.0741；Clear n_is=39 e_is=−0.2249；Both n_is=129 e_is=+0.0046。XAUUSD H1 Fail n_is=110 e_is=−0.0004；Clear n_is=31 e_is=+0.0395；Both n_is=121 e_is=−0.0021。EURUSD Fail and Both cleared n_is≥50 and e_is>0, so the full 24 opened. |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACTCHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘 | proxy ≈**0.0326%/日** `GBPUSD-TVACTCHTF-H1-TvactcClear-L24-M2-R48-TS48` n_is=26 e_is=−0.2302 e_oos=+0.4434 proxy 0.000325756190818071 未過 admission |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-early-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_time_centroid_htf_2026_12_12/`  
local run log：`research/evidence/_tvactc_seal_run.log`  
local recheck log：`research/evidence/_tvactc_seal_recheck.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false, source `local_npz_cache_force_fetch_false`. Sealed books `EURUSD_M5_6c37ad6319af.npz` and `XAUUSD_M5_d9213a8896ae.npz`. Runner evidence rows point at that sealed cache through the local junction, sha256 `d676daa1359ee3b1c2707eae43e569c39e0fc0bf9da647720c8e11c17e460e12` and `81abd39df32f32fff9e26ce31d9c528a9cab14c1bd51da3a18497764f0a1ccea`.  
Held pop, #1128, last-step sign agreement, and #1082 volume-level late share stay held with no new PR. Size-skew was not opened. Early-share was not opened.  
ZERO_FAMILY_EXHAUSTED does not upgrade claimable.  
Local seal finished 2026-12-12 19:03 HKT.  
Seal commit：`3dad44300f4f1a21c2035927602556c26252da9f`. The following commit records this SHA. The seal commit is not moved.
