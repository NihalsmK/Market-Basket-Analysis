# MANUAL DEPLOYMENT GUIDE - COMMAND LINE METHOD

## Overview
This guide shows you how to run the Market Basket Analysis system manually using command line - no web interface needed.

---

## STEP 1: PREPARE YOUR CSV FILE

Your CSV file must have these exact columns:
```
TransactionID,Item,Quantity,InvoiceDate,CancelledFlag
```

### Example CSV File (`my_transactions.csv`):
```csv
TransactionID,Item,Quantity,InvoiceDate,CancelledFlag
1,Bread,2,2026-01-01,False
1,Milk,1,2026-01-01,False
1,Eggs,3,2026-01-01,False
2,Bread,1,2026-01-02,False
2,Coffee,2,2026-01-02,False
3,Yogurt,1,2026-01-03,False
3,Tea,2,2026-01-03,False
4,Bread,1,2026-01-04,False
4,Eggs,2,2026-01-04,False
4,Yogurt,1,2026-01-04,False
```

**Column Requirements:**
- **TransactionID**: Unique identifier for each transaction (string or number)
- **Item**: Product name or SKU (string)
- **Quantity**: Number of items purchased (must be > 0)
- **InvoiceDate**: Date of transaction (any date format)
- **CancelledFlag**: True or False (boolean)

Save this file in your project folder.

---

## STEP 2: INSTALL REQUIRED LIBRARIES

Open command prompt/terminal in your project folder and run:

```bash
pip install pandas numpy mlxtend matplotlib seaborn networkx pyvis reportlab
```

**Or install all dependencies at once:**
```bash
pip install -r requirements.txt
```

---

## STEP 3: RUN THE ANALYSIS

### Basic Command (Simplest):
```bash
python deploy_pipeline.py --input my_transactions.csv --output-dir my_results
```

### With Custom Parameters:
```bash
python deploy_pipeline.py --input my_transactions.csv --output-dir my_results --support 0.02 --confidence 0.6 --lift 1.2 --avg-price 15.0
```

### Parameters Explained:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--input` | Path to your CSV file | Required | `sales_data.csv` |
| `--output-dir` | Folder where results will be saved | Required | `results` |
| `--support` | Minimum support threshold (0.01 = 1%) | 0.01 | `0.02` |
| `--confidence` | Minimum confidence threshold (0.5 = 50%) | 0.50 | `0.6` |
| `--lift` | Minimum lift threshold | 1.0 | `1.2` |
| `--avg-price` | Average item price for AOV calculation | 10.0 | `15.0` |

---

## STEP 4: CHECK YOUR RESULTS

After running, you'll find these files in your output folder (e.g., `my_results/`):

### 1. association_rules.csv
- **What it is**: Spreadsheet with all product associations
- **How to use**: Open in Excel or any spreadsheet software
- **Contains**: Antecedents, Consequents, Support, Confidence, Lift

### 2. product_network.png
- **What it is**: High-resolution image of product relationships
- **How to use**: Open with any image viewer
- **Quality**: 300 DPI (print quality)

### 3. product_network.html
- **What it is**: Interactive network visualization
- **How to use**: Double-click to open in web browser
- **Features**: Zoom, pan, hover for details

### 4. business_strategy_report.pdf
- **What it is**: Complete business recommendations report
- **How to use**: Open with PDF reader
- **Contains**: Executive summary, top rules, recommendations

### 5. pipeline_summary.json
- **What it is**: Analysis metadata and statistics
- **How to use**: Open with text editor or JSON viewer
- **Contains**: Execution details, parameters, results

### 6. pipeline_TIMESTAMP.log
- **What it is**: Detailed execution log
- **How to use**: Open with text editor
- **Contains**: Step-by-step processing information

---

## COMPLETE EXAMPLE

Let's say you have a file called `sales_data.csv` in your project folder:

```bash
# Step 1: Navigate to project folder
cd C:\Users\YourName\Documents\market-basket-analysis

# Step 2: Install dependencies (one time only)
pip install pandas numpy mlxtend matplotlib seaborn networkx pyvis reportlab

# Step 3: Run analysis
python deploy_pipeline.py --input sales_data.csv --output-dir results

# Step 4: Open results folder
explorer results
```

**You should see output like this:**
```
Loading data from sales_data.csv...
Loaded 1000 records
Cleaning data...
Cleaned data: 950 records remaining
Transforming to basket format...
Mining frequent itemsets...
Found 150 frequent itemsets
Generating association rules...
Generated 500 rules
Filtering rules...
Filtered to 25 high-quality rules
Creating visualizations...
Generating business report...
Analysis complete!
Results saved to: results/
```

---

## USING SAMPLE DATA (TEST RUN)

Your project already has sample data. Try this first to test:

```bash
python deploy_pipeline.py --input synthetic_transactions.csv --output-dir test_output
```

Or if you have a `data` folder:
```bash
python deploy_pipeline.py --input data\sample_transactions.csv --output-dir test_output
```

---

## ADVANCED USAGE

### Run with Higher Quality Threshold:
```bash
python deploy_pipeline.py --input sales_data.csv --output-dir results --support 0.05 --confidence 0.7 --lift 1.5
```
This will give you fewer but higher quality rules.

### Run with Lower Threshold (More Rules):
```bash
python deploy_pipeline.py --input sales_data.csv --output-dir results --support 0.005 --confidence 0.4 --lift 1.0
```
This will give you more rules but some may be less reliable.

### Specify Custom Average Price:
```bash
python deploy_pipeline.py --input sales_data.csv --output-dir results --avg-price 25.50
```
Use your actual average item price for accurate AOV calculations.

---

## TROUBLESHOOTING

### Error: "No such file or directory"
**Problem**: Python can't find your CSV file

**Solutions**:
1. Make sure your CSV file is in the project folder
2. Use the full path:
   ```bash
   python deploy_pipeline.py --input C:\Users\YourName\Desktop\data.csv --output-dir results
   ```
3. Check the file name spelling (case-sensitive on Linux/Mac)

### Error: "Module not found" or "No module named 'pandas'"
**Problem**: Required libraries not installed

**Solution**:
```bash
pip install pandas numpy mlxtend matplotlib seaborn networkx pyvis reportlab
```

Or:
```bash
pip install -r requirements.txt
```

### Error: "No module named 'rule_generation'"
**Problem**: You're not running the command from the project folder

**Solution**:
1. Navigate to the project folder first:
   ```bash
   cd path\to\your\project
   ```
2. Then run the command

### Error: "KeyError: 'TransactionID'" or similar
**Problem**: Your CSV is missing required columns

**Solution**:
- Make sure your CSV has all required columns: TransactionID, Item, Quantity, InvoiceDate, CancelledFlag
- Check column names match exactly (case-sensitive)

### Error: "No rules generated"
**Problem**: Support threshold too high or not enough data

**Solutions**:
1. Lower the support threshold:
   ```bash
   python deploy_pipeline.py --input data.csv --output-dir results --support 0.005
   ```
2. Make sure you have at least 100 transactions
3. Check that your data has repeated items across transactions

### Want to See What's Happening?
Check the log file in your output folder:
```
results/pipeline_20260222_143052.log
```

---

## BATCH PROCESSING MULTIPLE FILES

If you have multiple CSV files to process:

### Windows Batch Script:
Create a file called `process_all.bat`:
```batch
@echo off
python deploy_pipeline.py --input file1.csv --output-dir results1
python deploy_pipeline.py --input file2.csv --output-dir results2
python deploy_pipeline.py --input file3.csv --output-dir results3
echo All files processed!
pause
```

### Linux/Mac Shell Script:
Create a file called `process_all.sh`:
```bash
#!/bin/bash
python deploy_pipeline.py --input file1.csv --output-dir results1
python deploy_pipeline.py --input file2.csv --output-dir results2
python deploy_pipeline.py --input file3.csv --output-dir results3
echo "All files processed!"
```

Make it executable:
```bash
chmod +x process_all.sh
./process_all.sh
```

---

## SCHEDULED EXECUTION

### Windows Task Scheduler:
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (daily, weekly, etc.)
4. Action: Start a program
5. Program: `python`
6. Arguments: `deploy_pipeline.py --input data.csv --output-dir results`
7. Start in: `C:\path\to\your\project`

### Linux/Mac Cron Job:
```bash
# Edit crontab
crontab -e

# Add this line to run daily at 2 AM:
0 2 * * * cd /path/to/project && python deploy_pipeline.py --input data.csv --output-dir results
```

---

## QUICK REFERENCE CARD

### Minimum Command:
```bash
python deploy_pipeline.py --input YOUR_FILE.csv --output-dir OUTPUT_FOLDER
```

### Full Command with All Options:
```bash
python deploy_pipeline.py --input YOUR_FILE.csv --output-dir OUTPUT_FOLDER --support 0.02 --confidence 0.6 --lift 1.2 --avg-price 15.0
```

### Test with Sample Data:
```bash
python deploy_pipeline.py --input synthetic_transactions.csv --output-dir test_output
```

### Check Results:
```bash
# Windows
explorer OUTPUT_FOLDER

# Mac
open OUTPUT_FOLDER

# Linux
xdg-open OUTPUT_FOLDER
```

---

## OUTPUT FILES SUMMARY

| File | Size | Format | Purpose |
|------|------|--------|---------|
| association_rules.csv | ~1 KB | CSV | Import into Excel/databases |
| product_network.png | ~300 KB | PNG | Use in presentations |
| product_network.html | ~5 KB | HTML | Interactive exploration |
| business_strategy_report.pdf | ~10 KB | PDF | Share with stakeholders |
| pipeline_summary.json | ~1 KB | JSON | Automation/monitoring |
| pipeline_TIMESTAMP.log | ~3 KB | TXT | Debugging/auditing |

---

## PERFORMANCE EXPECTATIONS

| Dataset Size | Processing Time | Memory Usage |
|--------------|-----------------|--------------|
| < 1,000 transactions | < 1 second | < 100 MB |
| 1,000 - 10,000 | 1-10 seconds | 100-500 MB |
| 10,000 - 100,000 | 10-60 seconds | 500 MB - 2 GB |
| > 100,000 | 1-10 minutes | 2-8 GB |

---

## NEXT STEPS

1. ✅ Prepare your CSV file with transaction data
2. ✅ Install required libraries
3. ✅ Run the analysis command
4. ✅ Review the generated reports
5. ✅ Implement business recommendations
6. ✅ Schedule regular analyses
7. ✅ Monitor revenue impact

---

## SUPPORT

If you encounter issues:
1. Check the log file in your output folder
2. Review the troubleshooting section above
3. Verify your CSV file format
4. Ensure all dependencies are installed
5. Check that you're in the correct project folder

---

## EXAMPLE SESSION

Here's what a complete session looks like:

```bash
C:\Projects\market-basket-analysis> pip install -r requirements.txt
Collecting pandas...
Successfully installed pandas-1.5.3 numpy-1.24.2 mlxtend-0.21.0 ...

C:\Projects\market-basket-analysis> python deploy_pipeline.py --input sales_jan_2026.csv --output-dir january_results
Loading data from sales_jan_2026.csv...
Loaded 5000 records
Cleaning data...
Cleaned data: 4850 records remaining
Transforming to basket format...
Created 2000 baskets
Mining frequent itemsets with support=0.01...
Found 250 frequent itemsets
Generating association rules...
Generated 800 rules
Filtering rules (confidence>0.5, lift>1.0)...
Filtered to 45 high-quality rules
Creating network visualization...
Generating business report...
Exporting results...

Analysis complete!
Results saved to: january_results\

Files created:
  - association_rules.csv (2.5 KB)
  - product_network.png (425 KB)
  - product_network.html (8.2 KB)
  - business_strategy_report.pdf (15 KB)
  - pipeline_summary.json (1.1 KB)
  - pipeline_20260222_143052.log (4.5 KB)

C:\Projects\market-basket-analysis> explorer january_results
```

---

**That's it! You're ready to run Market Basket Analysis manually using the command line.**

**No web server, no complicated setup - just run the command and get your results!**
