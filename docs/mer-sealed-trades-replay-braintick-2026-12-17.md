# MER 密封 trades 重放／BrainTick 接線 — 2026-12-17

整理時間：2026-12-17 22:30（香港時間 UTC+8）  
**ENABLE=false**；AllowSend=false；禁假槓桿；可宣稱維持 **PTISRC ≈0.2782%/日**（本層唔抬 claimable）。

## 一句

MER v2 過咗 OPTIMIZE 之後，下一步唔係再搵新 HTF 邊，而係把每步 `DecisionRecord` 對住已密封 PTISRC trades 重放，hash 對得上，再寫入 BrainTick（只註記、唔改日率）。

## 做咗咩

| 項 | 內容 |
|---|---|
| 密封證據 | 已提交 `cand_ptisrc-*_trades.json`＋sha256；**唔使 bar** |
| 重放 | 每日一步 `regulate()` → `decision_id`；獨立再 hash／再跑，必須同一 id |
| 綁定 | `replay_id = sha256(當日密封 R + decision_id + 公平權重)`；改 R 或改輸出即斷 |
| BrainTick | overlay `mer.decision_id`／權重／budget mult；W33／PTISRC 日率唔郁 |
| 對照 | 鎖政策 `mer_cal_min0.55_rec0.4_fl0.55`；OPTIMIZE_EDGE 數字同 v2 密封一致 |
| hash 可攜 | 袖 `source` 改用 repo 相對路徑（舊 v2 head hash 含絕對路徑，換機就變） |

## 結果（雲端；密封 trades；無 bar）

| 過閘 | 日數 | 獨立重放 | 對照 | 抬 claimable |
|---|---|---|---|---|
| **MERSTR_REPLAY_PASS** | 160 | 160／160 hash 對上 | OPTIMIZE_EDGE；eqRatio≈1.164；ΔmaxMDD≈−0.137；fs≈0.054；fw=0 | **否**（維持 ≈0.2782%/日） |

## 紅線

| 紅線 | 守 |
|---|---|
| ENABLE／AllowSend | false（B5 硬閂） |
| budget mult | ≤1 |
| 假槓桿（全袖加總） | 禁；公平權重 |
| 鑄日率／抬 claimable | 禁；維持 ≈0.2782%/日 |
| 新 HTF 族／重開暫停族 | 唔做 |
| 本機 bar 屏 | 本步唔需要；其他 bar 屏仍 `BLOCKED_SELF_HOSTED` |

## 跑

```text
python -m unittest a6port.tests.test_mer_sealed_trades_replay
python lib/a6research/scripts/run_mer_sealed_trades_replay_v1.py
```

證據：`research/evidence/mer_sealed_trades_replay_2026_12_17/`  
實作：`lib/a6port/mer_sealed_trades_replay.py`
