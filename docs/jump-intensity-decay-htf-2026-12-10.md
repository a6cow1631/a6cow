# 百倍所需厚邊搜尋 — jump-intensity-decay-htf — 2026-12-10

整理時間：2026-12-10 23:45（香港時間 UTC+8）  
Tracker：**AC-269**（父 **AC-131**）  
誰做：本機工人 `bc-8d14660e-96a6-5da4-bec6-5386f076322a` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**（ADF／Hurst／VR／KPSS／HL 唔重開）；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ realized-kurtosis-crush**；**≠ realized-skew-fade**。  
※ 族名鎖定 **`jump-intensity-decay-htf`** — 極端已實現跳躍強度（|r|≥2.5·MAD-scale 分數）後衰減／正態化；方向取最近完成回報符號；再測與 ortho 袖疊 session_order 合成日率；**≠** kurtosis crush；**≠** skew fade；**≠** MEANREV_STAT；**≠** CROSS_RESIDUAL_ISO／paused；**≠** 假槓桿；**≠** 放寬閘。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：realized-kurtosis-crush 0／24；ortho 主測 ≈**0.239%/日**（差約 2.56× 至 0.61%）→ 本機制層。

---

## 一句

**族 `jump-intensity-decay-htf`（單簿 rolling jump intensity＝|r|≥2.5·1.4826·MAD 分數；intens≥0.12 → JumpDecay／JumpWith／JumpBoth；H1 L=96／H4 L=40；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。主失敗標籤＝n_is×24＋e_is_nonpos×19＋e_oos_nonpos×16＋is_ratio×6＋oos_keep×4＋e_is_knife×3。近失＝XAUUSD H4 JumpWith／JumpBoth（n_is=68；e_is≈+0.301；e_oos≈+0.062；oos_keep≈0.207；近失代理≈0.0080%/日；唔准入）／GBPUSD H4 JumpDecay（n_is=98；e_is≈+0.0028 knife；is_ratio≈0.029）。ortho base session_order 維持 ≈0.239%/日（抬升 0；差約 2.56×）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`signed-jump-asymmetry-htf`（跳躍簇後有號大動失衡；≠ jump intensity 分數；≠ kurtosis；≠ skew；≠ ADF／Hurst／VR／KPSS；≠ iso／paused／假槓桿）。**

---

## 0）紅線自檢

| # | 紅線 | 本輪 |
|---|---|---|
| R1 | ENABLE／AllowSend=false | **守** |
| R2 | 生產 8% 不改 | **守** |
| R3 | oil_mass=0 | **守** |
| R4 | cost×1.5 主報 | **守** |
| R5 | 唔放寬 e_is／is_ratio／oos_keep／n_is | **守** |
| R6 | 超短 HFT 暫停 | **守** |
| R7 | 禁假槓桿／VS&lt;1 湊日率 | **守** |
| R8 | 未實測唔報 `success_claim_3y_100x` | **守**（false） |
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守**（跳躍強度分數 ≠ VR／Hurst／ADF） |
| R13+ | **CROSS_RESIDUAL_ISO_PAUSE**；唔重開單袖微變；≠ kurtosis；≠ skew | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 realized-kurtosis-crush 全表維持；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| MEANREV_STAT（ADF／Hurst／VR／KPSS／HL） | **PAUSE** |
| pass-below-sleeve-stack-htf | **PASS_BELOW_0P61**（≈0.232%/日） |
| regime-vol-budget-htf | **PASS_BELOW_0P61**（≈0.234%/日） |
| orthogonal-edge-sleeve-htf | **PASS_BELOW_0P61**（≈0.239%/日） |
| realized-skew-fade-htf | **FAMILY_EXHAUSTED**（0／24） |
| realized-kurtosis-crush-htf | **FAMILY_EXHAUSTED**（0／24） |
| **本輪** `jump-intensity-decay-htf` | **`FAMILY_EXHAUSTED`**（0／24；疊加抬升 0） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`r=log(C/C_prev)`；`s=1.4826·MAD(r)` over LOOK（H1=96；H4=40）；`intensity=mean(|r|≥JUMP_Z·s)`；JUMP_Z=**2.50**；intensity≥**0.12** 觸發；方向 `d=sign(r_last)`：

| mode | 規則 |
|---|---|
| JumpDecay | 淡化最近回報（−d；主機制＝跳躍強度極端後衰減） |
| JumpWith | 延續最近回報（+d） |
| JumpBoth | With 優先，否則 Decay |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50 重疊。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 JID** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| ortho base session_order OOS | **0.2390%/日** |
| **主測（base＋JID 准入）** | **0.2390%/日**（准入 0；抬升 0） |
| 相對 0.61% | **差 ≈2.56×** |
| 近失代理（唔准入） | ≈0.0080%/日（XAU H4 JumpWith）；GBP H4 JumpDecay n_is=98 近硬閘 |

失敗標籤：`n_is`×24；`e_is_nonpos`×19；`e_oos_nonpos`×16；`is_ratio`×6；`oos_keep`×4；`e_is_knife`×3。

結構觀察：JUMP_HI=0.12 下全格 n_is&lt;100（極端觸發稀疏）；cost×1.5 下多數負 e_is。XAU H4 With／Both 有正 e_is／弱正 e_oos 但 oos_keep&lt;0.5；GBP H4 Decay 近 n_is=100 但 e_is knife＋is_ratio 崩。無過閘袖可疊加。可宣稱合成維持上游 0.239%/日。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **無過閘＋疊加無抬升** → **`FAMILY_EXHAUSTED`**。  
唔加假槓桿／放寬／重開 paused／iso／MEANREV_STAT／kurtosis／skew。  
換下一最短非同構層（有號跳躍失衡）。

---

## 6）證據

- Repo：`research/evidence/thick_edge_jump_intensity_decay_htf_2026_12_10/`
- 模組：`lib/a6research/jump_intensity_decay_htf_v1.py`
- 策略：`lib/a6research/jump_intensity_decay_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_jump_intensity_decay_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 kurtosis：`research/evidence/thick_edge_realized_kurtosis_crush_htf_2026_12_10/`
- 分支：`cursor/jump-intensity-decay-htf-322a` @ `C:\workspace\a6cow`
- 全文：`docs/jump-intensity-decay-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`signed-jump-asymmetry-htf`** — 跳躍簇後有號大動失衡／延續或反轉（**≠** jump intensity 分數；**≠** kurtosis crush；**≠** skew fade；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶。

---

## 8）能力對齊一句

@$10k／ortho+JID≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。未 ENABLE。
