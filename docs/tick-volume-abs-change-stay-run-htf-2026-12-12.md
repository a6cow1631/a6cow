# tick-volume-abs-change-stay-run-htf — Track 1 TVACSR

整理時間：2026-12-12 14:59（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-stay-run-htf-3a4a`  
Open tip：`c13c7cf99a691f524f9c4563407343dee4b6546e`  
Screen commit：`844181898a5e445d6db98c4ccac0efc0bdf6fdba`  
Seal SHA：`fa1db651ffc2983d5851701837606cd939bcf4ed`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PASS_BELOW is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate. PASS_BELOW does not upgrade claimable.

## 上游
- #1134 TVACTR：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `d6d3d0d54d5026ffcddc1cb91c7c4a3aa222154c`
- Seal SHA `ed8bc828032fd72baa53bd613d91e42b05b40991`
- Merge-base equals that #1134 head. Git base equals that head.
- GitHub stack：attach above #1134. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1134 stays sealed. Held tips stay held, including abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.

## 機制
- Live series：sign(window close displacement) × longest consecutive same absolute tick-volume change direction, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A stay is two consecutive rises, or two consecutive falls, of `|Δtv|`. Unchanged absolute changes are skipped and break the run.
- This is not sealed #1134 turn run. This is not sealed #1133, #1130, #1131, or #1132. This is not a volume-level stay run.
- Level is the rolling mean of that abs-change-stay-run. Floor 0.08. Local EURUSD H1 median ≈0.0833. Local XAUUSD H1 median ≈0.0903.
- `compute_tvacsr_z_level` extends the run when the current absolute-change direction equals the previous nonzero direction. Unchanged absolute changes reset the run. The strategy calls that series at line 597.
- Local rolling level is not nearly constant. EURUSD n=8297, median ≈0.0833, std ≈0.0261, IQR ≈0.0313, near-median share ≈0.408. XAUUSD n=8294, median ≈0.0903, std ≈0.0261, IQR ≈0.0330, near-median share ≈0.320. Neither book meets the nearly-constant hold.
- Local H1 Spearman versus sealed #1132 ≈0.7241 on EURUSD and ≈0.6002 on XAUUSD. Pair inversion ≈18.8% and ≈24.8%. Versus 1 minus the #1132 level ≈−0.7241 and ≈−0.6002. Below the rescale gate of 0.995 and inversion 0.01.
- Versus sealed #1133 ≈−0.6289 and ≈−0.6113. Pair inversion ≈73.1% and ≈72.4%. Versus 1 minus the #1133 level ≈0.6289 and ≈0.6113. The inverse gate of |Spearman| ≥0.995 and inversion ≤0.01 or ≥0.99 did not fire.
- Versus sealed #1134 ≈−0.2497 and ≈−0.2104. Pair inversion ≈58.4% and ≈57.7%.
- Versus sealed #1130 ≈−0.1493 and ≈−0.0683. Versus #1131 ≈0.5083 and ≈0.5803.
- Versus sealed #1125 ≈0.3095 and ≈0.2633. Versus #1127 ≈0.0458 and ≈0.0347.
- Versus held fall share ≈0.1504 and ≈0.0679. Versus held flat share ≈0.0300 and ≈0.0252. Versus held nonzero-diff share ≈−0.0300 and ≈−0.0252.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Local seal proceeds.
- Modes：TvacsrFail／TvacsrClear／TvacsrBoth

## 成績
Local rerun. Cloud PASS_BELOW is not this seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → escalate full 24 |
| 預篩 | EURUSD H1 Fail n_is=143 e_is=−0.1452；Clear n_is=30 e_is=−0.5048；Both n_is=151 e_is=−0.1284。XAUUSD H1 Fail n_is=139 e_is=+0.0413；Clear n_is=30 e_is=−0.0391；Both n_is=148 e_is=−0.0352。 |
| 預篩 hit | XAUUSD H1 Fail n_is=139 e_is=+0.0413，但 e_oos=−0.0422 未過閘 |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_TVACSRHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈**0.0507%/日**（XAUUSD H4 TvacsrFail，n_is=116，e_is=+0.1867，e_oos=+0.1495）≪0.61% and below the current claimable rate |
| 第二過閘 | XAUUSD H4 TvacsrBoth，n_is=118，e_is=+0.1555，e_oos=+0.1292，代理≈0.0446%/日 |
| claimable | **≈0.2782%/日**（唔升級；0.0507% below 0.2782%） |
| runner next_family | `tick-volume-abs-change-stay-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_stay_run_htf_2026_12_12/`  
local run log：`research/evidence/_tvacsr_seal_run.log`  
Bar caches：`C:\workspace\a6cow\research\evidence\wave32_nonoil_2026_12_09\bars`, force_fetch=false.  
Held abs-change fall share, flat-share, flat-run, nonzero-diff share, and nonzero-diff run stay held with no PR. This seal does not reopen them. #1128 stays held.  
Seal SHA：`fa1db651ffc2983d5851701837606cd939bcf4ed`. The following commit records this SHA. Local seal finished 2026-12-12 14:59 HKT. Runner next family tick-volume-abs-change-stay-share-htf was not started. PASS_BELOW does not upgrade claimable.
