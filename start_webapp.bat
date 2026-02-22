@echo off
REM Market Basket Analysis - Web Dashboard Startup Script (Windows)

echo ================================================================================
echo MARKET BASKET ANALYSIS - WEB DASHBOARD
echo ================================================================================
echo.
echo Starting the web application...
echo.
echo The dashboard will be available at: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ================================================================================
echo.

python webapp\app.py

pause
