# 百倍所需厚邊搜尋 — rogers-satchell-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:19（香港時間 UTC+8）  
Tracker：**AC-412**（父 **AC-131**；上游 YZARC 0／24；YZ σ×{r,|r|} 格完）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ Parkinson／QRSRC**；**≠ RSRC（realized-spread）**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。YZ／GK 格已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`rogers-satchell-return-crosscorr-htf`** — Rogers–Satchell（1991）intraday vol σ̂＝√max(ln(H/C)ln(H/O)+ln(L/C)ln(L/O), 0) 與有號 mid 回報 r 之 lag-1 **中心化互相關**；|ρ| 高潮後淡化 → RosatFade／With／Both。  
※ Token **ROSATRC／Rosat\*** — ≠ realized-spread **RSRC／Rsrc\***。  
期望≠保證。

上游：yang-zhang-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；YZ σ×{r,|r|} 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `rogers-satchell-return-crosscorr-htf`（ROSATRC：ROSATRC_WIN=24；lag-1 centered cross-corr of Rogers–Satchell intraday vol σ × signed mid r；|ρ|≥CLIMAX_MULT·mean 後淡化 → RosatFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；C=2.0／F=0.45；24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。本族無過閘線可疊加（抬升 0；ortho base≈0.2565%/日）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`rogers-satchell-abs-return-crosscorr-htf`（RS σ × |r|；≠ ROSATRC；≠ YZARC／YZRC；≠ GKARC／GKRC；≠ Parkinson／QRSRC；≠ RSRC realized；≠ HGRC／HGARC；≠ HERC／HEARC）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 YZ／GK／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ RSRC realized；≠ 假槓桿）。

---

## 1）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| 本族袖疊加 | **無**（抬升 0；ortho≈0.2565%/日） |
| 最佳 solo 過閘 | **無** |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC） |
| 相對 0.61% | **差 ≈2.20×** |

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×16；`is_ratio`×6；`oos_keep`×2。

近失：`XAUUSD-ROSATCHTF-H4-RosatWith`（n_is=25；e_is≈+0.175；e_oos≈+0.456；is_ratio≈0.384）— 樣本牆＋is_ratio；**唔**放寬。  
次近：`EURUSD-H4-RosatWith`（n_is=16；雙正邊；oos_keep≈0.184）。

診斷（凍結 knob、唔改閘）：
- **機制幾何成立**（geom 過閘；overnight-gap → ≠ YZ；full-span body RS≈0 vs doji RS>0 → ≠ GK／QRSRC；≠ RSRC realized）。
- 實盤 24 格全敗於 n_is／邊／OOS。**唔**改閘／knob。

讀法：機制＝Rogers–Satchell 日內波動（無隔夜）與滯後有號 mid 回報互相關；≠ YZ 含隔夜、≠ GK、≠ QRSRC／Parkinson、≠ realized-spread。

---

## 2）判定

**`FAMILY_EXHAUSTED`**。RS×r 幾何成立但 0 線過閘；可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`rogers-satchell-abs-return-crosscorr-htf`**（RS σ × |r|）。

---

## 3）證據

- `research/evidence/thick_edge_rogers_satchell_return_crosscorr_htf_2026_12_10/`
- summary sha256：`6e4c2e13a5aa38975a6af79d164ace42d96cb8dce7f2de942a70da47cac16fab`
- handoff sha256：`7e459f3f5cb98ef474e336ee22f3bed1b3fbeef1ecaf108f6d36511a8125c08e`
- `lib/a6research/rogers_satchell_return_crosscorr_htf_v1.py`／`rogers_satchell_return_crosscorr_htf_strats_v1.py`
- 分支：`cursor/rogers-satchell-return-crosscorr-htf-ba4d`
- PR：https://github.com/a6cow1631/a6cow/pull/331（stack on #330）
- 手交 ts_hk：`2026-12-11 08:19:05`
- PAUSE：`ROGERS_SATCHELL_RETURN_CROSSCORR_PAUSE`
