# Autonomy Watchdog — Task Scheduler 掛法

時間：2026-12-09（香港時間）  
紅線：**ENABLE=false** · **AllowSend=false** · **唔自動 ENABLE** · **唔真下單**

## 一句

用 Windows Task Scheduler 定時跑健康檢查／飄移／watchdog／日終報告；只監控、只 ALERT，唔開倉。

## 手動跑（先驗證）

```powershell
cd C:\workspace\a6cow
python lib\a6autonomy\scripts\run_autonomy_health_v1.py
python lib\a6autonomy\scripts\run_autonomy_drift_v1.py
python lib\a6autonomy\scripts\run_autonomy_watchdog_v1.py --alert
python lib\a6autonomy\scripts\run_autonomy_eod_v1.py --write-events
```

## 一鍵註冊

以目前登入用戶（Interactive）註冊：

```powershell
powershell -ExecutionPolicy Bypass -File C:\workspace\a6cow\lib\a6autonomy\scripts\install_task_scheduler.ps1
```

預覽（唔寫入）：

```powershell
powershell -ExecutionPolicy Bypass -File C:\workspace\a6cow\lib\a6autonomy\scripts\install_task_scheduler.ps1 -WhatIfOnly
```

解除：

```powershell
powershell -ExecutionPolicy Bypass -File C:\workspace\a6cow\lib\a6autonomy\scripts\install_task_scheduler.ps1 -Unregister
```

## 預設排程

| 任務名 | 腳本 | 頻率 |
|---|---|---|
| `A6AutonomyWatchdog` | `run_autonomy_watchdog_v1.py --alert` | 每 10 分鐘 |
| `A6AutonomyHealth` | `run_autonomy_health_v1.py` | 每 15 分鐘 |
| `A6AutonomyDrift` | `run_autonomy_drift_v1.py` | 每 30 分鐘 |
| `A6AutonomyEOD` | `run_autonomy_eod_v1.py --write-events` | 每日 23:55（本機鐘） |

## 手動 GUI 掛法（可選）

1. 開「工作排程器」→ 建立基本工作  
2. 觸發：依上表  
3. 動作：啟動程式  
   - 程式：`python`（或完整 `python.exe` 路徑）  
   - 引數：`C:\workspace\a6cow\lib\a6autonomy\scripts\run_autonomy_watchdog_v1.py --alert`  
   - 起始於：`C:\workspace\a6cow`  
4. 取消「只在插電時」限制（筆電）

## 明確唔做

- 唔重啟交易／唔 `ENABLE=true`
- 唔 `OrderSend`／唔改 EA 活線 knobs
- MT5 掛掉只寫 **ALERT**，等人手處理
