# tick-volume-down-run-htf — Track 1 TVDR

整理時間：2026-12-12 13:50（香港時間 UTC+8）  
Worker：cloud · Exness M5  
Branch：`cursor/tick-volume-down-run-htf-3a4a`  
Open tip：`e38bca8c9946f8da93884939901896fc4f717dc1`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1121 TVUR：PRESCREEN_FAIL 0／6；sealed. Seal SHA `634119e98e04fca71221d2ae5ad63c56cefc19c3`. Pushed head `7462d3b018bf755b1e7182c00c36447c8b357be6`.
- Merge-base equals that #1121 head. Git base equals that head.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1121 and #1119 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive tick-volume fall run, divided by look length
- Level is the rolling mean of that down-run. Floor 0.20, near the EURUSD probed median ≈0.203.
- `compute_tvdr_z_level` and the strategy call that series. Live median matches the probe.
- Hold only if this is a monotonic rescale of sealed #1121 up-run or sealed #1119 up-share.
- H1 unsigned level Spearman versus sealed #1121 up-run ≈−0.082 on EURUSD and ≈−0.066 on XAUUSD. Sampled pairwise rank inversion ≈52.9% on EURUSD and ≈52.2% on XAUUSD.
- Versus sealed #1119 up-share ≈−0.566 and ≈−0.590. Rank inversion ≈70.4% and ≈71.2%.
- Versus sealed quiet-run #1081 ≈0.153 and ≈0.162. Versus sealed #1095 rise-fall ≈−0.243 and ≈−0.297. Versus sealed tick-volume momentum ≈−0.086 and ≈−0.064.
- Not a monotonic rescale. Not #1121 up-run. Not #1119 up-share. Not tick-volume down-share.
- Modes：TvdrFail／TvdrClear／TvdrBoth

## 成績
Cloud screen only. Cloud PRESCREEN_FAIL is not a seal.

| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 預篩 | EURUSD H1 Fail n_is=115 e_is=−0.2111；Clear n_is=28 e_is=−0.1656；Both n_is=122 e_is=−0.2028。XAUUSD H1 Fail n_is=48 e_is=−0.1665；Clear n_is=12 e_is=+0.0293；Both n_is=52 e_is=−0.1059。XAUUSD H1 Clear has e_is>0 but n_is=12, below the count gate. No cell has both n_is≥50 and e_is>0. |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_TVDRHTF_PRESCREEN_FAIL` |
| 最佳非過閘日率代理 | runner best proxy **0.0** because every scanned OOS proxy is negative. Least-negative scanned proxy ≈**−0.0149%/日**（XAUUSD H1 TvdrClear，n_is=12，e_is=+0.0293，e_oos=−0.3190；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |
| runner next_family | `tick-volume-change-rise-run-htf`（本席未開） |

## Evidence
`research/evidence/thick_edge_tick_volume_down_run_htf_2026_12_12/`  
cloud run log：`research/evidence/_tvdr_prescreen_run.log`
