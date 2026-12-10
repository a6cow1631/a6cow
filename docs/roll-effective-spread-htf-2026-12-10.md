# 百倍所需厚邊搜尋 — roll-effective-spread-htf — 2026-12-10

整理時間：2026-12-11 00:25（香港時間 UTC+8）  
Tracker：**AC-277**（父 **AC-131**）  
誰做：本機工人 `bc-1684ed1b-bfb1-59ea-a05c-5243af093efc` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ VPIN 量桶 τ**；**≠ Kyle |ΔP|/|Σs|**；**≠ amihud |r|/V**；**≠ absorption／VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`roll-effective-spread-htf`** — Roll（1984）序列共變有效價差 S=2√max(−Cov(Δp_t,Δp_{t−1}),0) 高潮後淡化 → RollFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：vpin-toxicity-proxy-htf FAMILY_EXHAUSTED（0／24；可宣稱疊加維持 ortho≈0.239%/日；差約 2.56×）→ 本微結構層。

---

## 一句

**族 `roll-effective-spread-htf`（S=2√max(−γ₁,0)≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → RollFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；W=12；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24（XAU H1 RollFade＝RollBoth 同構）。solo≈0.010%/日；|ρ|≈0.035 准入 2 後 session_order ≈0.253%/日（ortho base≈0.239%；抬升 **+0.014pp**）。距 0.61% 約 **2.41×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`corwin-schultz-spread-htf`（Corwin–Schultz 高低價有效價差代理高潮後淡化；≠ Roll 序列共變；≠ VPIN；≠ Kyle；≠ amihud）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ VPIN；≠ Kyle；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 vpin-toxicity 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| **本輪** `roll-effective-spread-htf` | **`PASS_BELOW_0P61`**（2／24；疊加正抬升 +0.014pp） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；每 bar：

- `Δp_t = close[t] − close[t−1]`
- **COV_WIN=12**：`γ₁[i] = Cov(Δp_j, Δp_{j−1})`，j∈[i−W+1 … i]（≠ Kyle IMPACT_WIN=4；≠ VPIN 量桶）
- `S_i = 2 · √max(−γ₁[i], 0)`（Roll 1984 有效價差；γ₁≥0 → S=0）
- 高潮：`S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j])`（**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12**）
- 淡化：高潮後 **FADE_MAX** 內 `S[i] ≤ FADE_FRAC · climax_S`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化 bar 本身唔係新高潮
- 方向 `d = sign(Δp)` 於高潮 bar（bounce 方向；≠ VPIN sign(Σs)；量測本身無 |Σs|／V）

| mode | 規則 |
|---|---|
| RollWith | 延續 bounce 方向（+d） |
| RollFade | 淡化 bounce 方向（−d） |
| RollBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：VPIN＝**等量桶** τ=|Σs|/ΣV；Kyle＝**λ=|ΔP|/|Σs|**；amihud＝**無符號** |r|/V；OFI＝固定 bar 窗失衡水平；absorption＝同 bar 雙閘；VDE＝高潮在 **|s|**；本族＝**價格序列共變** Roll S 高潮→淡化。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 roll-effective-spread** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2532%/日**（准入 2；抬升 **+0.0142pp**） |
| 最佳 solo 過閘代理 | **0.0100%/日**（XAU H1 RollFade／Both） |
| **可宣稱主測** | **0.2532%/日** |
| 相對 0.61% | **差 ≈2.41×** |

失敗標籤：`e_is_nonpos`×20；`e_oos_nonpos`×20；`n_is`×12；`is_ratio`×2；`oos_keep`×2。

### 過閘格

| cell | n_is | e_is | e_oos | proxy_oos | 註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H1 RollFade | 140 | +0.045 | +0.025 | 0.0100%/日 | IS-stable；|ρ|≈0.035 准入 |
| XAUUSD H1 RollBoth | 140 | +0.045 | +0.025 | 0.0100%/日 | 與 Fade **同構**（Both→Fade） |

### 近失（唔過閘）

| cell | n_is | e_is | e_oos | 註 |
|---|---:|---:|---:|---|
| XAUUSD H1 RollWith | 140 | −0.049 | +0.039 | e_is 非正；is_ratio |
| XAUUSD H4 RollWith | 35 | +0.197 | −0.056 | n_is 牆；OOS 崩 |
| XAGUSD H4 RollWith | 54 | +0.269 | −0.392 | n_is 牆；OOS 崩 |

讀法：僅黃金 H1 淡化過閘；solo 日率極薄；准入後有**微正抬升**但仍遠低 0.61%。Fade≡Both 同構雙准入已披露。**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／COV_WIN 湊抬升。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **2／24 過閘且疊加未抬至 0.61%**（正抬升 +0.014pp → ≈0.253%/日）→ **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud／VPIN／Kyle 微變。  
Roll 序列共變有效價差淡化有薄正邊＋微正疊加但唔夠厚 → 換下一最短**微結構價差**非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_roll_effective_spread_htf_2026_12_10/`
- 模組：`lib/a6research/roll_effective_spread_htf_v1.py`
- 策略：`lib/a6research/roll_effective_spread_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_roll_effective_spread_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 vpin：`research/evidence/thick_edge_vpin_toxicity_proxy_htf_2026_12_10/`
- 分支：`cursor/roll-effective-spread-htf-3efc` @ `C:\workspace\a6cow`
- 全文：`docs/roll-effective-spread-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`corwin-schultz-spread-htf`** — Corwin–Schultz（2012）高低價兩日有效價差代理高潮後淡化／延續（**≠** Roll 序列共變 S；**≠** VPIN 量桶 τ；**≠** Kyle |ΔP|/|Σs|；**≠** amihud 無符號 |r|/V；**≠** absorption 同 bar 雙閘；**≠** VDE |s| climax；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾微結構價差族。

---

## 8）能力對齊一句

@$10k／可宣稱≈0.253%/日 → 期望日利約 **$25**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.41×** 邊。本族 2／24 有過閘＋微正抬疊，未達標。未 ENABLE。
