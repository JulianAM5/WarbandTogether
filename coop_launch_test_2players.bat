@echo off
setlocal
cd /d "%~dp0"
python.exe -B "%~dp0tools\local_two_players.py" %*
if errorlevel 1 (
    echo.
    echo No se pudo iniciar la prueba. Revisa el mensaje anterior.
    pause
    exit /b 1
)
exit /b 0
