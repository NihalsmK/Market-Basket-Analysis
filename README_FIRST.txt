================================================================================
FILE NOT UPLOADING? READ THIS!
================================================================================

THE PROBLEM:
The web server is not running.

THE SOLUTION:
Double-click this file: START_AND_TEST.bat

That's it! The server will start and your browser will open automatically.

================================================================================

STEP-BY-STEP:

1. Double-click: START_AND_TEST.bat
   (A terminal window will open - keep it open!)

2. Your browser will open automatically to: http://localhost:5000

3. Drag your CSV file onto the upload zone
   OR click the upload zone to browse for a file

4. Click "Run Analysis"

5. Wait 10-60 seconds for results

================================================================================

TESTING WITH SAMPLE DATA:

Want to test first? Use this file:
   data\sample_transactions.csv

Just drag it onto the upload zone!

================================================================================

IF IT STILL DOESN'T WORK:

1. Try the test page: http://localhost:5000/test-upload
   (Simpler interface)

2. Check browser console:
   - Press F12
   - Go to "Console" tab
   - Look for red errors

3. Check server terminal:
   - Look at the window that opened
   - Check for error messages

4. Run troubleshooting:
   - Double-click: TROUBLESHOOT.bat

================================================================================

ALTERNATIVE (COMMAND LINE):

If web interface doesn't work:
   python deploy_pipeline.py --input your_data.csv --output-dir results

================================================================================

YOUR CSV FILE MUST HAVE THESE COLUMNS:
- TransactionID
- Item
- Quantity
- InvoiceDate
- CancelledFlag

Example:
TransactionID,Item,Quantity,InvoiceDate,CancelledFlag
T001,Milk,2,2024-01-15,False
T001,Bread,1,2024-01-15,False

================================================================================

QUICK REFERENCE:

Start server:     START_AND_TEST.bat
Troubleshoot:     TROUBLESHOOT.bat
Dashboard:        http://localhost:5000
Test page:        http://localhost:5000/test-upload
Health check:     http://localhost:5000/health

================================================================================

THAT'S ALL YOU NEED TO KNOW!

Just run START_AND_TEST.bat and start uploading! 🚀

================================================================================
