@echo off
chcp 65001 >nul
setlocal

REM === Smart Greenhouse one-click launcher ===
REM Double-click this file to start backend + frontend.

set "ROOT_DIR=%~dp0"
set "BACKEND_DIR=%ROOT_DIR%backend"
set "FRONTEND_DIR=%ROOT_DIR%frontend"
set "PYTHON_EXE=F:\anaconda1\python.exe"
set "BACKEND_PORT=8001"
set "FRONTEND_URL=http://localhost:3000"

echo [INFO] Project root: "%ROOT_DIR%"

if not exist "%PYTHON_EXE%" (
  echo [ERROR] Python not found: "%PYTHON_EXE%"
  echo [HINT] Please update PYTHON_EXE in this script.
  pause
  exit /b 1
)

if not exist "%BACKEND_DIR%\main.py" (
  echo [ERROR] Backend entry not found: "%BACKEND_DIR%\main.py"
  pause
  exit /b 1
)

if not exist "%FRONTEND_DIR%\package.json" (
  echo [ERROR] Frontend package.json not found: "%FRONTEND_DIR%\package.json"
  pause
  exit /b 1
)

echo [INFO] Starting backend on port %BACKEND_PORT%...
start "SmartGreenhouse-Backend" cmd /k ^
"cd /d ""%BACKEND_DIR%"" ^&^& set PYTHONPATH= ^&^& ""%PYTHON_EXE%"" -m uvicorn --app-dir ""%BACKEND_DIR%"" main:app --host 0.0.0.0 --port %BACKEND_PORT%"

echo [INFO] Starting frontend...
start "SmartGreenhouse-Frontend" cmd /k ^
"cd /d ""%FRONTEND_DIR%"" ^&^& npm run dev"

echo [INFO] Waiting 4 seconds, then opening browser...
timeout /t 4 /nobreak >nul
start "" "%FRONTEND_URL%"

echo [DONE] System startup command sent.
echo [TIP] Close the two terminal windows to stop services.
pause

