@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Jalankan setup_windows.bat terlebih dahulu.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
if not exist data mkdir data
python -m src.wdi_fetch --start 2000 --end 2022 --out data\wdi_panel.csv && python -m src.real_cli --csv data\wdi_panel.csv --out results\real_wdi --cost-cols c3 --shift-time 2019
pause
