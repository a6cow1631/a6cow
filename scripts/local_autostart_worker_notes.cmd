@echo off
REM Optional local autostart stub — user places a copy in shell:startup if desired.
REM Does NOT enable trading. ENABLE=false. No OrderSend.
REM Edit WORKSPACE to your machine path, then copy to Startup folder.
SET WORKSPACE=C:\workspace\a6cow
cd /d "%WORKSPACE%"
SET PYTHONPATH=%WORKSPACE%\lib
SET A6COW_ENABLE=false
SET A6COW_ALLOW_SEND=false
REM Uncomment when Cursor self-hosted CLI is on PATH:
REM agent worker start
echo [a6cow] autostart stub: start self-hosted worker manually or uncomment above.
echo [a6cow] Then run the sealed local-return queue (one command):
echo   powershell -ExecutionPolicy Bypass -File "%WORKSPACE%\scripts\local_return_ctcrc_queue.ps1"
REM Optional auto-chain after worker (still ENABLE=false; stops on gate fail):
REM powershell -ExecutionPolicy Bypass -File "%WORKSPACE%\scripts\local_return_ctcrc_queue.ps1"
pause
