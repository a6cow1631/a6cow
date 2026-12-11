@echo off
REM Optional local autostart stub — user places a copy in shell:startup if desired.
REM Does NOT enable trading. ENABLE=false. No OrderSend.
REM Edit WORKSPACE to your machine path, then copy to Startup folder.
SET WORKSPACE=C:\workspace\a6cow
cd /d "%WORKSPACE%"
REM Uncomment when Cursor self-hosted CLI is on PATH:
REM agent worker start
echo [a6cow] autostart stub: start self-hosted worker manually or uncomment above.
echo [a6cow] Then: python lib\a6research\scripts\check_sealed_lfs_readiness_v1.py
pause
