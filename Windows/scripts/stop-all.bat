@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title Arret OPC UA Simulation

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║           SIMULATION OPC UA - ARRET DES SERVICES              ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

echo [INFO] Arret des services...
echo.

:: Fermer les fenêtres par titre
taskkill /FI "WINDOWTITLE eq Serveur OPC UA API*" /F >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Serveur OPC UA API arrete
) else (
    echo [INFO] Serveur OPC UA API non actif
)

taskkill /FI "WINDOWTITLE eq Historian API*" /F >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Historian API arrete
) else (
    echo [INFO] Historian API non actif
)

taskkill /FI "WINDOWTITLE eq CNC API*" /F >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] CNC API arrete
) else (
    echo [INFO] CNC API non actif
)

taskkill /FI "WINDOWTITLE eq PLC IIoT API*" /F >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] PLC ^& IIoT API arrete
) else (
    echo [INFO] PLC ^& IIoT API non actif
)

:: Libérer les ports si nécessaire
echo.
echo [INFO] Verification des ports...

for %%p in (8001 8002 8003 8004) do (
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%%p ^| findstr LISTENING 2^>nul') do (
        taskkill /PID %%a /F >nul 2>&1
        if !errorlevel! equ 0 (
            echo [OK] Processus sur port %%p arrete ^(PID: %%a^)
        )
    )
)

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║                    SERVICES ARRETES                           ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.
echo Tous les services ont ete arretes.
echo Pour redemarrer: Windows\scripts\start-all.bat
echo.

pause
