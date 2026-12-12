# quote-absolute-step-change-size-dispersion-proxy-shock-htf — Track 2 Q2HE

整理時間：2026-12-12 12:35（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2he-quote-absolute-step-change-size-dispersion-proxy-shock-htf-a730`  
Mechanism commit：`781c929d0048be07adbd5ee16f6077c62607268d`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1093 QASCRS：ZERO_FAMILY_EXHAUSTED 0／24；sealed `b8ea9a9b3d08192f3fc57b381579e327780d0320`
- Merge-base equals that #1093 seal.
- #1093 stays sealed. Do not replace #1093.
- #1090 stays sealed.
- #1091 seal `b7a5e4dae80fd744555a2af0aab2e419c341cde0` is a separate seal and is not an ancestor.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.

## 機制
- Live series：inside WIN=24, coefficient of variation of nonzero absolute close-step change sizes
- Change size is `abs(abs(c[k]-c[k-1]) - abs(c[k-1]-c[k-2]))`
- Need at least 8 nonzero change sizes and a positive mean
- 0 = the change sizes are equal；larger = the change sizes are uneven
- `compute_qascsd_z_level` calls `quote_absolute_step_change_size_dispersion_series`.
- Not QASCRS #1093 step-change reversal share. Not CSHR #1076 shrink share. Not CSSD #1085 close-step size dispersion. Not QARVCMG #1090 change-magnitude gap. Not QARVCD #1087 change-sign disagreement. Not QARVRG #1083 rank gap. Not QARVPL #1079 peak lag. Not return autocorrelation. Not close-direction turn density.
- Modes：QascsdFail／QascsdClear／QascsdBoth
- Geometry assert：GEOM_OK. Early ≈0.7115, late ≈0.0000, std ≈0.3482. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| CSSD #1085 close-step size dispersion | ≈0.3191 | ≈0.5889 |
| QASCRS #1093 reversal share | ≈0.6307 | ≈−0.6838 |
| CSHR #1076 shrink share | ≈0.3635 | ≈−0.6751 |
| QARVCMG #1090 magnitude gap | ≈0.3726 | ≈−0.7846 |
| QARVCD #1087 sign disagreement | ≈0.5832 | ≈−0.4315 |
| QARVRG #1083 rank gap | ≈0.4337 | ≈−0.5462 |
| QARVPL #1079 peak lag | ≈0.4488 | ≈−0.3439 |
| Spearman of volume and absolute return | ≈0.5472 | ≈0.5627 |
| UVAC | ≈0.3397 | ≈0.1278 |
| UVRC | ≈0.3856 | ≈−0.2883 |
| return autocorrelation | ≈0.3583 | ≈0.0663 |

Nearest sealed series it is not: CSSD #1085 close-step size dispersion. The tightest measured neighbor is QARVCMG #1090, corr ≈−0.7846, still under the 0.80 gate.

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **2／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QASCSDHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0849%/日**（XAUUSD H1 QascsdClear，n_is=43，e_is=+0.0194，e_oos=+0.6912；n_is<100 未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were XAUUSD H1 QascsdFail and QascsdBoth. Those cells later failed the admission book. Geometry early ≈0.7115 is not a daily rate and is not the seal. Cloud screen is not the seal.

## Evidence
`research/evidence/thick_edge_quote_absolute_step_change_size_dispersion_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qascsd_seal_run.log`
Tip before this seal：`6936eb11acae5fda959e837020cb136052c03951`
