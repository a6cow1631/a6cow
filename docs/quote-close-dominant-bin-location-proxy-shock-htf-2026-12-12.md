# quote-close-dominant-bin-location-proxy-shock-htf — Track 2 Q2HN

整理時間：2026-12-12 17:07（香港時間 UTC+8）  
Worker：cloud handoff for local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2hn-quote-close-dominant-bin-location-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. The missing cloud modules and cache are not a hold and not a seal. Geometry is not a daily rate and is not the seal. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1152 QCDHS：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 1／6；full 24 ran；seal `f1018a9f7a2863ae8dbec807f456747431a68308`
- Best nonpass ≈0.0712%/day not admitted.
- Accepted head `4308788b503725fec99d361e54ea0ca6ef24dda5`.
- This tip merge-base equals that accepted head. Git base equals that head.
- #1152 stays sealed. Do not replace #1152.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, demean the closes and take the real FFT.
- The live series is `1 − k/12`, where `k` is the non-DC bin with the largest power.
- Ties take the lowest non-DC bin. A zero-variance window scores 0. Windows need fully finite closes.
- `compute_qcdbl_z_level` calls `quote_close_dominant_bin_location_series`.
- Identity reprint：period-6 sine = 2/3, period-12 sine = 5/6, period-2 alternation = 0, straight line ≈0.9167, static parabola ≈0.9167, zero-variance = 0.
- Not the sealed dominant harmonic share. Period-2 scores 0 here and 1 on harmonic share.
- Not a higher-order fit residual ratio. Not a cubic or later polynomial residual. Not a quadratic-coefficient bow. Not a residual-from-line share. Not a linear residual-to-span ratio. Not a run length. Not a reversal delay. Not a post-high share. Not adjacent-window size expansion.
- Modes：QcdblFail／QcdblClear／QcdblBoth
- Geometry assert：GEOM_OK. Early = 0.7500, late ≈0.2708, std ≈0.2796. Geometry is not a daily rate and is not the seal.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Local geometry recheck on this tip. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

| Peer | mean abs | corr |
|---|---|---|
| QCDHS #1152 close-path dominant harmonic share | ≈0.2331 | ≈0.7240 |
| open-touch entropy | ≈0.2379 | n/a |
| absolute-return volume rank gap | ≈0.2383 | ≈−0.0734 |
| change-size rise share | ≈0.2417 | ≈0.3623 |
| range-change volume share | ≈0.2426 | ≈−0.0331 |
| QBCT body-center travel | ≈0.4654 | ≈0.6874 |

Nearest sealed peer on this geometry path: #1152 harmonic share, mean abs ≈0.2331. Mean abs stays at or above 0.20. 96 compared screens. Geometry hold hits 0.

Geometry closes: early period-8 sine, amplitude 0.020; late white noise, seed 17, scale 0.012. The inherited #1152 hash path fails this series on the late gate and is not used.

## Rolling level
Local Wave32 H1 rolling-level hold did not fire. Desk check, owned by another worker: `internal/quote-step-close-dominant-bin-local-level-2026-12-12.md`.
- EURUSD std ≈0.0255, IQR ≈0.0341, near-median ≈0.324. Not nearly constant.
- XAUUSD std ≈0.0262, IQR ≈0.0311, near-median ≈0.343. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.

## 成績
Cloud prescreen did not run. This is not a seal and not a hold.

| 項 | 值 |
|---|---|
| 預篩 | did not run |
| 過閘 | not opened |
| 狀態 | handed for local desk seal only |
| claimable | **≈0.2782%/日**（唔升級） |
| ENABLE | false |

Cloud runner failed on `a6research.wave23_er_push_v1`. `wave33_is_stable_v1` is also absent from this checkout. No wave32 M5 npz cache is present. Public bars were not downloaded. No prescreen hit count is reported. Full 24 was not opened.

## Evidence
Local seal evidence is not on this cloud checkout.  
#1128, #1104, and #1101 stay out of ancestry. #1128 stays held. No second Track 2 mechanism was opened.  
Hold this tip for the local desk seal. Claimable stays 0.2782. ENABLE=false.
