@echo off
cd /d "%~dp0"
echo Restarting n8n...
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*dokanswar-runtime*' -and $_.CommandLine -like '*n8n*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" > "%~dp0restart-log.txt" 2>&1
timeout /t 5 /nobreak >nul
start "DokanSwar n8n - keep open" cmd /k call "%~dp0START-n8n.cmd"
timeout /t 45 /nobreak >nul
start "" http://localhost:5678/webhook/dokan-demo
echo RESTART_DONE %time% >> "%~dp0restart-log.txt"
