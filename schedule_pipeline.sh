#!/bin/bash
# Linux/Mac Cron Script for Market Basket Analysis
# Add to crontab: 0 2 * * * /path/to/schedule_pipeline.sh

echo "========================================"
echo "Market Basket Analysis - Scheduled Run"
echo "========================================"
echo ""

# Set paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INPUT_FILE="${SCRIPT_DIR}/data/transactions.csv"
OUTPUT_DIR="${SCRIPT_DIR}/output/$(date +%Y%m%d_%H%M%S)"

# Create output directory
mkdir -p "$OUTPUT_DIR"

echo "Input: $INPUT_FILE"
echo "Output: $OUTPUT_DIR"
echo ""

# Run pipeline
python3 "${SCRIPT_DIR}/deploy_pipeline.py" \
    --input "$INPUT_FILE" \
    --output-dir "$OUTPUT_DIR" \
    --support 0.01 \
    --confidence 0.6 \
    --lift 1.2 \
    --avg-price 15.0 \
    --top-rules 20

# Check exit code
if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "Pipeline completed successfully!"
    echo "========================================"
    exit 0
else
    echo ""
    echo "========================================"
    echo "Pipeline failed with error code $?"
    echo "========================================"
    exit 1
fi
