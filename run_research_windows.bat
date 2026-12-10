@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Jalankan setup_windows.bat terlebih dahulu.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
echo Run penuh memerlukan waktu lama (lihat README bagian Estimasi waktu).
python -m src.cli --preset research --out results\research_run && python -m src.tables --results results\research_run --out article_tables\research_run --decimal-comma
pause
