# quote-close-half-window-bin-agree-proxy-shock-htf — Track 2 Q2HO

整理時間：2026-12-12 17:19（香港時間 UTC+8）  
Worker：cloud handoff for local DESKTOP-PKSLKH3 · Exness M5  
Branch：`cursor/q2ho-quote-close-half-window-bin-agree-proxy-shock-htf-a730`  
**ENABLE=false**；可宣稱維持 **PTISRC ≈0.2782%/日**。  
Cloud screen is not the seal. The missing cloud modules and cache are not a hold and not a seal. Geometry is not a daily rate and is not the seal. Local rerun on DESKTOP-PKSLKH3 is the seal.

## 上游
- #1156 QCDBL：ZERO_FAMILY_EXHAUSTED 0／24；prescreen 3／6；full 24 ran；seal `1a1149ccc1253067898d60b5f7a16123755d2182`
- Best nonpass ≈0.1292%/day not admitted.
- Accepted head `df2e6c04e60d4c0e3f3e495eeb808ff10eefb083`.
- This tip merge-base equals that accepted head. Git base equals that head.
- #1156 stays sealed. Do not replace #1156.
- #1152 stays sealed. Seal `f1018a9f7a2863ae8dbec807f456747431a68308`. Accepted #1152 head `4308788b503725fec99d361e54ea0ca6ef24dda5`.
- #1104 head `a3c21dc25f791e8cfe578abafa28146e1768374f` is not an ancestor. #1104 stays held unsealed.
- #1101 seal `a624770c912f1e457c9d14e8b5e1add0add76298` is not an ancestor.
- #1128 modal share stays held. Tip `1797b2b1760632bd636d627d14479ff2514034ac` is not an ancestor.

## 機制
- Live series：inside WIN=24, split the closes into the first 12 and the last 12.
- Demean each half and take the real FFT.
- The live series is 1 when both halves share the same non-DC dominant bin, and 0 otherwise.
- A power within `1e-9` relative of the half maximum is a tie. Ties take the lowest non-DC bin.
- A zero-variance half scores 0. Windows need fully finite closes.
- `compute_qchwba_z_level` calls `quote_close_half_window_bin_agree_series`.
- Identity reprint：period-6 sine = 1, period-12 sine = 1, period-2 alternation = 1, straight line = 1, static parabola = 1, two equal tones at period 6 and period 12 = 1, zero-variance = 0.
- Not the sealed dominant harmonic share. Two-tone agreement is 1 while harmonic share is 0.5.
- Not the sealed dominant-bin location. Period-2 agreement is 1 while dominant-bin location is 0.
- Not a higher-order fit residual ratio. Not a cubic or later polynomial residual. Not a quadratic-coefficient bow. Not a residual-from-line share. Not a linear residual-to-span ratio. Not a run length. Not a reversal delay. Not a post-high share. Not adjacent-window size expansion.
- Modes：QchwbaFail／QchwbaClear／QchwbaBoth
- Geometry assert：GEOM_OK. Early = 1.0000, late ≈0.2917, std ≈0.4874. Geometry is not a daily rate and is not the seal.
- Correlation cut stays withdrawn. Standing neighbor gate is mean abs.

## Geometry vs neighbors
Geometry recheck on this tip. Standing neighbor gate holds a class only when mean abs versus a sealed screen is below 0.20. The geometry path clears that gate.

| Peer | mean abs | corr |
|---|---|---|
| QCDHS #1152 close-path dominant harmonic share | ≈0.2221 | ≈0.7295 |
| QCDBL #1156 close-path dominant-bin location | ≈0.3092 | ≈0.5448 |
| change-size persistence | ≈0.3321 | ≈0.6763 |
| QBCT body-center travel | ≈0.3355 | ≈0.6819 |
| close-path tortuosity | ≈0.3782 | ≈0.5287 |

Nearest sealed peer on this geometry path: #1152 harmonic share, mean abs ≈0.2221. Mean abs stays at or above 0.20. 87 compared screens. Geometry hold hits 0.

Geometry closes: early period-12 sine, amplitude 0.020; late hash, seed 17, scale 0.008. The inherited #1156 white path, period-8 sine then white noise seed 17 scale 0.012, clears the synthetic gate and fails the neighbor gate versus #1152 harmonic share, mean abs ≈0.1919. That path is not used.

## Rolling level
Local Wave32 H1 rolling-level hold did not fire. Desk check, owned by another worker: `internal/quote-step-close-half-window-bin-agree-local-level-2026-12-12.md`.
- EURUSD std ≈0.1082, IQR ≈0.1198, near-median ≈0.0988. Not nearly constant.
- XAUUSD std ≈0.1017, IQR ≈0.1094, near-median ≈0.1057. Not nearly constant.
- Neither book has std ≤0.01, IQR ≤0.02, or near-median share ≥0.95.
- The desk series uses the same tie rule: a power within `1e-9` relative of the half maximum is a tie, and ties take the lowest non-DC bin.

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
