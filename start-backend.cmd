@echo off
cd /d C:\Users\gao15\Documents\Codex\2026-06-06\files-mentioned-by-the-user-ai\backend
call .venv\Scripts\activate.bat
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
