@echo off
echo ================================================================================
echo MARKET BASKET ANALYSIS - START SERVER AND TEST
echo ================================================================================
echo.
echo This will:
echo 1. Start the web server
echo 2. Wait for it to be ready
echo 3. Open the dashboard in your browser
echo.
echo Press Ctrl+C to stop the server when done
echo ================================================================================
echo.

echo Starting server...
start "Market Basket Analysis Server" cmd /k "python webapp\app.py"

echo Waiting for server to start...
timeout /t 5 /nobreak >nul

echo Opening dashboard in browser...
start http://localhost:5000

echo.
echo ================================================================================
echo Server is running!
echo ================================================================================
echo.
echo Dashboard: http://localhost:5000
echo Test page: http://localhost:5000/test-upload
echo Health check: http://localhost:5000/health
echo.
echo To stop the server: Close the server window or press Ctrl+C
echo ================================================================================
echo.
pause
