@echo off
REM DokanSwar - start n8n (double-click). Uses private Node 24 in %USERPROFILE%\dokanswar-runtime
set "RT=%USERPROFILE%\dokanswar-runtime"
set "PATH=%RT%\node_modules\node-win-x64\bin;%RT%\node_modules\.bin;%PATH%"
if not exist "%RT%\node_modules\.bin\n8n.cmd" (echo n8n not installed. Run SETUP-ALL.cmd first. & pause & exit /b 1)
set N8N_PORT=5678
set N8N_PROXY_HOPS=1
set N8N_DIAGNOSTICS_ENABLED=false
set GENERIC_TIMEZONE=Asia/Dhaka
set N8N_INSECURE_DISABLE_WEBHOOK_IFRAME_SANDBOX=true
echo Starting n8n... open http://localhost:5678  (keep this window open)
call n8n.cmd start
pause
