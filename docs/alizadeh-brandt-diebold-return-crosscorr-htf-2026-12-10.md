# 百倍所需厚邊搜尋 — alizadeh-brandt-diebold-return-crosscorr-htf — 2026-12-10

整理時間：2026-12-11 08:28（香港時間 UTC+8）  
Tracker：**AC-416**（父 **AC-131**；上游 MEIARC 0／24）  
誰做：本機工人 `bc-8f1dd7d8-d1dd-5668-af6b-74b7fd0dba4d` @ `C:\workspace\a6cow`  
性質：**厚邊能力探測** — ≠ 三年百倍已成、≠ ENABLE、≠ 放寬線閘  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ MEIARC／MEIRC**；**≠ ROSATARC／ROSATRC**；**≠ YZARC／YZRC**；**≠ GKARC／GKRC**；**≠ Parkinson／QRSRC**；**≠ RSRC（realized-spread）**；**≠ HERC／HEARC**；**≠ ETRC／ETARC**；**≠ ROLRC／ROLARC**；**≠ FHTRC／FHTARC**；**≠ ARRC／ARARC**；**≠ CSRC／CSARC**；**≠ PSRC／PSARC**；**≠ AMIHUDARC／AMIHUDRC**；**≠ ESRC／ESRSARC／ESRSRC**；**≠ EDGE／ET／Roll／Amihud／PS／CS／AR／FHT／HG climax**；**≠ HGRC／HGARC**；**≠ KLRC／KLARC**；**≠ LTS×{r,|r|}**；**≠ TSD／TSS／TSK**；**≠ paused／假槓桿**。Meilijson σ×{r,|r|} 已耗盡；RS／YZ／GK 格已耗盡；Parkinson 已跳過（≅QRSRC）。  
※ 族名鎖定 **`alizadeh-brandt-diebold-return-crosscorr-htf`** — Alizadeh–Brandt–Diebold（2002）**對數區間** `ln(H/L)` 作波動代理與有號 mid 回報 r 之 lag-1 中心化互相關。  
期望≠保證。

上游：meilijson-abs-return-crosscorr-htf FAMILY_EXHAUSTED（0／24；Meilijson σ×{r,|r|} 完）→ 可宣稱維持 PTISRC ≈0.2782%/日 → 本層。

---

## 一句

**族 `alizadeh-brandt-diebold-return-crosscorr-htf`（ABDRC：ABD log-range `ln(H/L)` × signed mid r）幾何驗出 ≅ Parkinson HL-vol（`ln(H/L)/√(4 ln 2)`；正尺度同構）且 ≅ QRSRC（`(H−L)/M`；FX-like corr≈1、Spearman=1；ρ 序列 corr≈1）。狀態＝`FAMILY_SKIPPED_ISOMORPHIC`。未開 24 格屏（跟 Parkinson≅QRSRC 先例）。可宣稱維持先前 PTISRC ≈0.2782%/日。距 0.61% ≈ **2.20×**。`success_claim_3y_100x=false`。ENABLE=false。※ 下一最短未暫停非同構＝`close-to-close-return-crosscorr-htf`（收盤對收盤波動 × r；≠ HL／log-range／Parkinson／QRSRC／Meilijson／RS／YZ／GK）。**

---

## 0）紅線自檢

R1–R13+ 全守（ENABLE=false；cost×1.5；oil_mass=0；唔放寬；唔重開 MEI／RS／YZ／GK／HGRC／HGARC／HERC／HEARC／ET／Roll／FHT／AR／CS／PS／Amihud／EDGE／GH／paused；≠ Parkinson≅QRSRC；≠ RSRC realized；≠ 假槓桿；本層因同構跳過而非開格）。

---

## 1）幾何同構（唔開屏）

| 對照 | 結果 |
|---|---|
| ABD vs Parkinson | `park = abd / √(4 ln 2)`；corr=1；ρ 差 max≈2e-16 → **正尺度同構** |
| ABD vs QRSRC（FX-like） | Pearson≈1；Spearman=1；ρ 序列 corr≈1 → **≅ QRSRC** |
| ABD vs QRSRC（wide-range） | Pearson≈1；Spearman=1 |
| 24 格屏 | **未跑**（同構跳過） |
| 本族袖疊加 | **無**（抬升 0） |
| 可宣稱主測 | **≈0.2782%/日**（維持 PTISRC） |
| 相對 0.61% | **差 ≈2.20×** |

讀法：ABD 對數區間即 Parkinson 之核；Parkinson 已 SKIP≅QRSRC；再開 ABD×r 只係重跑 QRSRC 族。

---

## 2）判定

**`FAMILY_SKIPPED_ISOMORPHIC`**。ABD log-range × r ≅ Parkinson ≅ QRSRC；唔開格。可宣稱維持 PTISRC ≈0.2782%/日（缺口 ≈2.20×）。下一最短未暫停非同構＝**`close-to-close-return-crosscorr-htf`**（close-to-close σ × r）。

---

## 3）證據

- `research/evidence/thick_edge_alizadeh_brandt_diebold_return_crosscorr_htf_2026_12_10/`
- geom probe sha256：`f786bd258f026dca76ada73ac18287d90d17a2493ca8261bfd03d1d0745fdf78`
- summary sha256：`d14676aee50619cc5879357931ee2d45c46f7eb2a35908eaa9127ac403573ebb`
- handoff sha256：`19013c7ea34c15bdc3bcee38517dac0a6babc77bd7c8cd1d93e98334d43e995c`
- scope sha256：`ce84c043267fa43282c9fda6ad3a0b8fb2f8f7dabee0979f62e498faecd46c81`
- 分支：`cursor/alizadeh-brandt-diebold-return-crosscorr-htf-ba4d`
- SKIP：`ALIZADEH_BRANDT_DIEBOLD_RETURN_CROSSCORR_SKIP`
- PR：https://github.com/a6cow1631/a6cow/pull/335（stack on #334）
- 手交 ts_hk：`2026-12-11 08:28:28`
