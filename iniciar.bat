@echo off
echo ============================================================
echo   Dashboard Accidentes USA 2022
echo   Cerrando instancias anteriores...
echo ============================================================
taskkill /F /IM python.exe >nul 2>&1
timeout /t 1 >nul

echo   Iniciando servidor...
echo   Abre tu navegador en: http://127.0.0.1:8050
echo ============================================================
python app.py
pause
