"""
Script to add main execution flow using nbformat library.
"""

import nbformat
from nbformat.v4 import new_markdown_cell, new_code_cell

# Read the existing notebook
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    nb = nbformat.read(f, as_version=4)

# Create new cells for the main execution flow

# 1. Markdown cell - Main Execution Flow section header
main_flow_header = new_markdown_cell("""## 8. Main Execution Flow

This section integrates all modules into a complete end-to-end pipeline:
1. Generate synthetic transaction data
2. Load and validate data
3. Clean and preprocess transactions
4. Transform data into basket and one-hot formats
5. Perform exploratory data analysis
6. Run both association mining algorithms (Apriori and FP-Growth)
7. Compare algorithm performance
8. Generate and filter association rules
9. Export rules to CSV
10. Create and export network visualizations
11. Generate business insights
12. Create and export business strategy report""")

# 2. Code cell - Generate synthetic data
generate_data_code = """# Generate Synthetic Transaction Data
print("="*80)
print("GENERATING SYNTHETIC TRANSACTION DATA")
print("="*80)

import random
from datetime import datetime, timedelta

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
    ['Milk', 'Cereal'],
    ['Bread', 'Butter'],
    ['Eggs', 'Bacon'],
    ['Coffee', 'Sugar'],
    ['Tea', 'Sugar'],
    ['Pasta', 'Tomatoes'],
    ['Chicken', 'Rice'],
    ['Fish', 'Lemon'],
    ['Chips', 'Soda'],
    ['Cookies', 'Milk']
]

# Generate transactions
n_transactions = 1000
transactions = []

start_date = datetime(2024, 1, 1)

for i in range(n_transactions):
    transaction_id = f'T{i:06d}'
    
    # Random date within 3 months
    days_offset = random.randint(0, 90)
    invoice_date = (start_date + timedelta(days=days_offset)).strftime('%Y-%m-%d')
    
    # Determine if transaction is cancelled (5% chance)
    is_cancelled = random.random() < 0.05
    
    # Determine basket size (1-8 items, weighted towards smaller baskets)
    basket_size = random.choices(
        [1, 2, 3, 4, 5, 6, 7, 8],
        weights=[5, 15, 20, 25, 20, 10, 3, 2]
    )[0]
    
    # 30% chance to use an association pattern
    if random.random() < 0.3 and basket_size >= 2:
        # Start with an association
        base_items = random.choice(associations).copy()
        # Add random items to fill basket
        remaining = basket_size - len(base_items)
        if remaining > 0:
            additional = random.sample(
                [p for p in products if p not in base_items],
                min(remaining, len(products) - len(base_items))
            )
            items = base_items + additional
        else:
            items = base_items[:basket_size]
    else:
        # Random selection
        items = random.sample(products, min(basket_size, len(products)))
    
    # Create transaction records
    for item in items:
        # Quantity (1-5, weighted towards 1)
        quantity = random.choices([1, 2, 3, 4, 5], weights=[60, 20, 10, 5, 5])[0]
        
        # 2% chance of invalid quantity (for testing cleaning)
        if random.random() < 0.02:
            quantity = random.choice([0, -1, -2])
        
        # 1% chance of null item (for testing cleaning)
        if random.random() < 0.01:
            item = None
        
        transactions.append({
            'TransactionID': transaction_id,
            'Item': item,
            'Quantity': quantity,
            'InvoiceDate': invoice_date,
            'CancelledFlag': is_cancelled
        })

# Create DataFrame
df_synthetic = pd.DataFrame(transactions)

# Save to CSV
synthetic_file = 'synthetic_transactions.csv'
df_synthetic.to_csv(synthetic_file, index=False)

print(f"\\n✓ Generated {len(df_synthetic):,} transaction records")
print(f"✓ Saved to: {synthetic_file}")
print(f"\\nDataset characteristics:")
print(f"  - Unique transactions: {df_synthetic['TransactionID'].nunique():,}")
print(f"  - Unique products: {df_synthetic['Item'].nunique():,}")
print(f"  - Date range: {df_synthetic['InvoiceDate'].min()} to {df_synthetic['InvoiceDate'].max()}")
print(f"  - Cancelled transactions: {df_synthetic['CancelledFlag'].sum():,}")
print("\\n" + "="*80)"""

generate_data_cell = new_code_cell(generate_data_code)

# 3. Markdown cell - Pipeline execution header
pipeline_header = new_markdown_cell("""### Complete Pipeline Execution

Execute the entire Market Basket Analysis pipeline from data loading to report generation.""")

# 4. Code cell - Main pipeline execution (split into smaller parts due to size)
main_pipeline_code = """# ============================================================================
# MARKET BASKET ANALYSIS - COMPLETE PIPELINE EXECUTION
# ============================================================================

print("\\n" + "="*80)
print("MARKET BASKET ANALYSIS PIPELINE")
print("="*80)
print(f"\\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\\n" + "="*80)

# Import standalone modules
import sys
sys.path.insert(0, '.')

from rule_generation import generate_rules, filter_rules, export_rules_csv
from business_insights import (
    identify_top_rules,
    calculate_aov_impact,
    categorize_rules_by_strength,
    identify_recurring_products
)
from network_visualization import (
    create_product_network,
    export_network_png,
    export_network_html
)
from report_generation import (
    create_recommendations,
    generate_business_report,
    export_report_pdf
)

# ----------------------------------------------------------------------------
# STEP 1: Load and Validate Data
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 1: LOAD AND VALIDATE DATA")
print("#" * 80 + "\\n")

data_file = 'synthetic_transactions.csv'
df_raw = load_transaction_data(data_file)
display_data_info(df_raw)

# ----------------------------------------------------------------------------
# STEP 2: Clean and Preprocess Data
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 2: CLEAN AND PREPROCESS DATA")
print("#" * 80 + "\\n")

df_clean = clean_transactions(df_raw)

# ----------------------------------------------------------------------------
# STEP 3: Transform Data
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 3: TRANSFORM DATA")
print("#" * 80 + "\\n")

baskets = create_basket_format(df_clean)
onehot_df = create_onehot_matrix(df_clean)

# ----------------------------------------------------------------------------
# STEP 4: Exploratory Data Analysis
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 4: EXPLORATORY DATA ANALYSIS")
print("#" * 80 + "\\n")

# Calculate and display top items
top_items = calculate_top_items(df_clean, n=10)
plot_top_items(top_items, n=10)

# Calculate and display basket size distribution
basket_distribution = calculate_basket_size_distribution(baskets)
plot_basket_distribution(basket_distribution)

# Display product frequency distribution
plot_product_frequency_distribution(df_clean)

# ----------------------------------------------------------------------------
# STEP 5: Run Association Mining Algorithms
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 5: RUN ASSOCIATION MINING ALGORITHMS")
print("#" * 80 + "\\n")

# Define support thresholds
support_values = [0.01, 0.03, 0.05]

# Run Apriori
print("\\n" + "*" * 80)
print("* APRIORI ALGORITHM")
print("*" * 80)
apriori_results = run_apriori_multiple_supports(onehot_df, support_values)

# Run FP-Growth
print("\\n" + "*" * 80)
print("* FP-GROWTH ALGORITHM")
print("*" * 80)
fpgrowth_results = run_fpgrowth_multiple_supports(onehot_df, support_values)

# ----------------------------------------------------------------------------
# STEP 6: Compare Algorithm Performance
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 6: COMPARE ALGORITHM PERFORMANCE")
print("#" * 80 + "\\n")

# Create comparison data
comparison_data = []
for support in support_values:
    apriori_itemsets, apriori_time = apriori_results[support]
    fpgrowth_itemsets, fpgrowth_time = fpgrowth_results[support]
    
    comparison_data.append({
        'Algorithm': 'Apriori',
        'Support': support,
        'Itemsets_Count': len(apriori_itemsets),
        'Time_Seconds': apriori_time
    })
    
    comparison_data.append({
        'Algorithm': 'FP-Growth',
        'Support': support,
        'Itemsets_Count': len(fpgrowth_itemsets),
        'Time_Seconds': fpgrowth_time
    })

comparison_df = pd.DataFrame(comparison_data)

print("="*80)
print("ALGORITHM PERFORMANCE COMPARISON")
print("="*80)
print("\\n", comparison_df.to_string(index=False))

# Identify faster algorithm for each support
print("\\n\\nFaster Algorithm by Support Threshold:")
for support in support_values:
    apriori_time = comparison_df[
        (comparison_df['Algorithm'] == 'Apriori') & 
        (comparison_df['Support'] == support)
    ]['Time_Seconds'].values[0]
    
    fpgrowth_time = comparison_df[
        (comparison_df['Algorithm'] == 'FP-Growth') & 
        (comparison_df['Support'] == support)
    ]['Time_Seconds'].values[0]
    
    faster = 'Apriori' if apriori_time < fpgrowth_time else 'FP-Growth'
    speedup = max(apriori_time, fpgrowth_time) / min(apriori_time, fpgrowth_time)
    
    print(f"  Support {support:.2f}: {faster} ({speedup:.2f}x faster)")

print("\\n" + "="*80)

# Select best algorithm results (use FP-Growth with support=0.03 for demonstration)
selected_support = 0.03
frequent_itemsets, exec_time = fpgrowth_results[selected_support]

print(f"\\n\\n✓ Using FP-Growth results with support={selected_support} for rule generation")
print(f"  Frequent itemsets: {len(frequent_itemsets):,}")

# ----------------------------------------------------------------------------
# STEP 7: Generate and Filter Association Rules
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 7: GENERATE AND FILTER ASSOCIATION RULES")
print("#" * 80 + "\\n")

# Generate rules
rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)

# Filter rules
filtered_rules = filter_rules(rules, min_confidence=0.6, min_lift=1.2)

print(f"\\n✓ Generated {len(rules):,} rules, filtered to {len(filtered_rules):,} high-quality rules")

# ----------------------------------------------------------------------------
# STEP 8: Export Rules to CSV
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 8: EXPORT RULES TO CSV")
print("#" * 80 + "\\n")

export_rules_csv(filtered_rules, filename='association_rules.csv')

# ----------------------------------------------------------------------------
# STEP 9: Create and Export Network Visualizations
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 9: CREATE AND EXPORT NETWORK VISUALIZATIONS")
print("#" * 80 + "\\n")

# Calculate item frequencies for node sizing
item_frequencies = df_clean['Item'].value_counts()

# Create network graph
product_network = create_product_network(filtered_rules, item_frequencies)

# Export visualizations
export_network_png(product_network, filename='product_network.png', dpi=300)
export_network_html(product_network, filename='product_network.html')

# ----------------------------------------------------------------------------
# STEP 10: Generate Business Insights
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 10: GENERATE BUSINESS INSIGHTS")
print("#" * 80 + "\\n")

# Identify top rules
top_rules = identify_top_rules(filtered_rules, n=10)
print(f"✓ Identified top {len(top_rules)} rules by lift")

# Calculate AOV impact
rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=10.0)
print(f"✓ Calculated AOV impact for {len(rules_with_aov)} rules")

# Categorize by strength
rules_with_strength = categorize_rules_by_strength(rules_with_aov)
print(f"✓ Categorized rules by strength")

# Identify recurring products
recurring_products = identify_recurring_products(filtered_rules, min_lift=2.0)
print(f"✓ Identified {len(recurring_products)} recurring products in high-lift rules")

if recurring_products:
    print("\\nTop 5 Recurring Products:")
    for product, count in recurring_products[:5]:
        print(f"  - {product}: appears in {count} high-lift rules")

# Compile insights
insights = {
    'top_rules': top_rules,
    'aov_impact': rules_with_aov,
    'recurring_products': recurring_products,
    'strength_categories': rules_with_strength
}

# ----------------------------------------------------------------------------
# STEP 11: Generate and Export Business Report
# ----------------------------------------------------------------------------
print("\\n\\n" + "#" * 80)
print("# STEP 11: GENERATE AND EXPORT BUSINESS REPORT")
print("#" * 80 + "\\n")

# Generate report text
report_text = generate_business_report(filtered_rules, insights)

# Display report
print("\\n" + "="*80)
print("BUSINESS STRATEGY REPORT PREVIEW")
print("="*80)
print(report_text)

# Export to PDF
print("\\n\\n")
export_report_pdf(report_text, filename='business_strategy_report.pdf')

# ----------------------------------------------------------------------------
# PIPELINE COMPLETE
# ----------------------------------------------------------------------------
print("\\n\\n" + "="*80)
print("PIPELINE EXECUTION COMPLETE")
print("="*80)
print(f"\\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("\\nGenerated Outputs:")
print("  1. association_rules.csv - Filtered association rules")
print("  2. product_network.png - High-resolution network visualization")
print("  3. product_network.html - Interactive network visualization")
print("  4. business_strategy_report.pdf - Comprehensive business report")
print("\\n" + "="*80)
print("\\n✓ Market Basket Analysis pipeline executed successfully!")
print("="*80)"""

main_pipeline_cell = new_code_cell(main_pipeline_code)

# Add the new cells to the notebook
nb.cells.extend([
    main_flow_header,
    generate_data_cell,
    pipeline_header,
    main_pipeline_cell
])

# Write the updated notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)

print("✓ Successfully added main execution flow to notebook")
print(f"  Added 4 new cells")
print("  - Section header")
print("  - Synthetic data generation")
print("  - Pipeline execution header")
print("  - Complete pipeline execution")
