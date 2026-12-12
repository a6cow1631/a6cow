# tick-volume-change-sign-run-htf — Track 1 TVCSNR

整理時間：2026-12-12 14:11（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-sign-run-htf-3a4a`  
Open tip：`0b7afddc7b18119f4f58a82520651891459790f1`  
Screen commit：`e57c4ec5a98a18bf3e1551e4abce60db60c7ae95`  
Seal SHA：`b57e09dd2ec001715b11aee26165cab0493430b5`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1125 TVCRUS：PRESCREEN_FAIL 0／6；accepted head `d849b7496847a8e54d0aa6bcd08c4c9cf8e62028`
- Seal SHA `4eb58b47d76ff47480645418999b079bf421ef49`
- Merge-base equals that #1125 head. Git base equals that head.
- GitHub stack：attached above #1125, position 8 of 8. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- Change-fall-share was not opened. Change-series flat-pair rate was about 0.0005 and 0.0001, so fall-share is nearly the complement of sealed change-rise-share.
- Change-flat-run stays held. Flat share, odd share, even share, modulo residue, and down-share were not reopened.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1125, #1124, and #1123 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive run where the tick-volume change series keeps the same nonzero sign, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A sign-continue step keeps `sign(Δtv[j]) == sign(Δtv[j−1])` and both changes are nonzero. A zero change or a sign flip ends the run.
- This uses the change series, not the volume level. Sealed change-sign persist is the fraction of comparable triples that keep the same nonzero sign, not the longest run. Sealed #1125 is the fraction of pairs where the change series rises. Sealed #1123 and #1124 are longest rise and fall runs of the change series.
- Level is the rolling mean of that change-sign-run. Floor 0.17. EURUSD local median ≈0.1736. XAUUSD local median ≈0.1406.
- `compute_tvcsnr_z_level` builds `prev = tv[j−1]−tv[j−2]` and `cur = tv[j]−tv[j−1]` and extends the run when both are nonzero and have the same sign. The strategy calls that series at line 578.
- Hold if this is a monotonic rescale of a sealed series, pair inversion versus a sealed series is near zero, the level is nearly constant, a held counter, or a banned family.
- Rolling level is not nearly constant. EURUSD std ≈0.0528, IQR ≈0.0833, near-median share ≈0.102. XAUUSD std ≈0.0381, IQR ≈0.0469, near-median share ≈0.148.
- Local H1 unsigned level Spearman versus sealed #1125 change-rise-share ≈0.0998 on EURUSD and ≈0.1479 on XAUUSD. Sampled pairwise rank inversion ≈46.2% and ≈45.3%.
- Versus sealed #1123 change-rise-run ≈0.0697 and ≈0.1839. Rank inversion ≈47.3% and ≈43.7%.
- Versus sealed #1124 change-fall-run ≈0.0178 and ≈−0.0224. Rank inversion ≈49.9% and ≈51.3%.
- Versus sealed change-sign persist ≈0.6223 and ≈0.6497. Rank inversion ≈27.4% and ≈26.2%. Inversion is not near zero.
- Levels versus the sealed series are not identical. Not a monotonic rescale. Seal proceeds.
- Modes：TvcsnrFail／TvcsnrClear／TvcsnrBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=117 e_is=−0.2832；Clear n_is=30 e_is=+0.0221；Both n_is=124 e_is=−0.2226。XAUUSD H1 Fail n_is=40 e_is=−0.2125；Clear n_is=13 e_is=−0.0769；Both n_is=45 e_is=−0.0912。EURUSD Clear has e_is>0 but n_is=30, below the escalate count. No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVCSNRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | runner best **0.0**. Least-negative scanned proxy ≈**−0.0068%/日**（XAUUSD H1 TvcsnrFail，n_is=40，e_is=−0.2125，e_oos=−0.0341；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-change-zero-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_change_sign_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsnr_seal_run.log`
