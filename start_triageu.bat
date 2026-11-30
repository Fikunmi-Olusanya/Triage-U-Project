@echo off
echo ======================================================================
echo   TriageU - University IT Help Desk AI Triage Prototype (SEG 4105)
echo ======================================================================
echo Installing/verifying required Python packages...
python -m pip install -r requirements.txt --quiet
echo.
echo Starting TriageU Web Application at http://127.0.0.1:5000 ...
start http://127.0.0.1:5000
python app.py
pause
