"""
Complete pipeline execution script for Market Basket Analysis.
This script runs the entire pipeline and generates all deliverables.
"""

import pandas as pd
import numpy as np
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules
from mlxtend.preprocessing import TransactionEncoder
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import sys
import os

# Import all modules
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 80)
print("MARKET BASKET ANALYSIS - COMPLETE PIPELINE EXECUTION")
print("=" * 80)

# Step 1: Generate synthetic transaction data
print("\n[1/10] Generating synthetic transaction data...")
np.random.seed(42)

items = ['Milk', 'Bread', 'Eggs', 'Butter', 'Cheese', 'Yogurt', 'Coffee', 'Tea', 
         'Sugar', 'Flour', 'Rice', 'Pasta', 'Tomatoes', 'Onions', 'Apples']

transactions = []
transaction_ids = []
quantities = []
dates = []
cancelled_flags = []

for i in range(500):
    # Generate 2-5 items per transaction
    num_items = np.random.randint(2, 6)
    selected_items = np.random.choice(items, size=num_items, replace=False)
    
    for item in selected_items:
        transactions.append(item)
        transaction_ids.append(f'T{i:04d}')
        quantities.append(np.random.randint(1, 5))
        dates.append(pd.Timestamp('2024-01-01') + pd.Timedelta(days=np.random.randint(0, 365)))
        cancelled_flags.append(False)

# Add some cancelled transactions
for i in range(10):
    transactions.append(np.random.choice(items))
    transaction_ids.append(f'T{500+i:04d}')
    quantities.append(1)
    dates.append(pd.Timestamp('2024-01-01'))
    cancelled_flags.append(True)

df = pd.DataFrame({
    'TransactionID': transaction_ids,
    'Item': transactions,
    'Quantity': quantities,
    'InvoiceDate': dates,
    'CancelledFlag': cancelled_flags
})

# Save to CSV
df.to_csv('synthetic_transactions.csv', index=False)
print(f"   ✓ Generated {len(df)} transaction records")
print(f"   ✓ Saved to synthetic_transactions.csv")

# Step 2: Load and clean data
print("\n[2/10] Loading and cleaning data...")
from market_basket_analysis import load_transaction_data, clean_transactions

df_loaded = load_transaction_data('synthetic_transactions.csv')
df_clean = clean_transactions(df_loaded)
print(f"   ✓ Loaded {len(df_loaded)} records")
print(f"   ✓ Cleaned to {len(df_clean)} valid records")

# Step 3: Transform data
print("\n[3/10] Transforming data to basket format...")
from market_basket_analysis import create_basket_format, create_onehot_matrix

baskets = create_basket_format(df_clean)
onehot_df = create_onehot_matrix(df_clean)
print(f"   ✓ Created {len(baskets)} baskets")
print(f"   ✓ One-hot matrix shape: {onehot_df.shape}")

# Step 4: Run EDA
print("\n[4/10] Performing exploratory data analysis...")
from market_basket_analysis import calculate_top_items, calculate_basket_size_distribution

top_items = calculate_top_items(df_clean, n=10)
basket_dist = calculate_basket_size_distribution(baskets)
print(f"   ✓ Top item: {top_items.index[0]} ({top_items.iloc[0]} occurrences)")
print(f"   ✓ Average basket size: {basket_dist.mean():.2f} items")

# Step 5: Run Apriori
print("\n[5/10] Running Apriori algorithm...")
from market_basket_analysis import run_apriori

apriori_results = {}
for support in [0.01, 0.03, 0.05]:
    itemsets, exec_time = run_apriori(onehot_df, support)
    apriori_results[support] = {'itemsets': itemsets, 'time': exec_time}
    print(f"   ✓ Support {support}: {len(itemsets)} itemsets in {exec_time:.4f}s")

# Step 6: Run FP-Growth
print("\n[6/10] Running FP-Growth algorithm...")
from market_basket_analysis import run_fpgrowth

fpgrowth_results = {}
for support in [0.01, 0.03, 0.05]:
    itemsets, exec_time = run_fpgrowth(onehot_df, support)
    fpgrowth_results[support] = {'itemsets': itemsets, 'time': exec_time}
    print(f"   ✓ Support {support}: {len(itemsets)} itemsets in {exec_time:.4f}s")

# Step 7: Generate and filter rules
print("\n[7/10] Generating association rules...")
from rule_generation import generate_rules, filter_rules

# Use FP-Growth results with 0.01 support
frequent_itemsets = fpgrowth_results[0.01]['itemsets']
rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)
filtered_rules = filter_rules(rules, min_confidence=0.6, min_lift=1.2)
print(f"   ✓ Generated {len(rules)} rules")
print(f"   ✓ Filtered to {len(filtered_rules)} high-quality rules")

# Step 8: Export rules to CSV
print("\n[8/10] Exporting rules to CSV...")
from rule_generation import export_rules_csv

if len(filtered_rules) > 0:
    export_rules_csv(filtered_rules, 'association_rules.csv')
    print(f"   ✓ Exported to association_rules.csv")
else:
    print("   ⚠ No rules to export")

# Step 9: Create network visualization
print("\n[9/10] Creating network visualizations...")
from network_visualization import create_product_network, export_network_png, export_network_html

if len(filtered_rules) > 0:
    item_frequencies = df_clean['Item'].value_counts()
    graph = create_product_network(filtered_rules.head(20), item_frequencies)
    
    export_network_png(graph, 'product_network.png', dpi=300)
    print(f"   ✓ Exported PNG: product_network.png")
    
    export_network_html(graph, 'product_network.html')
    print(f"   ✓ Exported HTML: product_network.html")
else:
    print("   ⚠ No rules for visualization")

# Step 10: Generate business report and PDF
print("\n[10/10] Generating business strategy report...")
from business_insights import identify_top_rules, calculate_aov_impact, categorize_rules_by_strength
from report_generation import create_recommendations, generate_business_report, export_report_pdf

if len(filtered_rules) > 0:
    # Analyze insights
    top_rules = identify_top_rules(filtered_rules, n=10)
    rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=15.0)
    rules_categorized = categorize_rules_by_strength(rules_with_aov)
    
    # Create recommendations
    insights = {
        'top_rules': top_rules,
        'rules_with_aov': rules_with_aov,
        'rules_categorized': rules_categorized
    }
    recommendations = create_recommendations(filtered_rules, insights)
    
    # Generate report
    report_text = generate_business_report(filtered_rules, insights)
    
    # Export to PDF
    export_report_pdf(report_text, 'business_strategy_report.pdf')
    print(f"   ✓ Generated business_strategy_report.pdf")
else:
    print("   ⚠ No rules for report generation")

# Summary
print("\n" + "=" * 80)
print("PIPELINE EXECUTION COMPLETE")
print("=" * 80)
print("\nGenerated deliverables:")
deliverables = [
    ('synthetic_transactions.csv', 'Input data'),
    ('association_rules.csv', 'Association rules'),
    ('product_network.png', 'Network visualization (PNG)'),
    ('product_network.html', 'Network visualization (HTML)'),
    ('business_strategy_report.pdf', 'Business strategy report')
]

for filename, description in deliverables:
    if os.path.exists(filename):
        size = os.path.getsize(filename)
        print(f"  ✓ {filename:40s} ({size:,} bytes) - {description}")
    else:
        print(f"  ✗ {filename:40s} (missing) - {description}")

print("\n" + "=" * 80)
