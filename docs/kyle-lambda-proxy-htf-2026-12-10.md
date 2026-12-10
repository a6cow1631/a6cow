# 百倍所需厚邊搜尋 — kyle-lambda-proxy-htf — 2026-12-10

整理時間：2026-12-11 00:20（香港時間 UTC+8）  
Tracker：**AC-275**（父 **AC-131**）  
誰做：本機工人 `bc-8a580b6b-53b2-53dd-a12b-15b7e3dd0509` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ absorption 雙閘**；**≠ amihud |r|/V**；**≠ VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`kyle-lambda-proxy-htf`** — λ=|ΔP|/|Σs|（IMPACT_WIN）高潮後淡化 → KyleFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：absorption-delta FAMILY_EXHAUSTED（0／24；可宣稱疊加維持 ortho≈0.239%/日；差約 2.56×）→ 本訂單流層。

---

## 一句

**族 `kyle-lambda-proxy-htf`（λ=|ΔP|/|Σs|≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → KyleFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；W=4；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 2／24（XAU H4 KyleFade＝KyleBoth 同構）。solo≈0.053%/日；|ρ|≤0.45 准入 2 後 session_order **跌至 ≈0.209%/日**（ortho base≈0.239%；抬升 **−0.030pp**）。距 0.61% 約 **2.93×**（稀釋後）／**2.56×**（維持 base）。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`PASS_BELOW_0P61`。※ 下一＝`vpin-toxicity-proxy-htf`（量桶知情毒性代理高潮後淡化；≠ Kyle |ΔP|/|Σs|；≠ amihud；≠ absorption／VDE／OFI）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 absorption-delta 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| **本輪** `kyle-lambda-proxy-htf` | **`PASS_BELOW_0P61`**（2／24；疊加負抬升） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`V=tick_volume`（resample 加總；FX 安全）；每 bar：

- `s = V · (2·CLV − 1)`
- **IMPACT_WIN=4**：`ΔP = close[i] − close[i−W]`；`Σs = sum(s[i−W+1 … i])`
- `λ = |ΔP| / max(|Σs|, ε)`（Kyle 衝擊係數代理）
- 高潮：`λ[j] ≥ CLIMAX_MULT · mean(λ[j−LOOK+1 … j])`（**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12**）
- 淡化：高潮後 **FADE_MAX** 內 `λ[i] ≤ FADE_FRAC · climax_λ`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化 bar 本身唔係新高潮
- 方向 `d = sign(ΔP)` 於高潮 bar（衝擊方向；≠ 單用 sign(s)）

| mode | 規則 |
|---|---|
| KyleWith | 延續衝擊方向（+d） |
| KyleFade | 淡化衝擊方向（−d） |
| KyleBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：absorption＝**同 bar** effort∧compress；VDE＝高潮在 **|s|**；amihud＝**無符號** |r|/V；本族＝高潮在 **λ=|ΔP|/|Σs|**；OFI＝失衡水平；CDD＝價 vs 累積 delta 路徑；SVP＝同號連跑長度。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 kyle-lambda** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **2** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2087%/日**（准入 2；抬升 **−0.0303pp**） |
| 最佳 solo 過閘代理 | **0.0534%/日**（XAU H4 KyleFade／Both） |
| **可宣稱主測（稀釋後）** | **0.2087%/日** |
| 相對 0.61%（稀釋後） | **差 ≈2.93×** |
| 維持 base 不強制稀釋 | ≈0.239%/日；差 ≈**2.56×** |
| 近失 | XAU H1 KyleWith（n_is=245；e_is≈−0.020；e_oos≈+0.152；is_ratio 崩） |

失敗標籤：`e_is_nonpos`×22；`e_oos_nonpos`×19；`is_ratio`×3。

### 過閘格

| cell | n_is | e_is | e_oos | proxy_oos | 註 |
|---|---:|---:|---:|---:|---|
| XAUUSD H4 KyleFade | 137 | +0.120 | +0.125 | 0.0534%/日 | IS-stable；|ρ|≈0.050 准入 |
| XAUUSD H4 KyleBoth | 137 | +0.120 | +0.125 | 0.0534%/日 | 與 Fade **同構**（Both→Fade） |

讀法：過閘僅黃金 H4 淡化；solo 日率遠低 0.61%；准入後稀釋 ortho session_order（負抬升）。**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／IMPACT_WIN 湊抬升。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **2／24 過閘但疊加未抬至 0.61%**（反稀釋）→ **`PASS_BELOW_0P61`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud。  
訂單流 Kyle λ 衝擊淡化有薄正邊但唔夠厚 → 換下一最短**訂單流族**非同構（VPIN 毒性代理；**唔**跳 Amihud 無符號 |r|/V 當本層替代）。

---

## 6）證據

- Repo：`research/evidence/thick_edge_kyle_lambda_proxy_htf_2026_12_10/`
- 模組：`lib/a6research/kyle_lambda_proxy_htf_v1.py`
- 策略：`lib/a6research/kyle_lambda_proxy_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_kyle_lambda_proxy_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 absorption：`research/evidence/thick_edge_absorption_delta_htf_2026_12_10/`
- 分支：`cursor/kyle-lambda-proxy-htf-0509` @ `C:\workspace\a6cow`
- 全文：`docs/kyle-lambda-proxy-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`vpin-toxicity-proxy-htf`** — 量桶知情交易毒性代理高潮後淡化／延續（**≠** Kyle |ΔP|/|Σs|；**≠** amihud 無符號 |r|/V；**≠** absorption 同 bar 雙閘；**≠** VDE |s| climax；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾訂單流族。

---

## 8）能力對齊一句

@$10k／稀釋後可宣稱≈0.209%/日 → 期望日利約 **$21**；維持 ortho base≈0.239%/日 → 約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.6–2.9×** 邊。本族 2／24 有過閘但無正抬疊。未 ENABLE。
