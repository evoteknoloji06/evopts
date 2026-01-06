@echo off
echo =========================================
echo EVO TEKNOLOJI - PLAKA TANIMA SISTEMI
echo =========================================
echo.

cd /d "%~dp0"

echo [1/4] Python kontrol...
python --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Python bulunamadi!
    pause
    exit /b 1
)

echo [2/4] Backend baslatiliyor...
cd backend
if not exist venv (
    echo Sanal ortam olusturuluyor...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo Kutuphaneler yukleniyor...
pip install fastapi uvicorn python-dotenv opencv-python easyocr --quiet

if not exist plate_recognition.db (
    echo SQLite veritabani olusturuluyor...
)

echo Backend servisi baslatiliyor...
start "Backend" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload"

ping 127.0.0.1 -n 5 >nul

echo [3/4] Frontend baslatiliyor...
cd ..\frontend

if not exist node_modules (
    echo Frontend kutuphaneleri yukleniyor...
    call yarn install
)

echo Frontend servisi baslatiliyor...
start "Frontend" cmd /k "cd /d %~dp0frontend && yarn start"

echo.
echo [4/4] Sistem baslatildi!
echo =========================================
echo Backend: http://localhost:8001
echo Frontend: http://localhost:3000
echo =========================================
echo.
echo Tarayici otomatik acilacak...
echo.
ping 127.0.0.1 -n 8 >nul
start http://localhost:3000

echo Pencereyi kapatmayin!
pause
