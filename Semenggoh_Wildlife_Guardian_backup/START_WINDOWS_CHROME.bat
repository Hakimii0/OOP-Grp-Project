@echo off
setlocal
cd /d "%~dp0"
color 0A
echo SEMENGGOH WILDLIFE GUARDIAN - LOCAL PHONE QR DEMO
echo Not a real admission or payment system.
echo.
echo Chrome will open the first (home) page when installed.
echo Keep this window open. Connect PC + phone to same trusted Wi-Fi.
echo.
where py >nul 2>nul
if not errorlevel 1 (
  py -3 main.py
) else (
  python main.py
)
echo.
echo The server has stopped. Install requirements if needed:
echo   python -m pip install -r requirements.txt
pause
