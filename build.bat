@echo off
setlocal enabledelayedexpansion

REM ======================================
REM AutoPapers build script
REM ======================================

REM Go to project root
cd /d %~dp0

echo === Creating virtual environment ===
if not exist .venv (
    py -m venv .venv
)

call .venv\Scripts\activate

echo === Upgrading pip ===
python -m pip install --upgrade pip

echo === Installing dependencies ===
pip install ^
    pyinstaller ^
    python-pptx ^
    xlrd

if errorlevel 1 (
    echo ERROR: pip install failed
    pause
    exit /b 1
)

echo === Cleaning old builds ===
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul
del /q *.spec 2>nul

echo === Building EXE ===
cd app

pyinstaller ^
    --onefile ^
    --windowed ^
    --name AutoPapers ^
    --icon assets\icon.ico ^
    --add-data "assets\icon.ico;assets" ^
    main.py

if errorlevel 1 (
    echo ERROR: Build failed
    pause
    exit /b 1
)

cd ..

echo.
echo === BUILD SUCCESS ===
echo EXE is located in:
echo %cd%\app\dist\AutoPapers.exe
echo.

pause
