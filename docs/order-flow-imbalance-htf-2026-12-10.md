# 百倍所需厚邊搜尋 — order-flow-imbalance-htf — 2026-12-10

整理時間：2026-12-10 23:59（香港時間 UTC+8）  
Tracker：**AC-272**（父 **AC-131**）  
誰做：本機工人 `bc-72339f1e-0103-581b-985c-bb67fa62f7bf` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；**AllowSend=false**；生產 8% 不改；oil_mass=0；cost×1.5；超短暫停；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；日曆／session-range／bar／開盤缺口／MP／BAR_OHLC／CALENDAR_OPEN_LIQ 暫停維持；唔重開單袖 PASS_BELOW 微變；**≠ relative-volume-thrust**；**≠ volume-imbalance body-gap**；**≠ signed-jump／jump-intensity／kurtosis／skew**；**≠ amihud**（本輪先榨訂單流族）。  
※ 族名鎖定 **`order-flow-imbalance-htf`** — CLV 簽名成交量訂單流失衡代理（OFI=Σs／ΣV；|OFI|≥0.40 → OfiWith／OfiFade／OfiBoth）；再測與 ortho 袖疊 session_order 合成日率；**≠** 相對量能突刺；**≠** 實體缺口 VI；**≠** 高階矩／跳躍；**≠** CROSS_RESIDUAL_ISO／paused；**≠** 假槓桿。  
期望≠保證。

能力對齊：四位→五位→六位；24h 專家；$10k→$20–30萬／VPS三年；未過閘唔報已成。

上游：relative-volume-thrust PASS_BELOW（solo≈0.048%/日；可宣稱疊加維持 ortho≈0.239%/日；差約 2.56×）→ 用戶優先本訂單流層。

---

## 一句

**族 `order-flow-imbalance-htf`（單簿 rolling CLV 簽名量 OFI＝Σs／ΣV；s＝V·(2·CLV−1)；|OFI|≥0.40 → OfiWith／OfiFade／OfiBoth；H1 L=48／H4 L=24；4 符號 ×2 TF ×3 mode＝24 格；cost×1.5；oil_mass=0）IS-stable 過閘 0／24。近失＝XAUUSD H4 OfiWith／OfiBoth（n_is=8；e_is≈+0.750；e_oos=0；樣本牆）。主因＝n_is×24／e_is_nonpos×21／e_oos_nonpos×23（長窗 |OFI|≥0.40 極稀）。ortho 疊加無新准入 → 可宣稱維持 ≈0.239%/日；距 0.61% 仍約 **2.56×**。`success_claim_3y_100x=false`。ENABLE=false。狀態＝`FAMILY_EXHAUSTED`。※ 下一＝`cum-delta-divergence-htf`（價 vs 累積簽名量背離；≠ OFI 水平極值；≠ RVOL；≠ body-gap VI；≠ amihud；先榨訂單流族）。**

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
| R13+ | **HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；≠ RVOL；≠ volume-imbalance body-gap；≠ amihud（本輪） | **守** |
| 能力 | 四位→五位→六位；$10k→$20–30萬 | **對齊**（未達標） |

---

## 1）已耗盡／暫停（本輪唔重開）

上游至 relative-volume-thrust 全表維持；**HIGHER_MOMENT_JUMP_PAUSE**；**CROSS_RESIDUAL_ISO_PAUSE**；**MEANREV_STAT_PAUSE**；paused 族唔重開。

| 族／實驗 | 狀態 |
|---|---|
| cross-* residual iso 族 | **PAUSE** |
| MEANREV_STAT（ADF／Hurst／VR／KPSS／HL） | **PAUSE** |
| 高階矩／跳躍微變 | **PAUSE**（`HIGHER_MOMENT_JUMP_PAUSE`） |
| orthogonal-edge-sleeve-htf | **PASS_BELOW_0P61**（≈0.239%/日） |
| relative-volume-thrust-htf | **PASS_BELOW_0P61**（過閘 2／24；疊加負抬升；可宣稱維持 0.239%/日） |
| volume-imbalance-htf（body-gap） | **PASS_BELOW_0P61**（≠ 本族） |
| **本輪** `order-flow-imbalance-htf` | **`FAMILY_EXHAUSTED`**（0／24；無過閘線） |

---

## 2）機制（跑前鎖）

單簿 M5→H1／H4；`V=tick_volume`（resample 加總；FX 安全）；每 bar 簽名量：

- `range=high−low`；若 range≤0 → `s=0`
- 否則 `s = V · (2·(close−low)/range − 1)` ∈ [−V, +V]（CLV 訂單流代理）
- `OFI[i] = Σ s[i−LOOK+1 … i] / Σ V[i−LOOK+1 … i]` ∈ [−1, +1]
- `|OFI| ≥ OFI_HI`（**0.40**）觸發；方向 `d=sign(OFI)`

| mode | 規則 |
|---|---|
| OfiWith | 延續失衡方向（+d） |
| OfiFade | 淡化失衡方向（−d） |
| OfiBoth | With 優先，否則 Fade |

符號：EURUSD／GBPUSD／XAUUSD／XAGUSD（oil_mass=0）。  
閘：`n_is≥100 ∧ e_is≥0.03 ∧ is_ratio≥0.60 ∧ oos_keep≥0.50`。  
疊加：過閘格若 |ρ|≤0.45 對 ortho session_order daily R → 准入 London priority≈50。

與上游非同構：RVOL＝**無符號**量能強度；volume-imbalance＝**實體缺口**幾何（唔用簽名量）；本族＝**有符號 CLV·V 失衡比**。

---

## 3）宣告

主成功口徑＝**ortho base＋准入 OFI** session_order OOS 日率代理 ≥ 0.61%/日。  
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
| 近失 | XAU H4 OfiWith n_is=8／e_is≈+0.75／e_oos=0 |

失敗標籤：`n_is`×24；`e_is_nonpos`×21；`e_oos_nonpos`×23；`oos_keep`×3；`is_ratio`×1。

### 近失格（唔過閘）

| cell | n_is | e_is | e_oos | 主敗因 |
|---|---:|---:|---:|---|
| XAUUSD H4 OfiWith | 8 | +0.750 | 0 | n_is 牆＋OOS 空 |
| XAUUSD H4 OfiBoth | 8 | +0.750 | 0 | 同上（Both≡With） |
| XAUUSD H4 OfiFade | 8 | +0.078 | 0 | n_is 牆＋OOS 空 |

讀法：H1 幾乎 0 觸發（L=48 下 |OFI|≥0.40 極稀）；H4 金屬偶有正 e_is 但仍遠低 n_is≥100。**唔**事後改 OFI_HI／LOOK 湊樣本。

`success_claim_3y_100x=false`。

---

## 5）判定

主測 **0／24 無過閘線** → **`FAMILY_EXHAUSTED`**。  
唔加假槓桿／放寬／重開 paused／iso／高階矩／跳躍／amihud。  
訂單流水平極值層樣本牆 → 換下一最短**訂單流族**非同構（累積 delta 背離；**唔**跳 Amihud）。

---

## 6）證據

- Repo：`research/evidence/thick_edge_order_flow_imbalance_htf_2026_12_10/`
- 模組：`lib/a6research/order_flow_imbalance_htf_v1.py`
- 策略：`lib/a6research/order_flow_imbalance_htf_strats_v1.py`
- Runner：`lib/a6research/scripts/run_order_flow_imbalance_htf_v1.py`
- 上游 ortho：`research/evidence/thick_edge_orthogonal_edge_sleeve_htf_2026_12_10/`
- 上游 RVOL：`research/evidence/thick_edge_relative_volume_thrust_htf_2026_12_10/`
- 分支：`cursor/order-flow-imbalance-htf-f7bf` @ `C:\workspace\a6cow`
- 全文：`docs/order-flow-imbalance-htf-2026-12-10.md`（repo）

---

## 7）下一族

**`cum-delta-divergence-htf`** — 價格創新高／低 vs 累積 CLV 簽名量未同步（背離後淡化／延續）（**≠** OFI 水平極值本身；**≠** relative-volume RVOL；**≠** volume-imbalance body-gap；**≠** jump／skew／kurtosis；**≠** ADF／Hurst／VR／KPSS；**≠** cross-residual iso；**≠** paused；**≠** amihud；**≠** 假槓桿；**≠** 放寬閘）。ENABLE=false；唔問用戶；先榨乾訂單流族。

---

## 8）能力對齊一句

@$10k／ortho 可宣稱≈0.239%/日 → 期望日利約 **$24**；三年複利遠低 $20–30萬目標帶；要 0.61%/日仍差約 **2.56×** 邊。本族 0／24 無抬疊。未 ENABLE。
