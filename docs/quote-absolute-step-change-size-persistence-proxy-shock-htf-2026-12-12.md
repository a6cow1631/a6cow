# quote-absolute-step-change-size-persistence-proxy-shock-htf — Track 2 Q2HF

整理時間：2026-12-12 12:45（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hf-quote-absolute-step-change-size-persistence-proxy-shock-htf-a730`  
Mechanism commit：`911107487b14f65989b1df10725b288445658d94`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry is not a daily rate and is not the seal.

## 上游
- #1098 QASCSD：ZERO_FAMILY_EXHAUSTED 0／24；sealed `40d9052f1c6720592933789c8af5811e6d307f65`
- Merge-base equals that #1098 seal.
- #1098 stays sealed. Do not replace #1098.
- #1093 and #1090 stay sealed.
- #1091 seal `b7a5e4dae80fd744555a2af0aab2e419c341cde0`, #1095 seal `f8e2df80b57f6a751b280a6e2df017c92d536c41`, and #1099 seal `7601c92fac221a9d036ed091923375b75842fd5b` are not ancestors.
- #1096 and #1094 stay open and unsealed.
- #1088, #1082, #1069, #1067, and #1033 stay unsealed.
- GitHub stack object base is the #1068 seal. The required git check is the #1098 seal.

## 機制
- Live series：inside WIN=24, `(1 - lag-1 correlation of absolute close-step change sizes) / 2`
- Change size is `abs(abs(c[k]-c[k-1]) - abs(c[k-1]-c[k-2]))`
- Need at least 8 change sizes and positive variance on both lagged sides
- 1 = consecutive change sizes move opposite；0 = consecutive change sizes move together
- `compute_qascsp_z_level` calls `quote_absolute_step_change_size_persistence_series`.
- Not QASCSD #1098 change-size dispersion. Not CSSD #1085 close-step size dispersion. Not QASCRS #1093 reversal share. Not CSHR #1076 shrink share. Not QARVCMG #1090 magnitude gap. Not QARVCD #1087 sign disagreement. Not QARVRG #1083 rank gap. Not QARVPL #1079 peak lag. Not return autocorrelation.
- Modes：QascspFail／QascspClear／QascspBoth
- Geometry assert：GEOM_OK. Early ≈1.0000, late ≈0.3333, std ≈0.3265. Geometry is not a daily rate and is not the seal.

## Geometry vs neighbors
| Peer | mean abs | corr |
|---|---|---|
| QASCRS #1093 reversal share | ≈0.3801 | ≈−0.6999 |
| CSHR #1076 shrink share | ≈0.2995 | ≈0.6850 |
| CSSD #1085 close-step size dispersion | ≈0.4520 | ≈0.3291 |
| QASCSD #1098 change-size dispersion | ≈0.5346 | ≈−0.0132 |
| QARVCMG #1090 magnitude gap | ≈0.3185 | ≈−0.3131 |
| QARVCD #1087 sign disagreement | ≈0.3549 | ≈−0.3425 |
| QARVRG #1083 rank gap | ≈0.3468 | ≈−0.2144 |
| QARVPL #1079 peak lag | ≈0.4412 | ≈−0.2882 |
| Spearman of volume and absolute return | ≈0.8228 | ≈0.1967 |
| UVAC | ≈0.3080 | ≈0.1161 |
| UVRC | ≈0.4040 | ≈−0.1772 |
| return autocorrelation | ≈0.6509 | ≈−0.0606 |

Nearest sealed series it is not: QASCRS #1093 step-change reversal share, corr ≈−0.6999. QASCSD #1098 is the previous live series and corr ≈−0.0132.

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **0／6** → 唔開滿 24 |
| 過閘 | **0／6** |
| 狀態 | `THICK_EDGE_QASCSPHTF_PRQASCSPSEEN_FAIL` |
| 最佳非過閘日率代理 | ≈**0.0805%/日**（XAUUSD H1 QascspFail，n_is=211，e_is=−0.0555，e_oos=+0.1251；未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

No cell had e_is>0. EURUSD H1 QascspClear n_is=49 also missed the sample gate. Full 24 was not run. Geometry is not a daily rate and is not the seal. This branch had no cloud screen artifacts, so the local rerun is the seal.

## Evidence
`research/evidence/thick_edge_quote_absolute_step_change_size_persistence_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qascsp_seal_run.log`
