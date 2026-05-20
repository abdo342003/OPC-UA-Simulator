@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title Demarrage OPC UA Simulation

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║           SIMULATION OPC UA - DEMARRAGE DES SERVICES          ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

:: Définir le répertoire racine
set "ROOT_PATH=%~dp0..\.."
cd /d "%ROOT_PATH%"

:: Vérifier l'environnement virtuel
if not exist "%ROOT_PATH%\venv\Scripts\activate.bat" (
    echo [ERROR] Environnement virtuel non trouve!
    echo Executez d'abord: Windows\scripts\install.bat
    pause
    exit /b 1
)

:: Activer le venv
call "%ROOT_PATH%\venv\Scripts\activate.bat"

echo [INFO] Demarrage des services...
echo.

:: Démarrer le Serveur OPC UA API
echo [START] Serveur OPC UA API (port 8001)...
start "Serveur OPC UA API" cmd /k "cd /d "%ROOT_PATH%\Serveur OPC UA\web_app\backend" && python main.py"
timeout /t 3 /nobreak >nul

:: Démarrer l'Historian API
echo [START] Historian API (port 8002)...
start "Historian API" cmd /k "cd /d "%ROOT_PATH%\Controleur OPC UA\web_app_historian\backend" && python main.py"
timeout /t 1 /nobreak >nul

:: Démarrer la CNC API
echo [START] CNC API (port 8003)...
start "CNC API" cmd /k "cd /d "%ROOT_PATH%\Controleur OPC UA\web_app_cnc\backend" && python main.py"
timeout /t 1 /nobreak >nul

:: Démarrer le PLC & IIoT API
echo [START] PLC ^& IIoT API (port 8004)...
start "PLC IIoT API" cmd /k "cd /d "%ROOT_PATH%\Controleur OPC UA\web_app_plc_iiot\backend" && python main.py"

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                    SERVICES DEMARRES                          ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo URLs des APIs:
echo   - Serveur OPC UA: http://localhost:8001
echo   - Historian:      http://localhost:8002
echo   - CNC:            http://localhost:8003
echo   - PLC ^& IIoT:     http://localhost:8004
echo.
echo Dashboards Web (ouvrir dans le navigateur):
echo   - Serveur:   %ROOT_PATH%\Serveur OPC UA\web_app\frontend\index.html
echo   - Historian: %ROOT_PATH%\Controleur OPC UA\web_app_historian\frontend\index.html
echo   - CNC:       %ROOT_PATH%\Controleur OPC UA\web_app_cnc\frontend\index.html
echo   - PLC/IIoT:  %ROOT_PATH%\Controleur OPC UA\web_app_plc_iiot\frontend\index.html
echo.
echo Pour arreter les services: Windows\scripts\stop-all.bat
echo.

:: Demander si on ouvre les dashboards
set /p OPEN_DASH="Ouvrir les dashboards dans le navigateur? (O/N): "
if /i "%OPEN_DASH%"=="O" (
    start "" "%ROOT_PATH%\Serveur OPC UA\web_app\frontend\index.html"
    timeout /t 1 /nobreak >nul
    start "" "%ROOT_PATH%\Controleur OPC UA\web_app_historian\frontend\index.html"
    timeout /t 1 /nobreak >nul
    start "" "%ROOT_PATH%\Controleur OPC UA\web_app_cnc\frontend\index.html"
    timeout /t 1 /nobreak >nul
    start "" "%ROOT_PATH%\Controleur OPC UA\web_app_plc_iiot\frontend\index.html"
)

pause
