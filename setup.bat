@echo off
echo =========================================
echo Evo Teknoloji - Plaka Tanima Sistemi
echo Kurulum ve Calistirma
echo =========================================
echo.

cd /d "%~dp0"

echo [1/5] Python kontrol ediliyor...
python --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Python bulunamadi!
    echo Python 3.8 veya uzeri yuklemeniz gerekiyor.
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)
echo Python bulundu.
echo.

echo [2/5] Backend kutuphaneleri yukleniyor...
cd backend
if not exist venv (
    echo Sanal ortam olusturuluyor...
    python -m venv venv
)

echo Sanal ortam aktive ediliyor...
call venv\Scripts\activate.bat

echo Pip guncelleniyor...
python -m pip install --upgrade pip --quiet

echo Gerekli kutuphaneler yukleniyor (bu birkaç dakika surebilir)...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo HATA: Kutuphaneler yuklenemedi!
    pause
    exit /b 1
)
echo Backend kutuphaneleri yuklendi.
echo.

echo [3/5] ONNX modeli klasoru olusturuluyor...
if not exist models mkdir models
if not exist models\plate_detector.onnx (
    echo Uyari: ONNX model dosyasi bulunamadi.
    echo Sistem yedek tespit yontemini kullanacak.
    echo.
)
echo.

echo [4/5] Frontend hazirlanıyor...
cd ..\frontend

echo Node.js kontrol ediliyor...
node --version >nul 2>&1
if errorlevel 1 (
    echo HATA: Node.js bulunamadi!
    echo Node.js yuklemeniz gerekiyor.
    echo https://nodejs.org/
    pause
    exit /b 1
)

if not exist node_modules (
    echo Frontend kutuphaneleri yukleniyor...
    call yarn install
    if errorlevel 1 (
        echo HATA: Frontend kutuphaneleri yuklenemedi!
        pause
        exit /b 1
    )
)
echo Frontend hazir.
echo.

echo [5/5] Sistem baslatiliyor...
cd ..

echo Backend servisi baslatiliyor...
start "Backend Server" cmd /k "cd backend && venv\Scripts\activate && python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload"

timeout /t 3 /nobreak >nul

echo Frontend servisi baslatiliyor...
start "Frontend Server" cmd /k "cd frontend && yarn start"

echo.
echo =========================================
echo Sistem baslatildi!
echo =========================================
echo.
echo Backend: http://localhost:8001
echo Frontend: http://localhost:3000
echo.
echo Kameraya plaka gosterin, sistem otomatik taniyacak!
echo.
echo Sistemi kapatmak icin acilan komut satiri pencerelerini kapatın.
echo.
pause
