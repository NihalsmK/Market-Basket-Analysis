@echo off
echo ================================================================================
echo UPLOAD TROUBLESHOOTING
echo ================================================================================
echo.

echo [1/5] Checking if server is running...
python -c "import socket; s=socket.socket(); result=s.connect_ex(('localhost',5000)); s.close(); print('Server is RUNNING' if result==0 else 'Server is NOT running - Run START_AND_TEST.bat')"
echo.

echo [2/5] Checking files and directories...
python verify_webapp.py
echo.

echo [3/5] Checking sample data...
if exist "data\sample_transactions.csv" (
    echo [OK] Sample data found: data\sample_transactions.csv
) else (
    echo [X] Sample data not found
)
echo.

echo [4/5] Instructions...
echo.
echo If server is NOT running:
echo    Run: START_AND_TEST.bat
echo.
echo If server IS running but upload fails:
echo    1. Open: http://localhost:5000/test-upload
echo    2. Try uploading there (simpler interface)
echo    3. Check browser console (F12) for errors
echo    4. Check server terminal for errors
echo.

echo [5/5] Quick test (if server is running)...
python -c "import socket; s=socket.socket(); result=s.connect_ex(('localhost',5000)); s.close(); exit(0 if result==0 else 1)" 2>nul
if %errorlevel%==0 (
    echo Server is running - testing upload...
    python test_full_upload.py
) else (
    echo Server is not running - start it first with START_AND_TEST.bat
)

echo.
echo ================================================================================
echo.
pause
