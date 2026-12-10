# 百倍所需厚邊搜尋 — relative-volume-thrust-htf — 2026-12-10

整理時間：2026-12-10 23:53（香港時間 UTC+8）  
Tracker：**AC-271**（父 **AC-131**）  
誰做：本機工人 `bc-41913012-f1f6-55be-af79-5a902e1b7a6f` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ signed-jump-asymmetry**；**≠ jump-intensity-decay**；**≠ realized-kurtosis-crush**；**≠ realized-skew-fade**；**≠ volume-imbalance body-gap**。  
※ 族名鎖定 **`relative-volume-thrust-htf`** — 相對成交量突刺（RVOL=V／mean(V_prior)≥2.0）後延續／淡化；方向取實體符號；再測與 ortho 袖疊 session_order 合成日率；**≠** 高階矩／跳躍；**≠** CROSS_RESIDUAL_ISO／paused；**≠** 假槓桿。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：signed-jump-asymmetry 0／24＋**HIGHER_MOMENT_JUMP_PAUSE**；ortho 主測 ≈**0.239%/日**（差約 2.56× 至 0.61%）→ 本機制層。

---

## 一句

**族 `relative-volume-thrust-htf`（單簿 rolling RVOL＝tick_volume／prior LOOK 均值；RVOL≥2.0 ∧ |body|≥0.05·ATR → ThrustWith／ThrustFade／ThrustBoth；H1 L=96／H4 L=40；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24。過閘格＝XAUUSD H1 ThrustWith／ThrustBoth（同一簿；n_is=142；e_is≈+0.171；e_oos≈+0.100；is_ratio≈1.72；oos_keep≈0.58；solo 代理≈0.0478%/日；|ρ|≈0.103 准入）。強制准入後 session_order OOS≈0.203%/日（相對 ortho base≈0.239% **抬升 −0.036pp**／撞車吞噬）→ **可宣稱疊加維持 ortho≈0.239%/日**（唔納入負抬升）。距 0.61% 仍約 **2.56×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`amihud-illiquidity-thrust-htf`（Amihud |r|／V 非流動性突刺；≠ 相對量能本身；≠ 高階矩／跳躍／iso／paused／假槓桿）。**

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
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守**（RVOL ≠ VR／Hurst／ADF） |
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ jump／skew／kurtosis／signed-jump；≠ volume-imbalance body-gap | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 signed-jump-asymmetry 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| MEANREV_STAT（ADF／Hurst／VR／KPSS／HL） | **PAUSE** |
| 高階矩／跳躍微變（skew／kurtosis／jump-intensity／signed-jump） | **PAUSE**（`HIGHER_MOMENT_JUMP_PAUSE`） |
| pass-below-sleeve-stack-htf | **PASS_BELOW_0P61**（≈0.232%/日） |
| regime-vol-budget-htf | **PASS_BELOW_0P61**（≈0.234%/日） |
| orthogonal-edge-sleeve-htf | **PASS_BELOW_0P61**（≈0.239%/日） |
| signed-jump-asymmetry-htf | **FAMILY_EXHAUSTED**（0／24） |
| **本輪** `relative-volume-thrust-htf` | **`PASS_BELOW_0P61`**（過閘 2／24；疊加負抬升；可宣稱維持 0.239%/日） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`V=tick_volume`（resample 加總；FX 安全）；`baseline=mean(V[i−LOOK … i−1])`；`RVOL=V[i]/baseline`；`RVOL≥RVOL_HI`（**2.0**）觸發；`|close−open|≥MIN_BODY_ATR·ATR`（**0.05**）；方向 `d=sign(close−open)`（flat 則 `sign(close−close_prev)`）：

| mode | 規則 |
|---|---|
| ThrustWith | 延續實體方向（+d；主機制＝量能突刺後延續） |
| ThrustFade | 淡化實體方向（−d） |
| ThrustBoth | With 優先，否則 Fade |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈45。

與上游非同構：高階矩／跳躍＝回報矩／跳躍分數；本族＝**成交量相對突刺**（活動強度，非回報形狀）。≠ volume-imbalance（實體缺口 FILL FADE 幾何）。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 RVOL** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2**（XAU H1 With／Both；簿相同） |
| ortho base session_order OOS | **0.2390%/日** |
| 強制准入後 session_order | **0.2031%/日**（抬升 **−0.0359pp**） |
| **可宣稱主測** | **0.2390%/日**（拒納負抬升） |
| 相對 0.61% | **差 ≈2.56×**（可宣稱）／強制准入則 ≈3.01× |
| 最佳 solo 過閘代理 | ≈0.0478%/日 |
| eqw／naive Σ UB | ≈0.0613%／≈0.5766%/日（naive **非宣稱**） |

失敗標籤：`e_is_nonpos`×18；`e_oos_nonpos`×17；`n_is`×12；`is_ratio`×5；`oos_keep`×4。

### 過閘格

| cell | n_is | e_is | e_oos | is_ratio | oos_keep | solo%/日 | \|ρ\| |
|---|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD H1 ThrustWith | 142 | +0.171 | +0.100 | 1.72 | 0.58 | **0.0478** | 0.103 |
| XAUUSD H1 ThrustBoth | 142 | +0.171 | +0.100 | 1.72 | 0.58 | **0.0478** | 0.103 |

讀法：With≡Both（Both 優先 With，本樣本 With 全觸發）。雙正 e 過閘且低相關，但 London session 撞車令疊加**吞噬**既有袖 → 強制准入後日率下降。**唔**事後改 RVOL_HI／LOOK／優先序湊抬升。

結構觀察：FX 多數負 e；金屬 H1 延續有邊但量級≪0.61%；H4 多數 n_is 牆。naive UB≈0.58% 仍 ≪0.61% 且含未過閘／撞車假設 → 非宣稱。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **過閘但疊加無正抬升、遠低 0.61%** → **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍。  
相對量能層有線但唔抬袖疊 → 換下一最短非同構（Amihud 非流動性）。

---

## 6）證據

- Repo：`research/evidence/thick_edge_relative_volume_thrust_htf_2026_12_10/`
- 模組：`lib/a6research/relative_volume_thrust_htf_v1.py`
- 策略：`lib/a6research/relative_volume_thrust_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_relative_volume_thrust_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 signed-jump：`research/evidence/thick_edge_signed_jump_asymmetry_htf_2026_12_10/`
- 分支：`cursor/relative-volume-thrust-htf-7a6f` @ `C:\workspace\a6cow`
- 全文：`docs/relative-volume-thrust-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`amihud-illiquidity-thrust-htf`** — Amihud |r|／V 非流動性突刺後延續／淡化（**≠** 相對成交量本身；**≠** jump intensity；**≠** signed jump；**≠** kurtosis；**≠** skew；**≠** volume-imbalance body-gap；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶。

---

## 8）能力對齊一句

@$10k／ortho 可宣稱≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。本族過閘但唔抬疊。未 ENABLE。
