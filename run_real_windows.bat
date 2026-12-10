@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
  echo Penggunaan: run_real_windows.bat data\data_saya.csv [kolom_cost] [tahun_shift]
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
set COST=%~2
set SHIFT=%~3
set ARGS=
if not "%COST%"=="" set ARGS=%ARGS% --cost-cols %COST%
if not "%SHIFT%"=="" set ARGS=%ARGS% --shift-time %SHIFT%
python -m src.real_cli --csv "%~1" --out results\real %ARGS%
pause
