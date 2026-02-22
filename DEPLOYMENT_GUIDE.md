# Market Basket Analysis System - Deployment Guide

## 🚀 Deployment Options

Choose the deployment method that best fits your needs:

---

## Option 1: Local Jupyter Deployment (Interactive Analysis)

**Best for:** Data analysts who want to explore and visualize results interactively

### Steps:

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch Jupyter Notebook**
   ```bash
   jupyter notebook market_basket_analysis.ipynb
   ```

3. **Prepare Your Data**
   - Place your transaction CSV in the working directory
   - Required columns: `TransactionID`, `Item`, `Quantity`, `InvoiceDate`, `CancelledFlag`

4. **Execute**
   - Click "Cell" → "Run All" or run cells sequentially
   - Outputs will be generated in the working directory

### Outputs:
- `association_rules.csv` - Filtered association rules
- `product_network.png` - Network visualization (300 DPI)
- `product_network.html` - Interactive network
- `business_strategy_report.pdf` - Business report

---

## Option 2: Python Script Deployment (Automated Pipeline)

**Best for:** Production environments, scheduled runs, batch processing

### Steps:

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Prepare Data Directory**
   ```bash
   mkdir -p data output
   cp your_transactions.csv data/transactions.csv
   ```

3. **Run the Pipeline**
   ```bash
   python deploy_pipeline.py --input data/transactions.csv --output-dir output
   ```

### Advanced Usage:

**Custom Parameters:**
```bash
python deploy_pipeline.py \
    --input data/transactions.csv \
    --output-dir output \
    --support 0.02 \
    --confidence 0.7 \
    --lift 1.5 \
    --avg-price 20.0 \
    --top-rules 30
```

**Parameters:**
- `--input`: Path to input CSV file (required)
- `--output-dir`: Output directory (default: ./output)
- `--support`: Minimum support threshold (default: 0.01)
- `--confidence`: Minimum confidence threshold (default: 0.6)
- `--lift`: Minimum lift threshold (default: 1.2)
- `--avg-price`: Average item price for AOV calculation (default: 15.0)
- `--top-rules`: Number of rules for visualization (default: 20)

### Outputs:
All files are saved to the specified output directory:
- `association_rules.csv`
- `product_network.png`
- `product_network.html`
- `business_strategy_report.pdf`
- `pipeline_summary.json` - Execution metadata
- `pipeline_YYYYMMDD_HHMMSS.log` - Execution log

---

## Option 3: Scheduled Execution (Automated)

**Best for:** Regular analysis runs (daily, weekly, monthly)

### Windows (Task Scheduler):

1. **Setup:**
   ```bash
   # Test the script first
   schedule_pipeline.bat
   ```

2. **Schedule in Task Scheduler:**
   - Open Task Scheduler
   - Create Basic Task
   - Set trigger (e.g., Daily at 2 AM)
   - Action: Start a program
   - Program: `C:\path\to\schedule_pipeline.bat`

### Linux/Mac (Cron):

1. **Make script executable:**
   ```bash
   chmod +x schedule_pipeline.sh
   ```

2. **Test the script:**
   ```bash
   ./schedule_pipeline.sh
   ```

3. **Add to crontab:**
   ```bash
   crontab -e
   ```
   
   Add line (runs daily at 2 AM):
   ```
   0 2 * * * /path/to/schedule_pipeline.sh
   ```

---

## Option 4: Docker Deployment (Containerized)

**Best for:** Cloud deployment, microservices, consistent environments

### Steps:

1. **Build Docker Image**
   ```bash
   docker build -t market-basket-analysis:latest .
   ```

2. **Prepare Data**
   ```bash
   mkdir -p data output
   cp your_transactions.csv data/transactions.csv
   ```

3. **Run Container**
   ```bash
   docker run \
       -v $(pwd)/data:/data \
       -v $(pwd)/output:/output \
       market-basket-analysis:latest
   ```

### Using Docker Compose:

1. **Start the service:**
   ```bash
   docker-compose up
   ```

2. **Run with custom parameters:**
   Edit `docker-compose.yml` to adjust parameters

3. **View logs:**
   ```bash
   docker-compose logs -f
   ```

---

## Option 5: Cloud Deployment

### AWS Lambda:

1. **Package the application:**
   ```bash
   pip install -r requirements.txt -t package/
   cp *.py package/
   cd package && zip -r ../lambda_function.zip .
   ```

2. **Create Lambda function:**
   - Runtime: Python 3.11
   - Handler: deploy_pipeline.lambda_handler
   - Memory: 2048 MB
   - Timeout: 15 minutes

3. **Trigger options:**
   - S3 trigger (when new file uploaded)
   - EventBridge (scheduled)
   - API Gateway (on-demand)

### AWS Batch / ECS:

Use the Docker image for AWS Batch or ECS deployment.

### Google Cloud Run:

```bash
gcloud run deploy market-basket-analysis \
    --source . \
    --platform managed \
    --region us-central1 \
    --memory 2Gi
```

---

## Data Format Requirements

Your input CSV must have these columns:

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| TransactionID | string | Unique transaction identifier | "T0001" |
| Item | string | Product name or SKU | "Milk" |
| Quantity | integer | Number of items (> 0) | 2 |
| InvoiceDate | datetime | Transaction timestamp | "2024-01-15" |
| CancelledFlag | boolean | True if cancelled | False |

**Example CSV:**
```csv
TransactionID,Item,Quantity,InvoiceDate,CancelledFlag
T0001,Milk,2,2024-01-15,False
T0001,Bread,1,2024-01-15,False
T0002,Eggs,3,2024-01-15,False
T0002,Butter,1,2024-01-15,False
```

---

## Monitoring and Logs

### Log Files:
Each execution creates a timestamped log file:
- Location: `output/pipeline_YYYYMMDD_HHMMSS.log`
- Contains: Execution steps, timing, errors

### Summary JSON:
Each execution creates a summary file:
- Location: `output/pipeline_summary.json`
- Contains: Metadata, parameters, results, file paths

**Example:**
```json
{
  "execution_date": "2024-02-11T14:30:00",
  "results": {
    "total_transactions": 500,
    "unique_items": 15,
    "filtered_rules": 42,
    "execution_time_seconds": 3.45
  }
}
```

---

## Troubleshooting

### Common Issues:

**1. No frequent itemsets found**
- **Cause:** Support threshold too high
- **Solution:** Lower `--support` parameter (try 0.005)

**2. No rules after filtering**
- **Cause:** Confidence/lift thresholds too high
- **Solution:** Lower `--confidence` and `--lift` parameters

**3. Memory error**
- **Cause:** Dataset too large
- **Solution:** Increase support threshold or sample data

**4. Missing columns error**
- **Cause:** Input CSV doesn't have required columns
- **Solution:** Verify CSV has all required columns

**5. Import errors**
- **Cause:** Missing dependencies
- **Solution:** Run `pip install -r requirements.txt`

---

## Performance Guidelines

| Dataset Size | Support | Expected Time | Memory |
|--------------|---------|---------------|--------|
| < 1K transactions | 0.01 | < 10 seconds | < 500 MB |
| 1K - 10K transactions | 0.01 | 10-60 seconds | 500 MB - 2 GB |
| 10K - 100K transactions | 0.02 | 1-5 minutes | 2-4 GB |
| > 100K transactions | 0.03 | 5-15 minutes | 4-8 GB |

**Optimization Tips:**
- Increase support threshold for large datasets
- Use FP-Growth (default) instead of Apriori
- Filter data by date range if analyzing recent patterns
- Run on machines with adequate RAM

---

## Security Considerations

1. **Data Privacy:**
   - Ensure transaction data is anonymized
   - Store outputs in secure locations
   - Use encryption for sensitive data

2. **Access Control:**
   - Restrict access to input/output directories
   - Use environment variables for sensitive parameters
   - Implement authentication for API deployments

3. **Docker Security:**
   - Use official Python base images
   - Scan images for vulnerabilities
   - Run containers with minimal privileges

---

## Next Steps

After deployment:

1. **Validate Results:**
   - Review generated association rules
   - Check business strategy report
   - Verify visualizations

2. **Integrate with Business:**
   - Share PDF reports with stakeholders
   - Import rules into recommendation systems
   - Use insights for inventory planning

3. **Monitor Performance:**
   - Track execution times
   - Monitor rule quality metrics
   - Adjust parameters based on results

4. **Iterate:**
   - Refine support/confidence thresholds
   - Add custom business logic
   - Extend with additional features

---

## Support

For issues or questions:
- Check logs in output directory
- Review FINAL_VALIDATION_REPORT.md
- Consult requirements.md and design.md in .kiro/specs/

---

**Deployment Status:** ✅ Ready for Production  
**Last Updated:** February 11, 2026
