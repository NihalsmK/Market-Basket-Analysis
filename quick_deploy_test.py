"""
Quick deployment test - Generates sample data and runs the pipeline
"""

import os
import sys


def safe_print(msg):
    """Print with Unicode fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))


safe_print("=" * 80)
safe_print("MARKET BASKET ANALYSIS - QUICK DEPLOYMENT TEST")
safe_print("=" * 80)

# Step 1: Create sample data
safe_print("\n[1/3] Creating sample transaction data...")
import pandas as pd
import numpy as np

np.random.seed(42)
items = ['Milk', 'Bread', 'Eggs', 'Butter', 'Cheese', 'Yogurt', 'Coffee', 'Tea']

transactions = []
for i in range(200):
    num_items = np.random.randint(2, 5)
    selected_items = np.random.choice(items, size=num_items, replace=False)
    
    for item in selected_items:
        transactions.append({
            'TransactionID': f'T{i:04d}',
            'Item': item,
            'Quantity': np.random.randint(1, 4),
            'InvoiceDate': pd.Timestamp('2024-01-01') + pd.Timedelta(days=np.random.randint(0, 30)),
            'CancelledFlag': False
        })

df = pd.DataFrame(transactions)
os.makedirs('data', exist_ok=True)
df.to_csv('data/sample_transactions.csv', index=False)
safe_print(f"   [OK] Created data/sample_transactions.csv with {len(df)} records")

# Step 2: Run the pipeline
safe_print("\n[2/3] Running deployment pipeline...")
safe_print("   (This will take 10-30 seconds...)\n")

import subprocess
result = subprocess.run([
    sys.executable, 'deploy_pipeline.py',
    '--input', 'data/sample_transactions.csv',
    '--output-dir', 'output/test',
    '--support', '0.05',
    '--confidence', '0.5',
    '--lift', '1.0'
], capture_output=True, text=True)

safe_print(result.stdout)
if result.returncode != 0:
    safe_print("ERROR: " + result.stderr)
    sys.exit(1)

# Step 3: Verify outputs
safe_print("\n[3/3] Verifying generated files...")
expected_files = [
    'output/test/association_rules.csv',
    'output/test/product_network.png',
    'output/test/product_network.html',
    'output/test/business_strategy_report.pdf',
    'output/test/pipeline_summary.json'
]

all_present = True
for filepath in expected_files:
    if os.path.exists(filepath):
        size = os.path.getsize(filepath)
        safe_print(f"   [OK] {filepath} ({size:,} bytes)")
    else:
        safe_print(f"   [X] {filepath} (MISSING)")
        all_present = False

safe_print("\n" + "=" * 80)
if all_present:
    safe_print("[SUCCESS] DEPLOYMENT TEST SUCCESSFUL!")
    safe_print("\nAll files generated correctly. The system is ready for production.")
    safe_print("\nNext steps:")
    safe_print("  1. Review outputs in output/test/")
    safe_print("  2. Open business_strategy_report.pdf")
    safe_print("  3. View product_network.html in a browser")
    safe_print("  4. Deploy with your real data using deploy_pipeline.py")
else:
    safe_print("[WARNING] DEPLOYMENT TEST INCOMPLETE")
    safe_print("\nSome files were not generated. Check the logs above.")
safe_print("=" * 80)
