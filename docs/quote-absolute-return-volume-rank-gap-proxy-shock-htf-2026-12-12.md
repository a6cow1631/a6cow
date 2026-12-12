# quote-absolute-return-volume-rank-gap-proxy-shock-htf — Track2 Q2HA

整理時間：2026-12-12 12:08（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ha-quote-absolute-return-volume-rank-gap-proxy-shock-htf-a730`  
Base：`cursor/q2gz-quote-absolute-return-volume-peak-lag-proxy-shock-htf-a730`  
Seal parent：`209c5fec704b7cb3d30c71c6876138b4f5938c4e`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈1.0000 is not a daily rate and is not the seal. This note records the local reseal.

## 上游
- #1079 QARVPL：ZERO_FAMILY_EXHAUSTED 0／24；sealed `209c5fec704b7cb3d30c71c6876138b4f5938c4e`
- merge-base of this tip with that seal equals `209c5fec`
- #1082, #1074, #1071, #1069, #1067, and #1033 stay unsealed. None of those heads is an ancestor of this tip.

## 機制
- Live series：inside WIN=24, ordinal ranks of absolute close steps and tick volume；mean absolute rank difference, divided by WIN−1, then divided by the reverse-order maximum
- 0 = step ranks match volume ranks；1 = step ranks reverse volume ranks
- ties keep the later bar higher：`_ordinal_ranks` sorts by `(value, bar index)`, so the later equal bar gets the higher rank
- `compute_qarvrg_z_level` calls `quote_absolute_return_volume_rank_gap_series`. Peak lag and QHVARS exist only as peer helpers.
- Modes：QarvrgFail／QarvrgClear／QarvrgBoth
- Geometry assert：GEOM_OK. Early ≈1.0000 is a geometry probe, not a daily rate.
- Wave32 bar caches present for EURUSD, GBPUSD, XAUUSD, XAGUSD

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QARVRGHTF_PRQARVRGSEEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0065%/日**（XAUUSD H1 QarvrgFail，n_is=223，e_is=−0.0204，e_oos=+0.0093；e_is≤0 so not a prescreen hit）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

All six prescreen cells have e_is≤0. Full 24 skipped.

## Evidence
`research/evidence/thick_edge_quote_absolute_return_volume_rank_gap_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qarvrg_seal_run.log`
