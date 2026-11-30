@echo off
chcp 65001 >nul
call venv\Scripts\activate
python -m pytest
echo.
echo Отчёт сохранён: docs\report.html
start "" docs\report.html
pause
