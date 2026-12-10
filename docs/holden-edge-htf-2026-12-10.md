# 百倍所需厚邊搜尋 — holden-edge-htf — 2026-12-10

整理時間：2026-12-11 00:52（香港時間 UTC+8）  
Tracker：**AC-284**（父 **AC-131**）  
誰做：本機工人 `bc-56e3e8d9-177d-56d8-828d-e61e93889542` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ Effective Tick 價位聚類**；**≠ Pastor–Stambaugh γ**；**≠ Amihud 無符號 |r|/V**；**≠ FHT 零報酬 z×σ**；**≠ Abdi–Ranaldo 中價相對高低**；**≠ Corwin–Schultz 兩 bar HL**；**≠ Roll 單一序列共變**；**≠ VPIN 量桶 τ**；**≠ Kyle |ΔP|/|Σs|**；**≠ absorption／VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`holden-edge-htf`** — Holden（2009）EDGE：兩矩 GMM 有效價差（Roll c²＋兩期報酬方差分解 c² 等權混合）高潮後淡化 → EdgeFade／With／Both；再測與 ortho＋AR 准入袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：effective-tick-htf FAMILY_EXHAUSTED（0／24；抬升 0）→ 可宣稱維持 ortho+AR ≈0.2565%/日 → 本微結構層。

---

## 一句

**族 `holden-edge-htf`（Holden 2009 EDGE：γ0／γ1／σ²₂ 兩矩 GMM；c²=0.5·(max(−γ1,0)+max((γ0−σ²₂)/2,0))；S=2√c²≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → EdgeFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；W=EDGE_WIN=24；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。可宣稱 session_order 維持上游 ≈0.2565%/日（ortho+AR base；本族抬升 0）。距 0.61% 約 **2.38×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`hasbrouck-gibbs-htf`（Hasbrouck Gibbs 貝葉斯有效價差；≠ EDGE 兩矩 GMM；≠ ET 價位聚類；≠ PS／Amihud／FHT／AR／CS／Roll／VPIN／Kyle）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ ET；≠ PS；≠ Amihud；≠ FHT；≠ AR；≠ CS；≠ Roll-only；≠ VPIN；≠ Kyle；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 effective-tick 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| abdi-ranaldo-spread-htf | **PASS_BELOW_0P61**（1／24；抬升 +0.0176pp → ≈0.2565%/日；**已納入 base**） |
| fht-zero-return-spread-htf | **FAMILY_EXHAUSTED**（0／24；抬升 0） |
| amihud-illiquidity-htf | **FAMILY_EXHAUSTED**（0／24；抬升 0） |
| pastor-stambaugh-liquidity-htf | **FAMILY_EXHAUSTED**（0／24；抬升 0） |
| effective-tick-htf | **FAMILY_EXHAUSTED**（0／24；抬升 0） |
| **本輪** `holden-edge-htf` | **`FAMILY_EXHAUSTED`**（0／24；抬升 0） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；每 bar：

- `r_t = Δclose_t`
- 窗 **EDGE_WIN=24**（≠ Roll COV_WIN=12；≠ ET 聚類用途）：
  - `γ0 = Var(r)`
  - `γ1 = Cov(r_t, r_{t−1})`
  - `σ²₂ = Var(r_t + r_{t−1}) / 2`（兩期報酬抵銷 bounce → 基本波動）
- 半價差平方：`c²_roll = max(−γ1, 0)`；`c²_var = max((γ0 − σ²₂)/2, 0)`
- **S = 2 · √(0.5 · (c²_roll + c²_var))**（Holden EDGE 兩矩 identity-weight GMM 代理；**≠** Roll-only `2√max(−γ1,0)`；**≠** ET 聚類 S）
- 高潮：`S[j] ≥ CLIMAX_MULT · mean(S[j−LOOK+1 … j])`（**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12**）
- 淡化：高潮後 **FADE_MAX** 內 `S[i] ≤ FADE_FRAC · climax_S`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化 bar 本身唔係新高潮
- 方向 `d = sign(Δclose)` 於高潮 bar

| mode | 規則 |
|---|---|
| EdgeWith | 延續 bounce 方向（+d） |
| EdgeFade | 淡化 bounce 方向（−d） |
| EdgeBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho+AR session_order daily R → 准入 London priority≈50。

與上游非同構：ET＝**價位聚類頻率**；PS＝**滯後交互斜率 γ**；Amihud＝**無符號 |r|/V**；FHT＝**零報酬 × σ**；AR＝**收盤相對高低中價**；CS＝**兩 bar HL**；Roll＝**僅 γ1**；VPIN＝**等量桶**；Kyle＝**|ΔP|/|Σs|**；本族＝**兩矩 GMM EDGE S**。

---

## 3）宣告

主成功口徑＝**ortho+AR base＋准入 holden-edge** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| ortho+AR base session_order OOS | **0.2565%/日**（n_base_sleeves=12） |
| 強制／准入後 session_order | **0.2565%/日**（准入 0；抬升 **0**） |
| 最佳 solo 過閘代理 | — |
| **可宣稱主測（本輪）** | **0.2565%/日** |
| 相對 0.61% | **差 ≈2.38×** |

失敗標籤：`n_is`×24；`e_oos_nonpos`×17；`e_is_nonpos`×16；`is_ratio`×5；`oos_keep`×4；`e_is_knife`×2。

### 過閘格

（無）

### 近失（唔過閘）

| cell | n_is | e_is | e_oos | 註 |
|---|---:|---:|---:|---|
| XAUUSD H1 EdgeFade／Both | 89 | +0.281 | +0.223 | **僅 n_is 牆**（差 11；is_ratio／oos_keep 過） |
| EURUSD H1 EdgeWith | 85 | +0.048 | +0.171 | n_is＋**is_ratio=0.278** |
| XAUUSD H4 EdgeWith | 37 | +0.099 | +0.517 | n_is＋is_ratio=0.192 |
| GBPUSD H1 EdgeFade／Both | 73 | −0.193 | +0.256 | n_is＋e_is 負 |
| 其餘 | ≤86 | 多負 | 多負 | 樣本牆／雙負 |

讀法：黃金 H1 Fade 邊號最近（e 雙正、比率過）但硬卡 **n_is=89&lt;100**；**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／EDGE_WIN／n_is 湊過閘。

`success_claim_3y_100x=false`。

對比上游：可宣稱維持 AR 准入後 ≈0.2565%/日；本族抬升 0。

---

## 5）判定

主測 **0／24 過閘**＋抬升 0 → **`FAMILY_EXHAUSTED`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／ET／PS／Amihud／FHT／AR／CS／Roll／VPIN／Kyle 微變。  
Holden EDGE 兩矩 GMM 高潮→淡化喺本宇宙樣本／閘下無穩定過閘線 → 換下一最短**微結構／訂單流**非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_holden_edge_htf_2026_12_10/`
- 模組：`lib/a6research/holden_edge_htf_v1.py`
- 策略：`lib/a6research/holden_edge_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_holden_edge_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 AR：`research/evidence/thick_edge_abdi_ranaldo_spread_htf_2026_12_10/`
- 上游 ET：`research/evidence/thick_edge_effective_tick_htf_2026_12_10/`
- 分支：`cursor/holden-edge-htf-9542` @ `C:\workspace\a6cow`
- 全文：`docs/holden-edge-htf-2026-12-10.md`（repo）
- 手交 ts_hk：`2026-12-11 00:51:36`

---

## 7）下一族

**`hasbrouck-gibbs-htf`** — Hasbrouck Gibbs：貝葉斯／潛在報價指示有效價差代理（**≠** Holden EDGE 兩矩 GMM；**≠** Effective Tick 價位聚類 F1–F8；**≠** PS γ；**≠** Amihud |r|/V；**≠** FHT z×σ；**≠** Abdi–Ranaldo 中價相對高低；**≠** Corwin–Schultz 兩 bar HL；**≠** Roll 單一序列共變；**≠** VPIN 量桶 τ；**≠** Kyle |ΔP|/|Σs|；**≠** absorption；**≠** VDE；**≠** OFI；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾微結構價差／流動性族。

---

## 8）能力對齊一句

@$10k／本輪可宣稱≈0.2565%/日 → 期望日利約 **$26**；仍遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.38×**。本族 0／24 耗盡、抬升 0，未達標。未 ENABLE。
