# 百倍所需厚邊搜尋 — absorption-delta-htf — 2026-12-10

整理時間：2026-12-11 00:10（香港時間 UTC+8）  
Tracker：**AC-274**（父 **AC-131**）  
誰做：本機工人 `bc-fa4be668-f01a-534e-9ef3-d570b5e2ab61` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ VDE climax-fade**；**≠ OFI／CDD／SVP／RVOL／body-gap VI**；**≠ amihud |r|/V**（本輪仍先榨訂單流族）。  
※ 族名鎖定 **`absorption-delta-htf`** — 同 bar 高 |signed-vol| 努力 ∧ 壓縮波幅（effort≠result）→ AbsorbFade／With／Both；再測與 ortho 袖疊 session_order 合成日率。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：volume-delta-exhaustion FAMILY_EXHAUSTED（0／24；可宣稱疊加維持 ortho≈0.239%/日；差約 2.56×）→ 本訂單流層。

---

## 一句

**族 `absorption-delta-htf`（同 bar |s|≥EFFORT_MULT·mean ∧ range≤RANGE_FRAC·mean → AbsorbFade／With／Both；H1 L=24／H4 L=12；E=1.75／R=0.60；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。近失＝XAGUSD H1 AbsorbWith（n_is=8；e_is≈+0.244；e_oos≈−1.176；oos_keep 崩）。主因＝n_is×24／e_is_nonpos×23／e_oos_nonpos×19（雙重閘同 bar 極稀）。ortho 疊加無新准入 → 可宣稱維持 ≈0.239%/日；距 0.61% 仍約 **2.56×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`kyle-lambda-proxy-htf`（|ΔP|/|Σs| 衝擊係數高潮後淡化；≠ 同 bar effort∧compress 雙閘；≠ amihud |r|/V；≠ VDE；仍訂單流族）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ VDE；≠ OFI／CDD／SVP；≠ RVOL；≠ body-gap；≠ amihud（本輪） | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 volume-delta-exhaustion 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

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
| **本輪** `absorption-delta-htf` | **`FAMILY_EXHAUSTED`**（0／24；無過閘線） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`V=tick_volume`（resample 加總；FX 安全）；每 bar：

- `s = V · (2·CLV − 1)`；`mag = |s|`；`rng = high − low`
- 努力高：`mag[i] ≥ EFFORT_MULT · mean(mag[i−LOOK+1 … i])`（**EFFORT_MULT=1.75**；LOOK H1=**24**／H4=**12**）
- 結果低：`rng[i] ≤ RANGE_FRAC · mean(rng[i−LOOK+1 … i])`（**RANGE_FRAC=0.60**）
- **吸收＝同 bar 雙閘同時成立**（effort≠result；非時序高潮→淡化）
- 方向 `d = sign(s)`

| mode | 規則 |
|---|---|
| AbsorbWith | 延續吸收 delta 方向（+d） |
| AbsorbFade | 淡化吸收 delta 方向（−d） |
| AbsorbBoth | Fade 優先 |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：VDE＝**時序** climax 後 fade；本族＝**同 bar** 高努力∧壓縮波幅；amihud＝**無符號** |r|/V；OFI＝失衡**水平**；CDD＝價 vs 累積 delta **路徑**；SVP＝同號 **連跑長度**。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 absorption-delta** session_order OOS 日率代理 ≥ 0.61%/日。  
目標對齊：@$10k 三年 → $20–30萬帶需約 0.61%/日；四→五→六位能力。

---

## 4）結果（cost×1.5）

| 項目 | 值 |
|---|---:|
| 宣告／已掃 | 24／24 |
| IS-stable 過閘 | **0** |
| ortho base session_order OOS | **0.2390%/日** |
| 強制／准入後 session_order | **0.2390%/日**（無新准入；抬升 **0pp**） |
| **可宣稱主測** | **0.2390%/日** |
| 相對 0.61% | **差 ≈2.56×** |
| 最佳 solo 過閘代理 | （無過閘） |
| 近失 | XAG H1 AbsorbWith n_is=8／e_is≈+0.244／e_oos≈−1.176 |

失敗標籤：`n_is`×24；`e_is_nonpos`×23；`e_oos_nonpos`×19；`is_ratio`×5；`oos_keep`×1。

### 近失格（唔過閘）

| cell | n_is | e_is | e_oos | 主敗因 |
|---|---:|---:|---:|---|
| XAGUSD H1 AbsorbWith | 8 | +0.244 | −1.176 | n_is 牆＋OOS 崩 |
| GBPUSD H1 AbsorbFade／Both | 4 | −0.099 | +1.770 | n_is 牆＋e_is≤0 |
| EURUSD H1 AbsorbWith | 6 | −0.240 | +1.760 | n_is 牆＋e_is≤0 |
| H4 多數格 | 0–1 | ≈0／負 | 0 | 雙重閘幾乎無觸發 |

讀法：EFFORT∧RANGE 同 bar 極稀（H1 n_is≤8；H4 近零）。**唔**事後改 EFFORT_MULT／RANGE_FRAC／LOOK 湊樣本。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **0／24 無過閘線** → **`FAMILY_EXHAUSTED`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud。  
訂單流同 bar 吸收雙閘樣本牆 → 換下一最短**訂單流族**非同構（Kyle λ 衝擊比；**唔**跳 Amihud 無符號 |r|/V 當本層替代）。

---

## 6）證據

- Repo：`research/evidence/thick_edge_absorption_delta_htf_2026_12_10/`
- 模組：`lib/a6research/absorption_delta_htf_v1.py`
- 策略：`lib/a6research/absorption_delta_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_absorption_delta_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 VDE：`research/evidence/thick_edge_volume_delta_exhaustion_htf_2026_12_10/`
- 分支：`cursor/absorption-delta-htf-ab61` @ `C:\workspace\a6cow`
- 全文：`docs/absorption-delta-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`kyle-lambda-proxy-htf`** — |ΔP|/|Σs| 衝擊係數高潮後淡化／延續（**≠** 同 bar effort∧compress 雙閘；**≠** amihud 無符號 |r|/V；**≠** VDE climax-fade；**≠** OFI 水平；**≠** CDD／SVP／RVOL／body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾訂單流族。

---

## 8）能力對齊一句

@$10k／ortho 可宣稱≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。本族 0／24 無抬疊。未 ENABLE。
