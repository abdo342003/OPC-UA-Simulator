@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1
title Etat OPC UA Simulation

echo.
echo ╔═══════════════════════════════════════════════════════════════╗
echo ║           SIMULATION OPC UA - ETAT DES SERVICES               ║
echo ╚═══════════════════════════════════════════════════════════════╝
echo.

echo Verification des services...
echo.

:: Vérifier chaque port
set "ALL_OK=1"

:: Port 8001 - Serveur OPC UA
set "STATUS=ARRETE"
set "COLOR=4"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8001 ^| findstr LISTENING 2^>nul') do (
    set "STATUS=EN LIGNE (PID: %%a)"
    set "COLOR=2"
)
if "!STATUS!"=="ARRETE" set "ALL_OK=0"
echo   Serveur OPC UA API (8001): !STATUS!

:: Port 8002 - Historian
set "STATUS=ARRETE"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8002 ^| findstr LISTENING 2^>nul') do (
    set "STATUS=EN LIGNE (PID: %%a)"
)
if "!STATUS!"=="ARRETE" set "ALL_OK=0"
echo   Historian API (8002):      !STATUS!

:: Port 8003 - CNC
set "STATUS=ARRETE"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8003 ^| findstr LISTENING 2^>nul') do (
    set "STATUS=EN LIGNE (PID: %%a)"
)
if "!STATUS!"=="ARRETE" set "ALL_OK=0"
echo   CNC API (8003):            !STATUS!

:: Port 8004 - PLC & IIoT
set "STATUS=ARRETE"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8004 ^| findstr LISTENING 2^>nul') do (
    set "STATUS=EN LIGNE (PID: %%a)"
)
if "!STATUS!"=="ARRETE" set "ALL_OK=0"
echo   PLC ^& IIoT API (8004):     !STATUS!

:: Port 4840 - OPC UA Server
echo.
set "STATUS=INACTIF"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :4840 ^| findstr LISTENING 2^>nul') do (
    set "STATUS=ACTIF (PID: %%a)"
)
echo   OPC UA Server (4840):      !STATUS!

echo.
echo ═══════════════════════════════════════════════════════════════
echo.

if "%ALL_OK%"=="1" (
    echo Tous les services API sont operationnels.
) else (
    echo Certains services ne sont pas demarres.
    echo Executez: Windows\scripts\start-all.bat
)

echo.
pause
