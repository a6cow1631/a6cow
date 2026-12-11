@echo off
REM Local-return CTCRC queue entry (Windows). ENABLE=false. No OrderSend.
REM After agent worker start, this is the one command that should run.
SET WORKSPACE=C:\workspace\a6cow
cd /d "%WORKSPACE%"
SET PYTHONPATH=%WORKSPACE%\lib
SET A6COW_ENABLE=false
SET A6COW_ALLOW_SEND=false
echo [a6cow] local-return CTCRC queue — ENABLE=false; never relax gates
powershell -ExecutionPolicy Bypass -File "%WORKSPACE%\scripts\local_return_ctcrc_queue.ps1" %*
exit /b %ERRORLEVEL%
