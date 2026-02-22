@echo off
REM Windows Task Scheduler Script for Market Basket Analysis
REM This script can be scheduled to run automatically

echo ========================================
echo Market Basket Analysis - Scheduled Run
echo ========================================
echo.

REM Set paths
set SCRIPT_DIR=%~dp0
set INPUT_FILE=%SCRIPT_DIR%data\transactions.csv
set OUTPUT_DIR=%SCRIPT_DIR%output\%date:~-4,4%%date:~-10,2%%date:~-7,2%_%time:~0,2%%time:~3,2%%time:~6,2%
set OUTPUT_DIR=%OUTPUT_DIR: =0%

REM Create output directory
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

echo Input: %INPUT_FILE%
echo Output: %OUTPUT_DIR%
echo.

REM Run pipeline
python "%SCRIPT_DIR%deploy_pipeline.py" --input "%INPUT_FILE%" --output-dir "%OUTPUT_DIR%"

REM Check exit code
if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo Pipeline completed successfully!
    echo ========================================
) else (
    echo.
    echo ========================================
    echo Pipeline failed with error code %ERRORLEVEL%
    echo ========================================
)

REM Keep window open if run manually
if "%1"=="" pause
