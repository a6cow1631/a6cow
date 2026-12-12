# tick-volume-abs-change-stay-run-htf — Track 1 TVACSR

整理時間：2026-12-12 15:02（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-stay-run-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`844181898a5e445d6db98c4ccac0efc0bdf6fdba`  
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
- Level is the rolling mean of that abs-change-stay-run. Floor 0.08. EURUSD H1 median ≈0.0833. XAUUSD H1 median ≈0.0920.
- `compute_tvacsr_z_level` extends the run when the current absolute-change direction equals the previous nonzero direction. The strategy calls that series at line 597.
- Rolling level is not nearly constant. EURUSD std ≈0.0261, IQR ≈0.0313, near-median share ≈0.408. XAUUSD std ≈0.0261, IQR ≈0.0330, near-median share ≈0.300.
- H1 Spearman versus sealed #1133 ≈−0.6244 on EURUSD and ≈−0.6067 on XAUUSD. Pair inversion ≈73.5% and ≈72.5%. Above the inverse gate of −0.995 and inversion 0.99.
- Versus sealed #1134 ≈−0.2540 and ≈−0.2103. Pair inversion ≈58.8% and ≈57.4%.
- Versus sealed #1130 ≈−0.1500 and ≈−0.0673. Versus #1131 ≈0.5000 and ≈0.5763. Versus #1132 ≈0.7176 and ≈0.5937.
- Versus sealed #1125 ≈0.3040 and ≈0.2661. Versus #1127 ≈0.0457 and ≈0.0352. Versus size memory ≈0.3277 and ≈0.3503. Versus held fall share ≈0.1512 and ≈0.0670.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：TvacsrFail／TvacsrClear／TvacsrBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → escalate full 24 |
| 預篩 hit | XAUUSD H1 Fail n_is=139 e_is=+0.0413，但 e_oos=−0.0422 未過閘 |
| 過閘 | **2／24** |
| 狀態 | `THICK_EDGE_TVACSRHTF_PASS_BELOW_0P61` |
| 最佳日率代理 | ≈**0.0507%/日**（XAUUSD H4 TvacsrFail，n_is=116，e_is=+0.1867，e_oos=+0.1495）≪0.61% |
| 第二過閘 | XAUUSD H4 TvacsrBoth，n_is=118，e_is=+0.1555，e_oos=+0.1292，代理≈0.0446%/日 |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-stay-share-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_stay_run_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvacsr_prescreen_run.log`
