# tick-volume-change-sign-flip-run-htf — Track 1 TVCSFR

整理時間：2026-12-12 14:18（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-change-sign-flip-run-htf-3a4a`  
Open tip：`930ea14a832210887316a657e55e204165e27876`  
Screen commit：`402c84a65cd27f419cf6bccc53b37119e1f551c8`  
Seal SHA：`902df033b04d4f26886764ec779dcd8cd5bff27a`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PASS_BELOW is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1126 TVCSNR：PRESCREEN_FAIL 0／6；accepted head `76499db53bf4f41feb4ea7faceb636eaa8eb4e59`
- Seal SHA `b57e09dd2ec001715b11aee26165cab0493430b5`
- Merge-base equals that #1126 head. Git base equals that head.
- GitHub stack：attached above #1126, position 9 of 9. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- Change-zero-run stays held. Change-flat-run stays held. Change-fall-share was not opened. Flat share, odd share, even share, modulo residue, and down-share were not reopened.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1126, #1125, #1124, and #1123 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive run of opposite nonzero signs of the tick-volume change series, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A sign-flip step is a pair of consecutive nonzero changes with opposite signs. A zero change, a missing bar, or a same-sign step ends the run.
- This uses the change series, not the volume level. Sealed #1126 counts the longest same-sign run. Sealed change-sign persist is the fraction of comparable triples that keep the same nonzero sign. A flip share would be nearly the complement of that persist series, because zero changes are rare. This series is the longest flip streak, not that share.
- Level is the rolling mean of that change-sign-flip-run. Floor 0.12. EURUSD local median ≈0.1181. XAUUSD local median ≈0.1250.
- `compute_tvcsfr_z_level` builds `prev = tv[j−1]−tv[j−2]` and `cur = tv[j]−tv[j−1]` and extends the run when both are nonzero and have opposite signs. The strategy calls that series at line 585.
- Hold if this is a monotonic rescale or a near-perfect inverse of a sealed series, pair inversion versus a sealed series is near zero or near 100%, the level is nearly constant, a held counter, or a banned family.
- Rolling level is not nearly constant. EURUSD std ≈0.0403, IQR ≈0.0503, near-median share ≈0.284. XAUUSD std ≈0.0486, IQR ≈0.0625, near-median share ≈0.247.
- Local H1 unsigned level Spearman versus sealed #1126 change-sign-run ≈−0.2642 on EURUSD and ≈−0.3297 on XAUUSD. Sampled pairwise rank inversion ≈59.0% and ≈61.3%.
- Versus sealed #1125 change-rise-share ≈−0.1363 and ≈−0.1350. Rank inversion ≈54.4% and ≈54.8%.
- Versus sealed #1123 change-rise-run ≈−0.2357 and ≈−0.1654. Rank inversion ≈57.9% and ≈56.4%.
- Versus sealed #1124 change-fall-run ≈−0.1757 and ≈−0.0787. Rank inversion ≈56.1% and ≈52.4%.
- Versus sealed change-sign persist ≈−0.7691 and ≈−0.7994. Rank inversion ≈79.4% and ≈80.6%. Inversion is not near zero and not near 100%. Not a near-perfect inverse.
- Levels versus the sealed series are not identical. Not a monotonic rescale. Seal proceeds.
- Modes：TvcsfrFail／TvcsfrClear／TvcsfrBoth

## 成績
Local rerun. Cloud 1/6 then 2/24 PASS_BELOW is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → 開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=103 e_is=−0.1568；Clear n_is=31 e_is=−0.4663；Both n_is=113 e_is=−0.1064。XAUUSD H1 Fail n_is=142 e_is=−0.0033；Clear n_is=27 e_is=+0.0146；Both n_is=150 e_is=+0.0368。XAUUSD Both has n_is≥50 and e_is>0, so the full 24 opened. |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_TVCSFRHTF_PASS_BELOW_0P61` |
| 最佳過閘日率代理 | best passer proxy ≈**0.0443%/日**（XAUUSD H4 TvcsfrBoth，n_is=120，e_is=0.1681，e_oos=0.1378）≪0.61%。Other passer：XAUUSD H4 TvcsfrFail，n_is=117，e_is=0.1649，e_oos=0.1043，proxy ≈0.0329%/日。 |
| claimable | **≈0.2782%/日**（唔升級；PASS_BELOW 唔升級） |
| runner next_family | `tick-volume-change-flip-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_change_sign_flip_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvcsfr_seal_run.log`
