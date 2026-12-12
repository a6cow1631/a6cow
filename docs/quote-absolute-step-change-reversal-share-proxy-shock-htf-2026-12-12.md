# quote-absolute-step-change-reversal-share-proxy-shock-htf — Track 2 Q2HD

整理時間：2026-12-12 12:30（香港時間 UTC+8）  
Worker：DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hd-quote-absolute-step-change-reversal-share-proxy-shock-htf-a730` · PR #1093  
Mechanism commit：`d19f6069cd1014935e8b8442711d940f7b10b966`  
Tip before seal：`655243c052861319d2efd93815dbf47bbd60c1aa`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. Geometry early ≈0.8500 is not a daily rate and is not the seal.

## 上游
- #1090 QARVCMG：ZERO_FAMILY_EXHAUSTED 0／24；sealed `da3c89d66ece1e8568fc4b56782f1bc79582cce8`
- Merge-base equals that #1090 seal. #1090 stays sealed.
- GitHub stack object base is the older #1068 seal. The required git check is the #1090 seal.
- #1091, #1088, #1082, #1074, #1071, #1069, #1067, and #1033 are not ancestors.

## 機制
- Live series：inside WIN=24, share of comparable bars whose absolute close-step change reverses sign versus the previous absolute close-step change
- A comparable bar has two consecutive nonzero step-size changes. Need at least 8 comparable bars.
- 0 = step-size changes never reverse；1 = every consecutive step-size change reverses
- `compute_qascrs_z_level` calls `quote_absolute_step_change_reversal_share_series`.
- Not CSHR #1076 close-step shrink share. Not return autocorrelation. Not turn density of close direction. Not QARVCMG #1090 change-magnitude gap. Not QARVCD #1087 change-sign disagreement.
- Modes：QascrsFail／QascrsClear／QascrsBoth
- Geometry assert：GEOM_OK. Early ≈0.8500, late ≈0.1250, std ≈0.3564. Geometry is not a daily rate and is not the seal.

## 成績
| 項 | 值 |
|---|---|
| 預篩 | hits **3／6** → 開滿 24 |
| 過閘 | **0／24** |
| 狀態 | `THICK_EDGE_QASCRSHTF_ZERO_FAMILY_EXHAUSTED` |
| 最佳非過閘日率代理 | ≈**0.0454%/日**（XAGUSD H1 QascrsClear，n_is=61，e_is=−0.3839，e_oos=+0.2287；n_is<100 未過 admission）≪0.61% |
| claimable | **≈0.2782%/日**（唔升級） |

Prescreen hits were XAUUSD H1 QascrsFail, QascrsClear, and QascrsBoth. EURUSD H1 had e_is≤0 on all three modes. Those XAUUSD cells later failed the admission book. No cell passed.

## Evidence
`research/evidence/thick_edge_quote_absolute_step_change_reversal_share_proxy_shock_htf_2026_12_12/`  
local run log：`research/evidence/_qascrs_seal_run.log`
