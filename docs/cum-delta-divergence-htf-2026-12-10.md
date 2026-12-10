# 百倍所需厚邊搜尋 — cum-delta-divergence-htf — 2026-12-10

整理時間：2026-12-11 00:05（香港時間 UTC+8）  
Tracker：**AC-272**（父 **AC-131**）  
誰做：本機工人 `bc-72339f1e-0103-581b-985c-bb67fa62f7bf` @ `C:\workspace\a6cow`  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；≠ OFI 水平；≠ RVOL；≠ body-gap VI；≠ amihud。

## 一句

**族 `cum-delta-divergence-htf`（價 HH／LL vs 累積 CLV 簽名量未同步 → DivFade／With／Both；H1 S=24／H4 S=12；24 格）IS-stable 過閘 0／24。樣本充足（n_is 多 ≥100）但 e_is 多數負。近失＝XAU H1 DivWith（n_is=189；e_is≈+0.037；e_oos≈+0.139；is_ratio≈0.266＜0.6）。ortho 可宣稱維持 ≈0.239%/日；差約 2.56×。`success_claim_3y_100x=false`。狀態＝`FAMILY_EXHAUSTED`。下一＝`signed-volume-persistence-htf`。**

## 證據

- `research/evidence/thick_edge_cum_delta_divergence_htf_2026_12_10/`
- `lib/a6research/cum_delta_divergence_htf_v1.py`
- `lib/a6research/cum_delta_divergence_htf_strats_v1.py`
- `lib/a6research/scripts/run_cum_delta_divergence_htf_v1.py`
