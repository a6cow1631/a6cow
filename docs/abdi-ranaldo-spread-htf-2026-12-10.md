# 百倍所需厚邊搜尋 — abdi-ranaldo-spread-htf — 2026-12-10

整理時間：2026-12-11 00:35（香港時間 UTC+8）  
Tracker：**AC-279**（父 **AC-131**）  
誰做：本機工人 `bc-4b403524-21fb-590d-a722-08139d031967` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ Corwin–Schultz 兩 bar HL**；**≠ Roll 序列共變**；**≠ VPIN 量桶 τ**；**≠ Kyle |ΔP|/|Σs|**；**≠ amihud |r|/V**；**≠ absorption／VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`abdi-ranaldo-spread-htf`** — Abdi–Ranaldo（2017）中價相對高低有效價差 S=2√max((c−η_t)(c−η_{t−1}),0) 高潮後淡化 → ARFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：corwin-schultz-spread-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱 ortho≈0.239%/日；roll 另報≈0.253%（+0.014pp）仍未凍結入 base → 本微結構層。

---

## 一句

**族 `abdi-ranaldo-spread-htf`（Abdi–Ranaldo 中價相對高低 S 高潮≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → ARFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；W=AR_PAIR=2；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 1／24（XAU H4 ARWith）。solo≈0.049%/日；|ρ|≈0.009 准入 1 後 session_order ≈0.2565%/日（ortho base≈0.239%；抬升 **+0.0176pp**）。距 0.61% 約 **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`fht-zero-return-spread-htf`（FHT 零報酬潛在流動性價差高潮後淡化；≠ AR 中價相對高低；≠ CS 兩 bar HL；≠ Roll；≠ VPIN；≠ Kyle；≠ amihud）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ CS；≠ Roll；≠ VPIN；≠ Kyle；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 corwin-schultz-spread 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| roll-effective-spread-htf | **PASS_BELOW_0P61**（2／24；疊加 +0.014pp → ≈0.253%/日；**未凍結入 base**） |
| corwin-schultz-spread-htf | **FAMILY_EXHAUSTED**（0／24；抬升 0） |
| **本輪** `abdi-ranaldo-spread-htf` | **`PASS_BELOW_0P61`**（1／24；抬升 +0.0176pp → ≈0.2565%/日） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；每 bar（需前一 bar 中價）：

- η_t = (ln H_t + ln L_t) / 2（log mid-range）
- c_t = ln C_t
- **S = 2 √ max((c_t − η_t)(c_t − η_{t−1}), 0)**；非有限或 prod≤0 → 0（Abdi–Ranaldo 2017 因果版用 η_{t−1}，唔用 η_{t+1} 防前瞻；**AR_PAIR=2**；≠ CS_PAIR β/γ/α；≠ Roll COV_WIN=12）
- 高潮：`S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j])`（**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12**）
- 淡化：高潮後 **FADE_MAX** 內 `S[i] ≤ FADE_FRAC · climax_S`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化 bar 本身唔係新高潮
- 方向 `d = sign(Δclose)` 於高潮 bar（量測本身無 |Σs|／V／Cov／CS α）

| mode | 規則 |
|---|---|
| ARWith | 延續 bounce 方向（+d） |
| ARFade | 淡化 bounce 方向（−d） |
| ARBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：CS＝**兩 bar 高低價** α→S；Roll＝**價格序列共變** S；VPIN＝**等量桶** τ；Kyle＝**λ=|ΔP|/|Σs|**；amihud＝**無符號** |r|/V；OFI＝固定 bar 窗失衡水平；absorption＝同 bar 雙閘；VDE＝高潮在 **|s|**；本族＝**收盤相對高低中價** Abdi–Ranaldo S 高潮→淡化。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 abdi-ranaldo-spread** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **1** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2565%/日**（准入 1；抬升 **+0.0176pp**） |
| 最佳 solo 過閘代理 | **≈0.0490%/日** |
| **可宣稱主測（本輪）** | **0.2565%/日** |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`e_is_nonpos`×17；`e_oos_nonpos`×21；`oos_keep`×4；`e_is_knife`×3；`is_ratio`×2。

### 過閘格

| cell | n_is | e_is | e_oos | is_ratio | oos_keep | solo 代理 | \|ρ\| |
|---|---:|---:|---:|---:|---:|---:|---:|
| XAUUSD H4 ARWith | 189 | +0.121 | +0.102 | 1.19 | 0.84 | ≈0.049%/日 | ≈0.009 |

### 近失（唔過閘）

| cell | n_is | e_is | e_oos | 註 |
|---|---:|---:|---:|---|
| XAUUSD H1 ARFade | 249 | +0.031 | +0.191 | **is_ratio**≈0.163＜0.6（雙正但 IS≪OOS） |
| XAUUSD H1 ARBoth | 249 | +0.031 | +0.191 | 與 Fade **同構**（Both→Fade）；同上 |
| XAGUSD H4 ARWith | 180 | +0.087 | −0.134 | e_oos 崩；oos_keep |

讀法：黃金 H4 **With（延續）** 過閘且極低相關准入；Fade 在 H1 雙正但 is_ratio 牆。**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／AR_PAIR 湊過閘。

`success_claim_3y_100x=false`。

對比上游：roll 另報≈0.253%/日（+0.014pp；未凍結）；本族抬升 **+0.0176pp** → 可宣稱≈0.2565%/日（優於 roll 另報，仍遠低 0.61%）。

---

## 5）判定

主測 **1／24 過閘**＋正抬升但仍 ＜0.61% → **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud／VPIN／Kyle／Roll／CS 微變。  
Abdi–Ranaldo 中價相對高低有效價差淡化有薄正邊＋微正疊加但唔夠厚 → 換下一最短**微結構價差**非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_abdi_ranaldo_spread_htf_2026_12_10/`
- 模組：`lib/a6research/abdi_ranaldo_spread_htf_v1.py`
- 策略：`lib/a6research/abdi_ranaldo_spread_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_abdi_ranaldo_spread_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 CS：`research/evidence/thick_edge_corwin_schultz_spread_htf_2026_12_10/`
- 上游 roll：`research/evidence/thick_edge_roll_effective_spread_htf_2026_12_10/`
- 分支：`cursor/abdi-ranaldo-spread-htf-1967` @ `C:\workspace\a6cow`
- 全文：`docs/abdi-ranaldo-spread-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`fht-zero-return-spread-htf`** — FHT（Fernández-Amador／Hülsewig／Wollmershäuser）零報酬／潛在流動性有效價差代理高潮後淡化／延續（**≠** Abdi–Ranaldo 中價相對高低 S；**≠** Corwin–Schultz 兩 bar HL α；**≠** Roll 序列共變 S；**≠** VPIN 量桶 τ；**≠** Kyle |ΔP|/|Σs|；**≠** amihud 無符號 |r|/V；**≠** absorption 同 bar 雙閘；**≠** VDE |s| climax；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾微結構價差族。

---

## 8）能力對齊一句

@$10k／本輪可宣稱≈0.2565%/日 → 期望日利約 **$26**；仍遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.38×**。本族 1／24 過閘＋+0.0176pp 抬升，未達標。未 ENABLE。
