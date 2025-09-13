@echo off
echo Driver Drowsiness Detection System
echo ==================================
echo.
echo Installing dependencies...
python -m pip install -r requirements.txt
echo.
echo Running quick test...
python test_system.py
echo.
echo Starting main application...
python main.py
pause
