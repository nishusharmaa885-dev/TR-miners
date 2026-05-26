@echo off
echo ==========================================
echo Starting Trewards Background Server...
echo ==========================================
cd static
start http://127.0.0.1:8000
python web_app.py
pause
