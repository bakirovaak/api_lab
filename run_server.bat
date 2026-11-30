@echo off
chcp 65001 >nul
call venv\Scripts\activate
echo Swagger (документация): http://127.0.0.1:8000/docs
uvicorn app.main:app --reload --port 8000
