@echo off
chcp 65001 >nul
python -m venv venv
call venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
echo.
echo Готово! Дальше: run_server.bat (сервер) или run_tests.bat (тесты)
pause
