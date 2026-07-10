@echo off
chcp 65001 >nul
title TieBanShenShu - WebUI

echo.
echo ================================================
echo    TieBanShenShu - WebUI
echo ================================================
echo.

set "PYTHON_PATH=C:\ProgramData\miniconda3\python.exe"
set "SCRIPT_DIR=%~dp0"
set "LIBS_DIR=%SCRIPT_DIR%libs"
set "WEBUI_FILE=%SCRIPT_DIR%webui.py"

if not exist "%PYTHON_PATH%" (
    echo [ERROR] Python interpreter not found: %PYTHON_PATH%
    echo.
    echo Please install Python 3.10+ or Miniconda and modify PYTHON_PATH in this script
    pause
    exit /b 1
)

echo [1/3] Checking and installing dependencies...
echo.

cd /d "%SCRIPT_DIR%"

if not exist "%LIBS_DIR%" (
    echo [WARN] libs directory not found, trying online pip install...
    "%PYTHON_PATH%" -m pip install -r requirements.txt
) else (
    echo [INFO] Installing from libs directory...
    "%PYTHON_PATH%" -m pip install --no-index --find-links="%LIBS_DIR%" -r requirements.txt
)

echo.
echo [2/3] Initializing system...
echo.

echo [3/3] Starting WebUI...
echo.
echo ================================================
echo    System starting, please wait...
echo    WebUI address: http://localhost:7860
echo    Press Ctrl+C to stop
echo ================================================
echo.

start "" "http://localhost:7860"
"%PYTHON_PATH%" "%WEBUI_FILE%"

pause