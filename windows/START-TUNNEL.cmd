@echo off
REM DokanSwar - free public HTTPS tunnel to your n8n (double-click, keep open)
where cloudflared >nul 2>nul || (echo Installing cloudflared... & winget install --id Cloudflare.cloudflared -e --accept-source-agreements --accept-package-agreements)
where cloudflared >nul 2>nul || (echo Install finished. Close this window and double-click this file again. & pause & exit /b 1)
echo.
echo Look below for a line with https://....trycloudflare.com and copy it.
echo Meta Callback URL = that address + /webhook/whatsapp
echo Keep this window open. The address changes every time you restart it.
echo.
cloudflared tunnel --url http://localhost:5678
pause
