# 百倍所需厚邊搜尋 — corwin-schultz-spread-htf — 2026-12-10

整理時間：2026-12-11 00:30（香港時間 UTC+8）  
Tracker：**AC-278**（父 **AC-131**）  
誰做：本機工人 `bc-e6b5d272-9d84-53db-be90-9b0381f4cf4b` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ Roll 序列共變**；**≠ VPIN 量桶 τ**；**≠ Kyle |ΔP|/|Σs|**；**≠ amihud |r|/V**；**≠ absorption／VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`corwin-schultz-spread-htf`** — Corwin–Schultz（2012）高低價兩日有效價差 S=2(e^α−1)/(1+e^α) 高潮後淡化 → CSFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：roll-effective-spread-htf PASS_BELOW_0P61（2／24；solo≈0.010%/日；准入後 session_order≈0.253%/日；ortho base≈0.239%；抬升 +0.014pp；差約 2.41×）→ 本微結構層。

---

## 一句

**族 `corwin-schultz-spread-htf`（Corwin–Schultz 兩 bar HL S 高潮≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → CSFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；W=CS_PAIR=2；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。solo 無過閘；疊加維持 ortho≈0.239%/日（抬升 0）。距 0.61% 約 **2.56×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`abdi-ranaldo-spread-htf`（Abdi–Ranaldo 中價相對高低有效價差代理高潮後淡化；≠ CS 兩 bar HL；≠ Roll 序列共變；≠ VPIN；≠ Kyle；≠ amihud）。**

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
| R9–R12 | 日曆／session-range／bar／meanrev-stat 暫停 | **守** |
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ Roll；≠ VPIN；≠ Kyle；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 roll-effective-spread 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| MEANREV_STAT（ADF／Hurst／VR／KPSS／HL） | **PAUSE** |
| 高階矩／跳躍微變 | **PAUSE**（`HIGHER_MOMENT_JUMP_PAUSE`） |
| orthogonal-edge-sleeve-htf | **PASS_BELOW_0P61**（≈0.239%/日） |
| relative-volume-thrust-htf | **PASS_BELOW_0P61** |
| volume-imbalance-htf（body-gap） | **PASS_BELOW_0P61**（≠ 本族） |
| order-flow-imbalance-htf | **FAMILY_EXHAUSTED**（0／24） |
| cum-delta-divergence-htf | **FAMILY_EXHAUSTED**（0／24） |
| signed-volume-persistence-htf | **FAMILY_EXHAUSTED**（0／24） |
| volume-delta-exhaustion-htf | **FAMILY_EXHAUSTED**（0／24） |
| absorption-delta-htf | **FAMILY_EXHAUSTED**（0／24） |
| kyle-lambda-proxy-htf | **PASS_BELOW_0P61**（2／24；疊加負抬升） |
| vpin-toxicity-proxy-htf | **FAMILY_EXHAUSTED**（0／24） |
| roll-effective-spread-htf | **PASS_BELOW_0P61**（2／24；疊加 +0.014pp → ≈0.253%/日） |
| **本輪** `corwin-schultz-spread-htf` | **`FAMILY_EXHAUSTED`**（0／24；抬升 0） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；每 bar（需前一 bar）：

- β = [ln(H_t/L_t)]² + [ln(H_{t−1}/L_{t−1})]²
- γ = [ln(max(H_t,H_{t−1}) / min(L_t,L_{t−1}))]²
- α = (√(2β)−√β)/(3−2√2) − √(γ/(3−2√2))
- **S = 2(e^α−1)/(1+e^α)**；非有限或 S&lt;0 → 0（Corwin–Schultz 2012；**CS_PAIR=2**；≠ Roll COV_WIN=12）
- 高潮：`S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j])`（**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12**）
- 淡化：高潮後 **FADE_MAX** 內 `S[i] ≤ FADE_FRAC · climax_S`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化 bar 本身唔係新高潮
- 方向 `d = sign(Δclose)` 於高潮 bar（≠ Roll 序列共變 bounce 量測；量測本身無 |Σs|／V／Cov）

| mode | 規則 |
|---|---|
| CSWith | 延續 bounce 方向（+d） |
| CSFade | 淡化 bounce 方向（−d） |
| CSBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：Roll＝**價格序列共變** S；VPIN＝**等量桶** τ；Kyle＝**λ=|ΔP|/|Σs|**；amihud＝**無符號** |r|/V；OFI＝固定 bar 窗失衡水平；absorption＝同 bar 雙閘；VDE＝高潮在 **|s|**；本族＝**兩 bar 高低價** Corwin–Schultz S 高潮→淡化。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 corwin-schultz-spread** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2390%/日**（准入 0；抬升 **0**） |
| 最佳 solo 過閘代理 | **無** |
| **可宣稱主測（本輪）** | **0.2390%/日** |
| 相對 0.61% | **差 ≈2.56×** |

失敗標籤：`e_is_nonpos`×21；`e_oos_nonpos`×19；`is_ratio`×3；`e_is_knife`×2；`oos_keep`×1。

### 過閘格

無。

### 近失（唔過閘）

| cell | n_is | e_is | e_oos | 註 |
|---|---:|---:|---:|---|
| XAUUSD H4 CSFade | 214 | +0.020 | +0.015 | **e_is_knife**（&lt;0.03）；is_ratio／oos_keep 過 |
| XAUUSD H4 CSBoth | 214 | +0.020 | +0.015 | 與 Fade **同構**（Both→Fade）；同上刀口 |
| XAUUSD H4 CSWith | 214 | +0.030 | −0.172 | e_oos 崩；oos_keep |

讀法：僅黃金 H4 淡化近刀口但仍低 e_is 地板 0.03；其餘符號／TF 幾乎全面 e_is／e_oos 非正。**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／CS_PAIR 湊過閘。

`success_claim_3y_100x=false`。

上游 roll 另報可宣稱≈0.253%/日（本輪 base 仍用 ortho≈0.239%，因 roll 袖未凍結入 FROZEN_SLEEVES；本族 0 准入故本輪主測＝ortho base）。

---

## 5）判定

主測 **0／24 過閘** → **`FAMILY_EXHAUSTED`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud／VPIN／Kyle／Roll 微變。  
Corwin–Schultz 高低價有效價差淡化喺本閘下無過閘線 → 換下一最短**微結構價差**非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_corwin_schultz_spread_htf_2026_12_10/`
- 模組：`lib/a6research/corwin_schultz_spread_htf_v1.py`
- 策略：`lib/a6research/corwin_schultz_spread_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_corwin_schultz_spread_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 roll：`research/evidence/thick_edge_roll_effective_spread_htf_2026_12_10/`
- 分支：`cursor/corwin-schultz-spread-htf-cf4b` @ `C:\workspace\a6cow`
- 全文：`docs/corwin-schultz-spread-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`abdi-ranaldo-spread-htf`** — Abdi–Ranaldo（2017）中價相對當日高低之有效價差代理高潮後淡化／延續（**≠** Corwin–Schultz 兩 bar HL α；**≠** Roll 序列共變 S；**≠** VPIN 量桶 τ；**≠** Kyle |ΔP|/|Σs|；**≠** amihud 無符號 |r|/V；**≠** absorption 同 bar 雙閘；**≠** VDE |s| climax；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾微結構價差族。

---

## 8）能力對齊一句

@$10k／本輪可宣稱≈0.239%/日 → 期望日利約 **$24**；上游 roll 另報≈0.253%/日仍遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×**（相對本輪主測）／**2.41×**（相對上游 roll 疊加）。本族 0／24 耗盡。未 ENABLE。
