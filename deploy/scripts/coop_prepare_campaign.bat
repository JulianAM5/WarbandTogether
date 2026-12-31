@echo off
if "%COOP_SAVE_NO%"=="" set COOP_SAVE_NO=0
set "WT_CAMPAIGN_PYTHON="
for /f "delims=" %%P in ('python.exe -I -c "import sys; print(sys.executable)"') do set "WT_CAMPAIGN_PYTHON=%%P"
if not defined WT_CAMPAIGN_PYTHON (
    echo Python 3.10 or later is required for campaign storage.
    exit /b 1
)
"%WT_CAMPAIGN_PYTHON%" -I -B "%~dp0coop_campaign_store.py" "%COOP_SAVE_NO%"
exit /b %errorlevel%
