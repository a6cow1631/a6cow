# 打唔死小強 — pass-below-sleeve-reweight-survivability-htf — 2026-12-11

整理時間：2026-12-11 23:35（香港時間 UTC+8）  
對齊：AC-448；上游 OSSO cousin gate；PR 本拍  
**ENABLE=false**；oil_mass=0；cost×1.5；閘唔放寬；**≠ 新 σ**；**≠ ERS risk_fraction**；**≠ OSSO corr 閘**；禁假槓桿。

**族 `pass-below-sleeve-reweight-survivability-htf`（碼 SURV）幾何 `NOT_ISOMORPHIC`。本機密封 24 格真屏：`PASS_SURVIVAL_NO_CLAIMABLE_LIFT` **24／24** 存活過閘；HistPath 日率 proxy≈0.158%/日 ≪ claimable → **唔升級 claimable**。可宣稱維持 PTISRC ≈0.2782%/日。距 0.61% ≈ 2.20×。**

STATUS：`THICK_EDGE_SURVHTF_PASS_SURVIVAL_NO_CLAIMABLE_LIFT`  
Evidence：`research/evidence/thick_edge_pass_below_sleeve_reweight_survivability_htf_2026_12_11/`  
Run：`python lib/a6research/scripts/run_pass_below_sleeve_reweight_survivability_htf_v1.py`

---

## 一句人話

24 本（權重方案×回撤情景×袖子集）全過存活閘；Shock 下可降 max_mdd；**唔抬可宣稱日率**（HistPath proxy≈0.158%＜0.2782%）。

---

## 成績（嚴格閘）

| 項 | 值 |
|---|---|
| 過閘／已掃／宣告 | **24／24／24** |
| HistPath best day_rate_proxy | ≈0.1583%/日 |
| claimable | **維持 ≈0.2782%/日（唔升級）** |
| claimable_upgraded | false |
| screen_ran | true |
| ENABLE／AllowSend | false |

### 24 格軸

| 軸 | 值 |
|---|---|
| 權重方案 | NominalScale／RecoveryBias／ClaimableOnly |
| 回撤情景 | HistPath／Shock20／Shock30／Shock40 |
| 袖子集 | PtisrcOnly／PtisrcPlusHhsoBase（OSSO kept） |

註：HhsoBase≡PtisrcFade 路徑（同一入場＋TS=48）→ 雙袖唔帶來分散；誠實披露。

## 紅線

ENABLE=false；禁把存活權重「算高」日率；禁假槓桿；生產 MDD 8% 不改。

## 下一最短

1. 可宣稱仍 ≈0.2782%/日。  
2. 下一＝**DPS**（`drawdown-path-survivability-htf`）— 沉水時間／復原半衰期路徑指標。  
3. 禁 PAUSE／剛耗盡 CTC·OTC·CTO·MLPTIS 微變。
