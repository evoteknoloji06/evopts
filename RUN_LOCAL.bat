@echo off
REM Evo Teknoloji - Plaka Tanima Sistemi
REM Yerel Bilgisayarda Calistirma

echo =========================================
echo Evo Teknoloji - Plaka Tanima Sistemi
echo Yerel Calistirma
echo =========================================
echo.

cd /d "%~dp0"

REM Test kamera erisimi
echo [Test] Kamera erisimi kontrol ediliyor...
python test_camera.py

if errorlevel 1 (
    echo.
    echo HATA: Kamera erisilemedi!
    echo Lutfen kamera baglantinizi kontrol edin.
    pause
    exit /b 1
)

echo.
echo Kamera testi basarili!
echo Sistem baslatiliyor...
echo.

REM Backend baslat
start "Backend Server" cmd /k "cd backend && venv\Scripts\activate && python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload"

timeout /t 3 /nobreak >nul

REM Frontend baslat  
start "Frontend Server" cmd /k "cd frontend && yarn start"

echo.
echo =========================================
echo Sistem baslatildi!
echo =========================================
echo.
echo Backend: http://localhost:8001
echo Frontend: http://localhost:3000
echo.
echo Tarayiciniz otomatik olarak acilacak...
echo.
timeout /t 5 /nobreak >nul
start http://localhost:3000

echo Kameraya plaka gosterin!
echo.
pause
