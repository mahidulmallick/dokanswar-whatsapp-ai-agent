@echo off
cd /d "%~dp0"
set "LOG=%~dp0update-log.txt"
set "RT=%USERPROFILE%\dokanswar-runtime"
set "PATH=%RT%\node_modules\node-win-x64\bin;%RT%\node_modules\.bin;%PATH%"
echo ==== update-keep %date% %time% > "%LOG%"
echo Updating DokanSwar (keeps your profile, key and orders). About 1 minute...
for /f "tokens=5" %%p in ('netstat -ano ^| findstr ":5678" ^| findstr LISTENING') do taskkill /PID %%p /F /T >> "%LOG%" 2>&1
timeout /t 5 /nobreak >nul
call n8n.cmd export:workflow --id=DokanSwarAgent01 --output="%~dp0live-export.json" >> "%LOG%" 2>&1
node "%~dp0merge-update.js" "%~dp0live-export.json" "%~dp0..\workflows\dokanswar-whatsapp-ai-agent.json" "%~dp0live-merged.json" >> "%LOG%" 2>&1 || (echo MERGE_FAILED >> "%LOG%" & goto start)
call n8n.cmd import:workflow --input="%~dp0live-merged.json" >> "%LOG%" 2>&1
call n8n.cmd publish:workflow --id=DokanSwarAgent01 >> "%LOG%" 2>&1
:start
start "DokanSwar n8n - keep open" cmd /k call "%~dp0START-n8n.cmd"
timeout /t 50 /nobreak >nul
start "" http://localhost:5678/webhook/dokan-demo
echo UPDATE_DONE %time% >> "%LOG%"
