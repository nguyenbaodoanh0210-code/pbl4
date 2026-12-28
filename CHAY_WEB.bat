@echo off
chcp 65001 >nul
title Smart Outdoor Garden - Web Server
setlocal
cd /d "%~dp0"

:: Xoa bien DATABASE_URL cu (neu co) de luon doc dung tu api\.env
set "DATABASE_URL="

echo =====================================================================
echo       HE THONG GIAM SAT KHU VUON NGOAI TROI THONG MINH (PBL4)
echo =====================================================================
echo.

:: Tim dia chi IP mang LAN / Wi-Fi
for /f "tokens=4" %%a in ('route print ^| findstr 0.0.0.0 ^| findstr /v "On-link" 2^>nul') do (
    set LOCAL_IP=%%a
    goto :ip_found
)
:ip_found

echo [1] MAY NAY TRUY CAP TAI:
echo     - Trinh duyet: http://localhost:8000
echo.
echo [2] MAY KHAC / DIEN THOAI (CUNG WI-FI) TRUY CAP TAI:
if defined LOCAL_IP (
    echo     - Trinh duyet: http://%LOCAL_IP%:8000
) else (
    echo     - Trinh duyet: http://[DIA_CHI_IP_CUA_MAY]:8000
)
echo.
echo [3] TAI KHOAN DANG NHAP DEMO:
echo     - Email:    demo@smartgreenhouse.local
echo     - Mat khau: Demo@12345678
echo.
echo =====================================================================
echo MQTT receiver va bo kiem tra dung bom se chay cung Web Server.
echo Khong mo them app.mqtt_client/app.irrigation_worker rieng.
echo Kiem tra ket noi: http://localhost:8000/health?check_hardware=true
echo Dang khoi dong Web Server tren cong 8000 (0.0.0.0)...
echo Nhan Ctrl + C de dung server.
echo =====================================================================
echo.

cd api
if not exist ".\venv\Scripts\python.exe" (
    echo Chua co api\venv. Hay cai moi truong API theo README truoc.
    pause
    exit /b 1
)
set ENABLE_MQTT_WORKER=true
.\venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
pause
endlocal
