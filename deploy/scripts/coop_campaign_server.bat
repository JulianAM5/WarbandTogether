@echo off
setlocal
cd /d "%~dp0"
call coop_prepare_campaign.bat
if errorlevel 1 exit /b 1
echo Starting Coop Campaign Server (loopback enabled)...
mb_warband_wse2_dedicated_campaign.exe --config-path server_config.ini -r Configs\CampaignCoop.txt --module NativeCoop --load-game --save-no %COOP_SAVE_NO%
pause
