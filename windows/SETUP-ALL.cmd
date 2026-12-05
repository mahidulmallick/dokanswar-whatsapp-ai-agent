@echo off
cd /d "%~dp0"
set "LOG=%~dp0setup-log.txt"
set "RT=%USERPROFILE%\dokanswar-runtime"
set "PATH=%PATH%;C:\Program Files\nodejs;%APPDATA%\npm;%LOCALAPPDATA%\Microsoft\WinGet\Links;C:\Program Files (x86)\cloudflared;C:\Program Files\cloudflared"
echo ==== DokanSwar setup %date% %time% > "%LOG%"
echo DokanSwar setup is running (10-20 min). Click YES if Windows asks. Do not close this window.
echo [1/5] Node.js (any version, only used to download Node 24 for n8n) >> "%LOG%"
where npm >nul 2>&1 || winget install -e --id OpenJS.NodeJS.LTS --silent --accept-source-agreements --accept-package-agreements >> "%LOG%" 2>&1
if not exist "%RT%" mkdir "%RT%"
cd /d "%RT%"
if not exist package.json echo {"name":"dokanswar-runtime","private":true} > package.json
if not exist "%RT%\node_modules\node-win-x64\bin\node.exe" call npm install node-win-x64@24 --no-audit --no-fund >> "%LOG%" 2>&1
set "PATH=%RT%\node_modules\node-win-x64\bin;%RT%\node_modules\.bin;%PATH%"
node -v >> "%LOG%" 2>&1
echo [2/5] n8n >> "%LOG%"
call "%RT%\node_modules\.bin\n8n.cmd" --version >nul 2>&1 || (echo Installing n8n, 5-15 minutes... & call npm install n8n@2.49.9 --no-audit --no-fund >> "%LOG%" 2>&1)
call "%RT%\node_modules\.bin\n8n.cmd" --version >> "%LOG%" 2>&1 || (echo N8N_MISSING >> "%LOG%" & echo n8n install failed. See setup-log.txt & pause & exit /b 1)
cd /d "%~dp0"
echo [3/5] cloudflared >> "%LOG%"
where cloudflared >nul 2>&1 || (echo Installing cloudflared... & winget install -e --id Cloudflare.cloudflared --silent --accept-source-agreements --accept-package-agreements >> "%LOG%" 2>&1)
where cloudflared >> "%LOG%" 2>&1 || echo CLOUDFLARED_MISSING >> "%LOG%"
echo [4/5] import workflow >> "%LOG%"
if not exist "%~dp0imported.flag" (
  call n8n.cmd import:workflow --input="%~dp0..\workflows\dokanswar-whatsapp-ai-agent.json" >> "%LOG%" 2>&1 && call n8n.cmd publish:workflow --id=DokanSwarAgent01 >> "%LOG%" 2>&1 && echo ok > "%~dp0imported.flag"
)
echo [5/5] start >> "%LOG%"
start "DokanSwar n8n - keep open" cmd /k call "%~dp0START-n8n.cmd"
start "DokanSwar tunnel - keep open" /min cmd /c "cloudflared tunnel --url http://localhost:5678 > "%~dp0tunnel-log.txt" 2>&1"
echo Waiting for n8n to start...
timeout /t 60 /nobreak >nul
start "" http://localhost:5678
echo SETUP_DONE %time% >> "%LOG%"
echo Done. n8n opened in your browser.
timeout /t 15
