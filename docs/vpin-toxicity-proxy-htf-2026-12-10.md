# 百倍所需厚邊搜尋 — vpin-toxicity-proxy-htf — 2026-12-10

整理時間：2026-12-11 00:20（香港時間 UTC+8）  
Tracker：**AC-276**（父 **AC-131**）  
誰做：本機工人 `bc-e74858e8-befd-54b3-a3d5-3580bca0099a` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ Kyle |ΔP|/|Σs|**；**≠ amihud |r|/V**；**≠ absorption／VDE／OFI／CDD／SVP／RVOL／body-gap／假槓桿**。  
※ 族名鎖定 **`vpin-toxicity-proxy-htf`** — 等量桶毒性 τ=|Σs|/ΣV 高潮後淡化 → VpinFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：kyle-lambda-proxy-htf PASS_BELOW（2／24；solo≈0.053%/日；准入後疊加≈0.209%；ortho base≈0.239%；負抬升）→ 本訂單流層。

---

## 一句

**族 `vpin-toxicity-proxy-htf`（等量桶 τ=|Σs|/ΣV≥CLIMAX_MULT·mean 後淡化 ≤FADE_FRAC → VpinFade／With／Both；H1 L=24／F=6；H4 L=12／F=3；B=5；C=2.0／F=0.45；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。ortho base session_order 維持 ≈0.239%/日；無准入疊加。距 0.61% 約 **2.56×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`roll-effective-spread-htf`（Roll 序列共變有效價差代理高潮後淡化；≠ VPIN 量桶 τ；≠ Kyle |ΔP|/|Σs|；≠ amihud；≠ OFI／absorption／VDE）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ Kyle；≠ absorption；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 kyle-lambda 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| **本輪** `vpin-toxicity-proxy-htf` | **`FAMILY_EXHAUSTED`**（0／24） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`V=tick_volume`（resample 加總；FX 安全）；每 bar：

- `s = V · (2·CLV − 1)`
- **BUCKET_BARS=5**：`V_bucket = median(V) · 5`；非重疊等量桶累積至 ΣV≥V_bucket 收桶
- 桶毒性：`τ = |Σs| / ΣV`（知情流量強度代理；**無** |ΔP|）
- 高潮：`τ[j] ≥ CLIMAX_MULT · mean(τ[j−LOOK+1 … j])`（桶索引；**CLIMAX_MULT=2.0**；LOOK H1=**24**／H4=**12** 桶）
- 淡化：高潮後 **FADE_MAX** 桶內 `τ[i] ≤ FADE_FRAC · climax_τ`（**FADE_FRAC=0.45**；FADE_MAX H1=**6**／H4=**3**）；淡化桶本身唔係新高潮
- 方向 `d = sign(Σs)` 於高潮桶（流量方向；≠ Kyle sign(ΔP)；≠ amihud 無符號）
- 入場：淡化桶最後一根 bar；每日最多一單

| mode | 規則 |
|---|---|
| VpinWith | 延續毒性流量方向（+d） |
| VpinFade | 淡化毒性流量方向（−d） |
| VpinBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：Kyle＝**λ=|ΔP|/|Σs|**；amihud＝**無符號** |r|/V；OFI＝**固定 bar 窗** |Σs|/ΣV 水平閘；absorption＝同 bar 雙閘；VDE＝高潮在 **|s|**；本族＝**等量桶** τ 高潮→淡化。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 vpin-toxicity** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2390%/日**（准入 0；抬升 **0.000pp**） |
| 最佳 solo 過閘代理 | **n/a**（無過閘） |
| **可宣稱主測** | **0.2390%/日**（維持 base） |
| 相對 0.61% | **差 ≈2.56×** |

失敗標籤：`e_is_nonpos`×18；`e_oos_nonpos`×19；`n_is`×12；`oos_keep`×6；`is_ratio`×5。

### 近失（唔過閘）

| cell | n_is | e_is | e_oos | 註 |
|---|---:|---:|---:|---|
| XAGUSD H1 VpinWith | 142 | +0.117 | −0.057 | OOS 崩／oos_keep |
| XAUUSD H1 VpinFade／Both | 141 | −0.011 | +0.098 | e_is 非正；is_ratio |
| XAUUSD H4 VpinWith | 45 | +0.439 | −0.312 | n_is 牆；OOS 崩 |

讀法：金屬 H1 有薄 IS 正邊但 OOS 唔穩；H4 普遍 n_is&lt;100。**唔**事後改 CLIMAX_MULT／FADE_FRAC／LOOK／BUCKET_BARS 湊過閘。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **0／24 過閘** → **`FAMILY_EXHAUSTED`**。  
可宣稱疊加維持 ortho≈0.239%/日；距 0.61% 約 2.56×。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud／kyle 微變。  
量桶 VPIN 毒性高潮→淡化喺本閘下無 IS-stable 線 → 換下一最短**訂單流／微結構**非同構層。

---

## 6）證據

- Repo：`research/evidence/thick_edge_vpin_toxicity_proxy_htf_2026_12_10/`
- 模組：`lib/a6research/vpin_toxicity_proxy_htf_v1.py`
- 策略：`lib/a6research/vpin_toxicity_proxy_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_vpin_toxicity_proxy_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 kyle：`research/evidence/thick_edge_kyle_lambda_proxy_htf_2026_12_10/`
- 分支：`cursor/vpin-toxicity-proxy-htf-099a` @ `C:\workspace\a6cow`
- 全文：`docs/vpin-toxicity-proxy-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`roll-effective-spread-htf`** — Roll（1984）序列共變有效價差代理高潮後淡化／延續（**≠** VPIN 量桶 τ；**≠** Kyle |ΔP|/|Σs|；**≠** amihud 無符號 |r|/V；**≠** absorption 同 bar 雙閘；**≠** VDE |s| climax；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾訂單流／微結構族。

---

## 8）能力對齊一句

@$10k／可宣稱≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。本族 0／24 無過閘可疊。未 ENABLE。
