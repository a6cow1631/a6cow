# tick-volume-down-run-htf — Track 1 TVDR

整理時間：2026-12-12 13:47（香港時間 UTC+8）  
Worker：local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/tick-volume-down-run-htf-3a4a`  
Open tip：`757f3bf71691195d39be6513f822008b3bea57f3`  
Seal SHA：`9f6c7a5f693501353adb88a1a90a54cf947c494a`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud PRESCREEN_FAIL is not a seal. Local rerun on DESKTOP-PKSLKH3 is the seal. Geometry is not a daily rate.

## 上游
- #1121 TVUR：PRESCREEN_FAIL 0／6；accepted head `7462d3b018bf755b1e7182c00c36447c8b357be6`
- Seal SHA `634119e98e04fca71221d2ae5ad63c56cefc19c3`
- Merge-base equals that #1121 head. Git base equals that head.
- GitHub stack：attached above #1121, position 4 of 4. Stack object number 1120. Stack object base is the #1116 seal `5d778d147a0e1ff60dfd0f87297ed4f05aa8d376`. Accepted because the merge-base check passed.
- #1117 odd share stays held unsealed. Head `695afdfe97c494af5e8faa605fba9884b5617266`. Not an ancestor.
- #1107, #1104, #1096, and #1094 are not ancestors.
- #1121 and #1119 stay sealed.
- #1117 and #1107 stay held unsealed.

## 機制
- Live series：sign(window close displacement) × longest consecutive tick-volume fall run, divided by look length
- Level is the rolling mean of that down-run. Floor 0.20. EURUSD local median ≈0.203. XAUUSD local median ≈0.168.
- `compute_tvdr_z_level` tracks the longest consecutive run of `tv[j] < tv[j-1]` and signs by window close displacement. The strategy calls that series.
- Hold only if this is a monotonic rescale of a sealed series, a held counter, or a banned family.
- Local H1 unsigned level Spearman versus sealed #1121 up-run ≈−0.0822 on EURUSD and ≈−0.0659 on XAUUSD. Sampled pairwise rank inversion ≈52.9% on EURUSD and ≈52.2% on XAUUSD.
- Versus sealed #1119 up-share ≈−0.5662 and ≈−0.5900. Rank inversion ≈70.4% and ≈71.2%.
- Versus sealed quiet-run #1081 ≈0.153 and ≈0.162. Versus sealed #1095 rise-fall ≈−0.243 and ≈−0.297. Versus sealed tick-volume momentum ≈−0.086 and ≈−0.064.
- Levels versus #1121 and #1119 are not identical. Not a monotonic rescale. Seal proceeds.
- Modes：TvdrFail／TvdrClear／TvdrBoth

## 成績
Local rerun. Cloud 0/6 is not this seal.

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
local run log：`research/evidence/_tvdr_seal_run.log`
