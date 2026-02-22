# Market Basket Analysis - Web Dashboard

Ultimate web-based interface for running market basket analysis with interactive visualizations and comprehensive reporting.

## Features

- **Drag & Drop Upload**: Easy CSV file upload with drag-and-drop support
- **Real-time Analysis**: Run market basket analysis with custom parameters
- **Interactive Dashboard**: View statistics, history, and results
- **Network Visualization**: Interactive product relationship graphs
- **Multiple Export Formats**: Download results as CSV, PDF, PNG, HTML, or JSON
- **Analysis History**: Track all previous analyses with timestamps
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Web Server

**Windows:**
```bash
start_webapp.bat
```

**Linux/Mac:**
```bash
chmod +x start_webapp.sh
./start_webapp.sh
```

**Or directly:**
```bash
python webapp/app.py
```

### 3. Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

## Usage Guide

### Upload Transaction Data

1. Click on the upload zone or drag & drop a CSV file
2. Your CSV must have these columns:
   - `TransactionID`: Unique transaction identifier
   - `Item`: Product name
   - `Quantity`: Number of items (must be > 0)
   - `InvoiceDate`: Transaction date
   - `CancelledFlag`: Boolean (True/False)

3. Configure analysis parameters:
   - **Minimum Support**: Frequency threshold (default: 0.01 = 1%)
   - **Minimum Confidence**: Rule confidence threshold (default: 0.6 = 60%)
   - **Minimum Lift**: Rule lift threshold (default: 1.2)
   - **Average Item Price**: For AOV impact calculation (default: $15.00)

4. Click "Run Analysis"

### View Results

After analysis completes:
- View association rules in an interactive table
- Explore the product network visualization
- Download results in multiple formats
- Access detailed business insights

### Analysis History

- All analyses are saved with timestamps
- Click "View" on any previous analysis to see results
- Results are organized in `webapp/results/` directory

## File Structure

```
webapp/
├── app.py                  # Main Flask application
├── templates/
│   ├── base.html          # Base template with styling
│   ├── index.html         # Dashboard page
│   └── analysis.html      # Results page
├── uploads/               # Uploaded CSV files
├── results/               # Analysis results (timestamped)
│   └── YYYYMMDD_HHMMSS/
│       ├── association_rules.csv
│       ├── product_network.png
│       ├── product_network.html
│       ├── business_strategy_report.pdf
│       ├── pipeline_summary.json
│       └── metadata.json
└── static/                # Static assets (CSS/JS if needed)
```

## API Endpoints

### GET /
Main dashboard page

### POST /upload
Upload CSV and run analysis
- **Form Data**: file, support, confidence, lift, avg_price
- **Returns**: JSON with analysis results

### GET /analysis/<analysis_id>
View specific analysis results

### GET /api/analysis/<analysis_id>/rules
Get association rules as JSON

### GET /api/analysis/<analysis_id>/network
Get network visualization HTML

### GET /download/<analysis_id>/<file_type>
Download analysis files
- **file_type**: csv, pdf, png, html, json

### GET /api/stats
Get overall statistics

## Configuration

Edit `webapp/app.py` to customize:

```python
app.config['UPLOAD_FOLDER'] = 'webapp/uploads'
app.config['RESULTS_FOLDER'] = 'webapp/results'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
```

## Security Notes

For production deployment:
1. Change the SECRET_KEY in app.py
2. Set `debug=False` in app.run()
3. Use a production WSGI server (gunicorn, uWSGI)
4. Add authentication/authorization
5. Implement rate limiting
6. Use HTTPS

## Troubleshooting

### Port Already in Use
If port 5000 is busy, change it in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### File Upload Fails
- Check file size (max 16MB)
- Ensure CSV has required columns
- Verify file permissions

### Analysis Fails
- Check the log files in results directory
- Verify data quality (no empty values, valid transactions)
- Try adjusting parameters (lower support threshold)

## Support

For issues or questions, check:
- `START_HERE.md` - Quick start guide
- `DEPLOYMENT_GUIDE.md` - Deployment instructions
- `MAIN_EXECUTION_GUIDE.md` - Pipeline details
