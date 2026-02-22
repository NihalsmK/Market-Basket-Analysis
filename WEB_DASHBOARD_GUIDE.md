# Market Basket Analysis - Web Dashboard Guide

## Overview

The web dashboard provides an intuitive, browser-based interface for running market basket analysis. No command-line experience needed!

## Features

### 1. Interactive Dashboard
- Real-time statistics display
- Analysis history tracking
- Drag & drop file upload
- Parameter configuration

### 2. Visual Analytics
- Interactive product network graphs
- Association rules table with sorting
- Color-coded lift indicators
- Responsive design for all devices

### 3. Multiple Export Formats
- CSV: Association rules data
- PDF: Business strategy report
- PNG: Network visualization image
- HTML: Interactive network graph
- JSON: Complete analysis summary

### 4. History Management
- All analyses saved with timestamps
- Quick access to previous results
- Compare different parameter settings
- Organized file structure

## Getting Started

### Step 1: Install Dependencies

If you haven't already:

```bash
pip install -r requirements.txt
```

This installs Flask and all required libraries.

### Step 2: Launch the Dashboard

**Windows:**
```bash
start_webapp.bat
```

**Linux/Mac:**
```bash
chmod +x start_webapp.sh
./start_webapp.sh
```

**Or directly with Python:**
```bash
python webapp/app.py
```

### Step 3: Access the Dashboard

Open your web browser and navigate to:
```
http://localhost:5000
```

You should see the Market Basket Analysis Dashboard!

## Using the Dashboard

### Upload and Analyze Data

1. **Prepare Your CSV File**
   
   Your file must have these columns:
   - `TransactionID`: Unique identifier for each transaction
   - `Item`: Product name
   - `Quantity`: Number of items (must be > 0)
   - `InvoiceDate`: Date of transaction
   - `CancelledFlag`: Boolean (True/False)

   Example:
   ```csv
   TransactionID,Item,Quantity,InvoiceDate,CancelledFlag
   T001,Milk,2,2024-01-15,False
   T001,Bread,1,2024-01-15,False
   T002,Eggs,3,2024-01-15,False
   ```

2. **Upload Your File**
   
   Two ways to upload:
   - **Drag & Drop**: Drag your CSV file onto the upload zone
   - **Click to Browse**: Click the upload zone to select a file

3. **Configure Parameters**
   
   Adjust analysis settings:
   
   - **Minimum Support** (default: 0.01)
     - How frequently items must appear together
     - Lower = more rules, higher = fewer but stronger rules
     - Range: 0.001 to 1.0
   
   - **Minimum Confidence** (default: 0.6)
     - How reliable the association must be
     - 0.6 = 60% confidence
     - Range: 0 to 1.0
   
   - **Minimum Lift** (default: 1.2)
     - How much more likely items are bought together
     - > 1.0 = positive association
     - Higher = stronger relationship
   
   - **Average Item Price** (default: $15.00)
     - Used for AOV (Average Order Value) calculations
     - Helps estimate revenue impact

4. **Run Analysis**
   
   Click the "Run Analysis" button. The system will:
   - Upload your file
   - Clean and validate data
   - Run FP-Growth algorithm
   - Generate association rules
   - Create visualizations
   - Generate business report

   This typically takes 5-30 seconds depending on data size.

5. **View Results**
   
   Once complete, you'll see:
   - Success message with summary
   - Link to view detailed results
   - Updated statistics on dashboard

### Viewing Analysis Results

Click "View" on any analysis to see:

#### 1. Key Metrics
- Total transactions analyzed
- Unique products found
- Total rules generated
- High-quality rules (after filtering)

#### 2. Association Rules Table
Interactive table showing:
- Antecedents (if items)
- Consequents (then items)
- Support (frequency)
- Confidence (reliability)
- Lift (strength)
- Color-coded lift badges:
  - Green: High lift (≥ 2.0)
  - Orange: Medium lift (1.5-2.0)
  - Gray: Low lift (< 1.5)

#### 3. Product Network Visualization
Interactive graph showing:
- Products as nodes (size = frequency)
- Relationships as edges (thickness = strength)
- Hover for details
- Zoom and pan to explore

#### 4. Download Options
Export results in multiple formats:
- **CSV**: Import into Excel or other tools
- **PDF**: Share with stakeholders
- **PNG**: Include in presentations
- **HTML**: Interactive network for web
- **JSON**: Integrate with other systems

### Dashboard Statistics

The main dashboard shows:
- **Total Analyses**: Number of analyses run
- **Association Rules Found**: Total rules across all analyses
- **Transactions Analyzed**: Total transactions processed

These update automatically after each analysis.

### Analysis History

View all previous analyses:
- Sorted by date (newest first)
- Shows filename, date, time
- Displays rule count and transaction count
- Click "View" to see full results

## Understanding the Results

### Association Rules

Each rule shows: **If [Antecedents] → Then [Consequents]**

Example: **Eggs + Yogurt → Milk**

Metrics:
- **Support**: 0.05 = 5% of transactions contain all items
- **Confidence**: 0.75 = 75% of transactions with Eggs+Yogurt also have Milk
- **Lift**: 2.5 = Milk is 2.5x more likely when Eggs+Yogurt are present

### Business Insights

The PDF report includes:
- Executive summary
- Top product associations
- Bundling recommendations
- Cross-selling opportunities
- Store layout suggestions
- Promotional strategies

### Network Visualization

The graph shows:
- **Node size**: Product frequency (bigger = more popular)
- **Edge thickness**: Association strength (thicker = stronger)
- **Colors**: Different product categories or clusters

## Advanced Usage

### Custom Parameters

Experiment with different settings:

**For More Rules:**
- Lower support (e.g., 0.005)
- Lower confidence (e.g., 0.5)
- Lower lift (e.g., 1.0)

**For Stronger Rules:**
- Higher support (e.g., 0.02)
- Higher confidence (e.g., 0.7)
- Higher lift (e.g., 1.5)

### Comparing Analyses

Run multiple analyses with different parameters:
1. Upload same file with different settings
2. Compare rule counts and quality
3. Find optimal balance for your business

### Batch Processing

For multiple files:
1. Upload and analyze first file
2. Wait for completion
3. Upload next file
4. All results saved separately

## File Organization

Results are stored in:
```
webapp/results/
└── YYYYMMDD_HHMMSS/
    ├── association_rules.csv
    ├── product_network.png
    ├── product_network.html
    ├── business_strategy_report.pdf
    ├── pipeline_summary.json
    ├── metadata.json
    └── pipeline_YYYYMMDD_HHMMSS.log
```

Each analysis gets a unique timestamp folder.

## Troubleshooting

### Dashboard Won't Start

**Error: Port 5000 already in use**

Solution: Change port in `webapp/app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

Then access at: http://localhost:8080

**Error: Flask not installed**

Solution:
```bash
pip install Flask Werkzeug
```

### Upload Fails

**Error: File too large**

Solution: Files must be < 16MB. For larger files:
1. Split into smaller batches
2. Or increase limit in `webapp/app.py`:
```python
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
```

**Error: Invalid file format**

Solution: Ensure CSV has required columns:
- TransactionID
- Item
- Quantity
- InvoiceDate
- CancelledFlag

### Analysis Fails

**Error: No frequent itemsets found**

Solution: Lower the support threshold (try 0.005 or 0.001)

**Error: No rules meet filtering criteria**

Solution: 
- Lower confidence threshold (try 0.5)
- Lower lift threshold (try 1.0)
- Check data quality (enough transactions?)

### Results Not Displaying

**Network visualization not loading**

Solution:
- Check browser console for errors
- Try downloading HTML file separately
- Ensure JavaScript is enabled

**Rules table empty**

Solution:
- Check if analysis completed successfully
- View log file in results directory
- Verify CSV file format

## Performance Tips

### For Large Datasets

1. **Start with higher support** (0.02-0.05)
   - Reduces computation time
   - Focuses on frequent patterns

2. **Use command-line for very large files**
   ```bash
   python deploy_pipeline.py --input large_file.csv --output-dir results
   ```

3. **Monitor memory usage**
   - Close other applications
   - Process in batches if needed

### For Better Results

1. **Clean your data first**
   - Remove cancelled transactions
   - Fix product name inconsistencies
   - Ensure valid quantities

2. **Experiment with parameters**
   - Try different support levels
   - Adjust confidence based on business needs
   - Use lift to filter meaningful associations

3. **Focus on actionable insights**
   - Look for high-lift rules
   - Prioritize frequent patterns
   - Consider business context

## Security Considerations

### For Production Use

1. **Change the secret key** in `webapp/app.py`:
```python
app.config['SECRET_KEY'] = 'your-secure-random-key-here'
```

2. **Disable debug mode**:
```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

3. **Use a production server**:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 webapp.app:app
```

4. **Add authentication**:
- Implement user login
- Restrict file access
- Add rate limiting

5. **Use HTTPS**:
- Set up SSL certificate
- Configure reverse proxy (nginx)
- Enforce secure connections

### Data Privacy

- Uploaded files are stored locally
- Results are not shared externally
- Delete old analyses to free space
- Consider data retention policies

## API Reference

For programmatic access:

### GET /
Main dashboard page

### POST /upload
Upload and analyze CSV file

**Form Data:**
- `file`: CSV file
- `support`: Minimum support (float)
- `confidence`: Minimum confidence (float)
- `lift`: Minimum lift (float)
- `avg_price`: Average item price (float)

**Response:**
```json
{
  "analysis_id": "20240115_143022",
  "filename": "transactions.csv",
  "results": {
    "total_transactions": 1000,
    "unique_products": 50,
    "total_rules": 150,
    "filtered_rules": 25
  }
}
```

### GET /analysis/<analysis_id>
View analysis results page

### GET /api/analysis/<analysis_id>/rules
Get rules as JSON

**Response:**
```json
[
  {
    "antecedents": "Eggs, Yogurt",
    "consequents": "Milk",
    "support": 0.05,
    "confidence": 0.75,
    "lift": 2.5
  }
]
```

### GET /api/stats
Get overall statistics

**Response:**
```json
{
  "total_analyses": 10,
  "total_rules": 250,
  "total_transactions": 10000
}
```

### GET /download/<analysis_id>/<file_type>
Download analysis file

**file_type:** csv, pdf, png, html, json

## FAQ

**Q: Can I use this with real-time data?**
A: Yes, but you'll need to export transactions to CSV first. Consider scheduling regular exports and analyses.

**Q: How many transactions do I need?**
A: Minimum 100-200 for meaningful results. More is better (1000+).

**Q: Can I analyze non-retail data?**
A: Yes! Any transactional data works (e.g., website clicks, service bundles, menu items).

**Q: How do I interpret lift values?**
A: 
- Lift = 1.0: No association
- Lift > 1.0: Positive association (items bought together)
- Lift < 1.0: Negative association (items rarely together)

**Q: Can I export to Excel?**
A: Yes, download the CSV file and open in Excel.

**Q: Is my data secure?**
A: Data stays on your server. For production, implement authentication and HTTPS.

**Q: Can multiple users access simultaneously?**
A: Yes, Flask supports concurrent requests. For high traffic, use a production WSGI server.

## Support

For more information:
- **Web Dashboard**: `webapp/README.md`
- **Deployment**: `DEPLOYMENT_GUIDE.md`
- **Quick Start**: `START_HERE.md`
- **Technical Details**: `MAIN_EXECUTION_GUIDE.md`

## Next Steps

1. ✅ Launch the dashboard
2. ✅ Upload your transaction data
3. ✅ Run your first analysis
4. ✅ Explore the results
5. ✅ Download reports
6. ✅ Implement insights in your business

**Ready to start?**
```bash
start_webapp.bat    # Windows
./start_webapp.sh   # Linux/Mac
```

Then open: **http://localhost:5000**

Happy analyzing! 🚀
