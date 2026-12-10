# 百倍所需厚邊搜尋 — signed-volume-persistence-htf — 2026-12-10

整理時間：2026-12-11 00:06（香港時間 UTC+8）  
Tracker：**AC-272**（父 **AC-131**）  
誰做：本機工人 `bc-72339f1e-0103-581b-985c-bb67fa62f7bf` @ `C:\workspace\a6cow`  
**ENABLE=false**；cost×1.5；oil_mass=0；閘唔放寬；≠ OFI；≠ cum-delta div；≠ RVOL；≠ body-gap VI；≠ amihud。

## 一句

**族 `signed-volume-persistence-htf`（同號 CLV 簽名 bar 連跑 ≥RUN_MIN → PersistWith／Fade／Both；H1 R=6／H4 R=4；24 格）IS-stable 過閘 0／24。近失＝XAU H4 PersistWith／Both（n_is=113；e_is≈+0.203；e_oos≈+0.017；oos_keep≈0.085＜0.5）。ortho 可宣稱維持 ≈0.239%/日；差約 2.56×。`success_claim_3y_100x=false`。狀態＝`FAMILY_EXHAUSTED`。下一＝`volume-delta-exhaustion-htf`（簽名量高潮後淡化；仍訂單流族；≠ amihud）。**

## 證據

- `research/evidence/thick_edge_signed_volume_persistence_htf_2026_12_10/`
- `lib/a6research/signed_volume_persistence_htf_v1.py`
- `lib/a6research/signed_volume_persistence_htf_strats_v1.py`
- `lib/a6research/scripts/run_signed_volume_persistence_htf_v1.py`
