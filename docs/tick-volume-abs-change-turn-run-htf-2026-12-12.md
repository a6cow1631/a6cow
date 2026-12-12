# tick-volume-abs-change-turn-run-htf — Track 1 TVACTR

整理時間：2026-12-12 14:55（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-abs-change-turn-run-htf-3a4a`  
Open tip：recorded by the following commit  
Screen commit：`6504ffe0017a039ef92e59e9e4c26b06087288ff`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud ZERO_FAMILY_EXHAUSTED is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1133 TVACTS：local seal ZERO_FAMILY_EXHAUSTED 0／24；accepted head `c2cb054a76ae4e8f7c9828ad68dbbbcdc293460a`
- Seal SHA `6d8130711097658f6794feefee0b96c08861e552`
- Merge-base equals that #1133 head. Git base equals that head.
- GitHub stack：attach above #1133. Accepted only after the merge-base check.
- #1117, #1107, #1104, #1096, and #1094 are not ancestors.
- #1133 stays sealed. Held tips stay held, including abs-change fall share, flat-share, flat-run, nonzero-diff share, nonzero-diff run, #1128, #1117, and #1107.

## 機制
- Live series：sign(window close displacement) × longest consecutive reversal of absolute tick-volume change direction, divided by look length.
- Change series is the first difference of tick volume: `Δtv[j] = tv[j] − tv[j−1]`. A turn is a rise of `|Δtv|` followed by a fall, or a fall followed by a rise. Unchanged absolute changes are skipped and break the run.
- This is not sealed #1133 turn share. This is not sealed #1130, #1131, or #1132. This is not a volume-level turn run.
- Level is the rolling mean of that abs-change-turn-run. Floor 0.20. EURUSD H1 median ≈0.2031. XAUUSD H1 median ≈0.2031.
- `compute_tvactr_z_level` extends the run when the current absolute-change direction differs from the previous nonzero direction. The strategy calls that series at line 596.
- Rolling level is not nearly constant. EURUSD std ≈0.0669, IQR ≈0.0825, near-median share ≈0.128. XAUUSD std ≈0.0605, IQR ≈0.0694, near-median share ≈0.160.
- H1 Spearman versus sealed #1133 ≈0.7404 on EURUSD and ≈0.7067 on XAUUSD. Pair inversion ≈22.4% and ≈23.8%. Below the rescale gate of 0.995 and inversion 0.01.
- Versus sealed #1130 ≈0.0463 and ≈0.0681. Pair inversion ≈48.6% and ≈47.7%.
- Versus sealed #1131 ≈−0.1884 and ≈−0.1825. Pair inversion ≈56.6% and ≈56.4%.
- Versus sealed #1132 ≈−0.2178 and ≈−0.2696. Pair inversion ≈57.4% and ≈59.5%.
- Versus sealed #1125 ≈−0.2641 and ≈−0.1755. Versus #1127 ≈0.0031 and ≈−0.1283. Versus size memory ≈−0.2276 and ≈−0.1525. Versus held fall share ≈−0.0433 and ≈−0.0676.
- Not a monotonic rescale, not a near-perfect inverse, and not a near complement of those series. Screen proceeds.
- Modes：TvactrFail／TvactrClear／TvactrBoth

## 成績
Cloud screen. Not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **1／6** → escalate full 24 |
| 預篩 hit | XAUUSD H1 Fail n_is=120 e_is=+0.0278，但 e_is_knife<0.03 未過閘 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_TVACTRHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0999%/日**（GBPUSD H1 TvactrFail，n_is=123，e_is=−0.2919，e_oos=+0.2175；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-abs-change-stay-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_abs_change_turn_run_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvactr_prescreen_run.log`
