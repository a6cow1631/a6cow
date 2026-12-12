# tick-volume-abs-change-rise-share-htf — Track 1 TVACRS

整理時間：2026-12-12 14:27（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-rise-share-htf-3a4a`  
Open tip：`2da82fca494ae3a9f23beff353573e02a49e7203`  
Screen commit：`5b25db6f5fec87c77d7778ca26c249d120410551`  
Seal SHA：`13a34f13bcf69afbafba9f48e5467ed77d8a960d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1127 TVCSFR：PASS_BELOW 2／24；accepted head `f9c6f21fb02c0fea0da6d701c6c36959900ed903`
- Seal SHA `902df033b04d4f26886764ec779dcd8cd5bff27a`
- Merge-base equals that #1127 head. Git base equals that head.
- GitHub stack：attach above #1127. Accepted only after the merge-base check.
- Skipped before this screen, no PR: change-nonzero-run and change-series flat-share, both nearly constant. Held or banned names were not reopened: change-nonzero-share, zero-share, change-flip-share, change-zero-run, change-flat-run, change-fall-share, flat share, odd share, even share, modulo residue, down-share.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1127 stays sealed. #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × fraction of pairs where the absolute tick-volume change rises.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. An absolute-change rise is `|Δtv[j]| > |Δtv[j−1]|`. This is not sealed #1125, which counts a rise of the signed change series.
- Level is the rolling mean of that abs-change-rise-share. Floor 0.49. Local EURUSD H1 median ≈0.4867. Local XAUUSD H1 median ≈0.4924.
- `compute_tvacrs_z_level` builds `prev = abs(tv[j−1]−tv[j−2])` and `cur = abs(tv[j]−tv[j−1])` and counts `cur > prev`. The strategy calls that series at line 565.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.4867, std ≈0.0503, IQR ≈0.0682, near-median share ≈0.165. XAUUSD n=8294, median ≈0.4924, std ≈0.0482, IQR ≈0.0625, near-median share ≈0.170. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1127 ≈0.0377 on EURUSD and ≈−0.0150 on XAUUSD. Pair inversion ≈48.5% and ≈49.9%.
- Versus sealed change-sign persist ≈−0.0452 and ≈0.0003. Pair inversion ≈51.5% and ≈49.9%.
- Versus sealed #1125 signed change-rise-share ≈−0.2599 and ≈−0.1140. Pair inversion ≈58.7% and ≈54.1%.
- Versus sealed #1126 ≈−0.0335 and ≈−0.0288. Pair inversion ≈51.9% and ≈51.1%.
- Not a monotonic rescale and not a near-perfect inverse. Screen proceeds.
- Modes：TvacrsFail／TvacrsClear／TvacrsBoth

## 成績
Local rerun. Cloud PRESCREEN_FAIL 0/6 is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=107 e_is=−0.3476；Clear n_is=35 e_is=−0.0457；Both n_is=113 e_is=−0.2580。XAUUSD H1 Fail n_is=116 e_is=−0.0849；Clear n_is=19 e_is=−0.1781；Both n_is=119 e_is=−0.0735。All six cells have e_is≤0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVACRSHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0324%/日**（EURUSD H1 TvacrsFail，n_is=107，e_is=−0.3476，e_oos=+0.0979；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-rise-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_rise_share_htf_2026_12_12/`  
local run log：`research/evidence/_tvacrs_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Seal SHA：`13a34f13bcf69afbafba9f48e5467ed77d8a960d`. The following commit records this SHA. Local seal finished 2026-12-12 14:27 HKT. Runner next family tick-volume-abs-change-rise-run-htf was not started.
