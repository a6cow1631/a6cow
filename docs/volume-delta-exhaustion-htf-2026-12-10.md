# 百倍所需厚邊搜尋 — volume-delta-exhaustion-htf — 2026-12-10

整理時間：2026-12-11 00:07（香港時間 UTC+8）  
Tracker：**AC-273**（父 **AC-131**）  
誰做：本機工人 `bc-a68e3f7d-4950-54f3-9adb-9a2da2527f30` @ `C:\workspace\a6cow`  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；≠ OFI；≠ CDD；≠ SVP；≠ RVOL；≠ body-gap VI；≠ amihud。

## 一句

**族 `volume-delta-exhaustion-htf`（|CLV 簽名量|高潮 ≥CLIMAX_MULT·rolling mean 後淡化 ≤FADE_FRAC → ExhaustFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；24 格）IS-stable 過閘 0／24。近失＝XAU H4 ExhaustWith（n_is=183；e_is≈+0.240；e_oos≈+0.060；oos_keep≈0.249＜0.5）同 XAU H1 ExhaustWith（n_is=235；e_is≈+0.255；e_oos≈+0.059；oos_keep≈0.232＜0.5）。ortho 可宣稱維持 ≈0.239%/日；差約 2.56×。`success_claim_3y_100x=false`。狀態＝`FAMILY_EXHAUSTED`。下一＝`absorption-delta-htf`（高 |signed-vol| 努力＋壓縮波幅；effort≠result；仍訂單流族；≠ VDE climax-fade；≠ amihud）。**

## 證據

- `research/evidence/thick_edge_volume_delta_exhaustion_htf_2026_12_10/`
- `lib/a6research/volume_delta_exhaustion_htf_v1.py`
- `lib/a6research/volume_delta_exhaustion_htf_strats_v1.py`
- `lib/a6research/scripts/run_volume_delta_exhaustion_htf_v1.py`
