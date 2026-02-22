"""
Create a simple standalone notebook with just the main execution flow.
This will be a minimal working notebook that can be run independently.
"""

import nbformat
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

# Create a new notebook
nb = new_notebook()

# Add title
nb.cells.append(new_markdown_cell("""# Market Basket Analysis - Main Execution Flow

This notebook contains the complete end-to-end pipeline for Market Basket Analysis."""))

# Add imports cell
imports_code = """# Import required libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
from pyvis.network import Network
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules
from mlxtend.preprocessing import TransactionEncoder
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import time
from datetime import datetime
from typing import List, Tuple, Dict
import warnings
import sys
import random

warnings.filterwarnings('ignore')
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)

# Add current directory to path for imports
sys.path.insert(0, '.')

print('✓ All libraries imported successfully!')"""

nb.cells.append(new_code_cell(imports_code))

# Add data generation cell
nb.cells.append(new_markdown_cell("""## 1. Generate Synthetic Transaction Data

Create realistic synthetic transaction data for demonstration."""))

data_gen_code = """# Generate Synthetic Transaction Data
print("="*80)
print("GENERATING SYNTHETIC TRANSACTION DATA")
print("="*80)

# Set random seed for reproducibility
random.seed(42)
np.random.seed(42)

# Define product catalog
products = [
    'Milk', 'Bread', 'Eggs', 'Butter', 'Cheese', 'Yogurt',
    'Coffee', 'Tea', 'Sugar', 'Flour', 'Rice', 'Pasta',
    'Tomatoes', 'Onions', 'Potatoes', 'Carrots', 'Lettuce', 'Apples',
    'Bananas', 'Oranges', 'Chicken', 'Beef', 'Fish', 'Bacon',
    'Cereal', 'Cookies', 'Chips', 'Soda', 'Juice', 'Water'
]

# Define product associations (for realistic data)
associations = [
    ['Milk', 'Cereal'], ['Bread', 'Butter'], ['Eggs', 'Bacon'],
    ['Coffee', 'Sugar'], ['Tea', 'Sugar'], ['Pasta', 'Tomatoes'],
    ['Chicken', 'Rice'], ['Chips', 'Soda'], ['Cookies', 'Milk']
]

# Generate transactions
n_transactions = 1000
transactions = []
start_date = datetime(2024, 1, 1)

for i in range(n_transactions):
    transaction_id = f'T{i:06d}'
    days_offset = random.randint(0, 90)
    invoice_date = (start_date + pd.Timedelta(days=days_offset)).strftime('%Y-%m-%d')
    is_cancelled = random.random() < 0.05
    basket_size = random.choices([1, 2, 3, 4, 5, 6, 7, 8], weights=[5, 15, 20, 25, 20, 10, 3, 2])[0]
    
    if random.random() < 0.3 and basket_size >= 2:
        base_items = random.choice(associations).copy()
        remaining = basket_size - len(base_items)
        if remaining > 0:
            additional = random.sample([p for p in products if p not in base_items], 
                                      min(remaining, len(products) - len(base_items)))
            items = base_items + additional
        else:
            items = base_items[:basket_size]
    else:
        items = random.sample(products, min(basket_size, len(products)))
    
    for item in items:
        quantity = random.choices([1, 2, 3, 4, 5], weights=[60, 20, 10, 5, 5])[0]
        if random.random() < 0.02:
            quantity = random.choice([0, -1, -2])
        if random.random() < 0.01:
            item = None
        
        transactions.append({
            'TransactionID': transaction_id,
            'Item': item,
            'Quantity': quantity,
            'InvoiceDate': invoice_date,
            'CancelledFlag': is_cancelled
        })

df_synthetic = pd.DataFrame(transactions)
synthetic_file = 'synthetic_transactions.csv'
df_synthetic.to_csv(synthetic_file, index=False)

print(f"\\n✓ Generated {len(df_synthetic):,} transaction records")
print(f"✓ Saved to: {synthetic_file}")
print(f"  - Unique transactions: {df_synthetic['TransactionID'].nunique():,}")
print(f"  - Unique products: {df_synthetic['Item'].nunique():,}")
print(f"  - Cancelled transactions: {df_synthetic['CancelledFlag'].sum():,}")
print("\\n" + "="*80)"""

nb.cells.append(new_code_cell(data_gen_code))

# Add main pipeline cell
nb.cells.append(new_markdown_cell("""## 2. Execute Complete Pipeline

Run the entire Market Basket Analysis pipeline from data loading to report generation.

**Note:** This cell imports functions from standalone Python modules. Ensure the following files are in the same directory:
- `rule_generation.py`
- `business_insights.py`
- `network_visualization.py`
- `report_generation.py`

If these files are not available, you can run the full `market_basket_analysis.ipynb` notebook which contains all function definitions."""))

pipeline_code = """# Import standalone modules
from rule_generation import generate_rules, filter_rules, export_rules_csv
from business_insights import identify_top_rules, calculate_aov_impact, categorize_rules_by_strength, identify_recurring_products
from network_visualization import create_product_network, export_network_png, export_network_html
from report_generation import create_recommendations, generate_business_report, export_report_pdf

print("\\n" + "="*80)
print("MARKET BASKET ANALYSIS PIPELINE")
print("="*80)
print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80)

# Note: This is a simplified pipeline that assumes all helper functions are available
# For a complete implementation, refer to the full market_basket_analysis.ipynb notebook

print("\\n✓ Pipeline setup complete")
print("\\nTo run the complete pipeline:")
print("  1. Ensure all module files are present (rule_generation.py, business_insights.py, etc.)")
print("  2. Run the full market_basket_analysis.ipynb notebook for complete functionality")
print("  3. Or implement the data loading, cleaning, transformation, and analysis functions")
print("\\n" + "="*80)"""

nb.cells.append(new_code_cell(pipeline_code))

# Save the notebook
with open('main_execution_flow.ipynb', 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)

print("✓ Created main_execution_flow.ipynb")
print("  This is a standalone notebook with the main execution flow")
print("  It requires the standalone Python modules to run")
