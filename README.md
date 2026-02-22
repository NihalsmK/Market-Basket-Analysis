# Market Basket Analysis System

A comprehensive Python-based system for analyzing retail transaction data to identify product associations and generate actionable business insights for upselling and cross-selling opportunities.

## Overview

This system implements an end-to-end Market Basket Analysis pipeline that:
- Processes raw transactional data from CSV files
- Applies association rule mining algorithms (Apriori and FP-Growth)
- Generates actionable business insights and recommendations
- Produces visualizations and comprehensive reports for stakeholders

## Features

### Data Processing
- **Automated Data Validation**: Validates required columns and data types
- **Intelligent Cleaning**: Removes cancelled transactions, null values, and invalid quantities
- **Flexible Transformation**: Converts data to basket format and one-hot encoded matrices

### Association Mining
- **Dual Algorithm Support**: Implements both Apriori and FP-Growth algorithms
- **Performance Comparison**: Benchmarks algorithm execution times
- **Multiple Support Thresholds**: Tests various support values (0.01, 0.03, 0.05)

### Rule Generation & Filtering
- **Comprehensive Metrics**: Calculates support, confidence, and lift for each rule
- **Quality Filtering**: Filters rules by confidence (>0.6) and lift (>1.2)
- **Ranked Output**: Sorts rules by lift in descending order

### Visualization
- **Network Graphs**: Creates directed graphs showing product relationships
- **High-Resolution PNG**: Exports publication-quality images (300+ DPI)
- **Interactive HTML**: Generates zoomable, pannable network visualizations

### Business Intelligence
- **Top Rules Identification**: Highlights strongest product associations
- **AOV Impact Analysis**: Estimates potential revenue increase per transaction
- **Strength Categorization**: Classifies rules as strong, moderate, or weak
- **Recurring Product Detection**: Identifies key products for cross-selling

### Reporting
- **Automated Recommendations**: Generates 5+ bundle, 3+ layout, 3+ promotion, and 3+ cross-selling strategies
- **Executive Summary**: Creates non-technical explanations of findings
- **Professional PDF Export**: Produces formatted business strategy reports

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Required Packages
```bash
pip install -r requirements.txt
```

Key dependencies:
- pandas >= 1.3.0
- numpy >= 1.21.0
- mlxtend >= 0.19.0
- matplotlib >= 3.4.0
- seaborn >= 0.11.0
- networkx >= 2.6.0
- pyvis >= 0.2.0
- reportlab >= 3.6.0
- hypothesis >= 6.0.0 (for property-based testing)

## Quick Start

### 1. Prepare Your Data

Create a CSV file with these required columns:
- `TransactionID`: Unique transaction identifier
- `Item`: Product name or SKU
- `Quantity`: Number of items (must be > 0)
- `InvoiceDate`: Transaction date
- `CancelledFlag`: Boolean (True/False)

### 2. Run the Pipeline

```python
import pandas as pd
from mlxtend.frequent_patterns import fpgrowth
from mlxtend.preprocessing import TransactionEncoder
from rule_generation import generate_rules, filter_rules, export_rules_csv
from business_insights import identify_top_rules, calculate_aov_impact
from network_visualization import create_product_network, export_network_png
from report_generation import generate_business_report, export_report_pdf

# Load and clean data
df = pd.read_csv('transactions.csv')
df_clean = df[
    (df['CancelledFlag'] == False) &
    (df['Item'].notnull()) &
    (df['Quantity'] > 0)
]

# Transform to one-hot matrix
baskets = df_clean.groupby('TransactionID')['Item'].apply(list).tolist()
te = TransactionEncoder()
onehot_df = pd.DataFrame(
    te.fit(baskets).transform(baskets),
    columns=te.columns_
).astype(int)

# Mine frequent itemsets
frequent_itemsets = fpgrowth(onehot_df, min_support=0.03, use_colnames=True)

# Generate and filter rules
rules = generate_rules(frequent_itemsets)
filtered_rules = filter_rules(rules, min_confidence=0.6, min_lift=1.2)

# Create visualizations
item_frequencies = df_clean['Item'].value_counts()
network = create_product_network(filtered_rules, item_frequencies)
export_network_png(network, 'product_network.png')

# Generate business report
top_rules = identify_top_rules(filtered_rules, n=10)
rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=10.0)
insights = {'top_rules': top_rules, 'aov_impact': rules_with_aov}
report = generate_business_report(filtered_rules, insights)
export_report_pdf(report, 'business_strategy_report.pdf')
```

### 3. Review Outputs

The pipeline generates:
- `association_rules.csv` - Filtered association rules
- `product_network.png` - Network visualization
- `product_network.html` - Interactive visualization
- `business_strategy_report.pdf` - Business recommendations

## Project Structure

```
.
├── .kiro/
│   └── specs/
│       └── market-basket-analysis/
│           ├── requirements.md      # Formal requirements (EARS format)
│           ├── design.md            # System design & architecture
│           └── tasks.md             # Implementation task list
├── rule_generation.py               # Rule generation & filtering
├── business_insights.py             # Business analysis functions
├── network_visualization.py         # Graph creation & export
├── report_generation.py             # Report generation & PDF export
├── test_*.py                        # Unit and property-based tests
├── requirements.txt                 # Python dependencies
├── MAIN_EXECUTION_GUIDE.md          # Detailed execution guide
└── README.md                        # This file
```

## Module Documentation

### rule_generation.py
Handles association rule generation and filtering.

**Functions:**
- `generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)` - Generate rules from itemsets
- `filter_rules(rules, min_confidence=0.6, min_lift=1.2)` - Filter by quality metrics
- `export_rules_csv(rules, filename='association_rules.csv')` - Export to CSV

### business_insights.py
Analyzes rules to extract business insights.

**Functions:**
- `identify_top_rules(rules, n=10)` - Get top N rules by lift
- `calculate_aov_impact(rules, avg_item_price=10.0)` - Calculate AOV impact
- `categorize_rules_by_strength(rules)` - Categorize by lift value
- `identify_recurring_products(rules, min_lift=2.0)` - Find recurring products

### network_visualization.py
Creates and exports product relationship networks.

**Functions:**
- `create_product_network(rules, item_frequencies)` - Build NetworkX graph
- `export_network_png(graph, filename, dpi=300)` - Export PNG image
- `export_network_html(graph, filename)` - Export interactive HTML

### report_generation.py
Generates business recommendations and reports.

**Functions:**
- `create_recommendations(rules, insights)` - Generate recommendations
- `generate_business_report(rules, insights)` - Create report text
- `export_report_pdf(report_text, filename)` - Export formatted PDF

## Testing

The system includes comprehensive test coverage:

### Unit Tests
Test specific functionality with known inputs:
```bash
python -m pytest test_data_loading.py
python -m pytest test_data_transformation.py
python -m pytest test_rule_generation.py
```

### Property-Based Tests
Verify universal properties across randomized inputs:
```bash
python -m pytest test_apriori.py
python -m pytest test_fpgrowth.py
python -m pytest test_network_visualization.py
```

### Run All Tests
```bash
python run_pipeline_tests.py
```

## Configuration

### Adjust Support Thresholds
Lower support finds more patterns but takes longer:
```python
frequent_itemsets = fpgrowth(onehot_df, min_support=0.01, use_colnames=True)
```

### Customize Filtering
More strict filtering for higher quality rules:
```python
filtered_rules = filter_rules(rules, min_confidence=0.7, min_lift=1.5)
```

### Set Average Item Price
Use actual prices for accurate AOV calculations:
```python
avg_price = df_clean['Price'].mean()
rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=avg_price)
```

## Performance Optimization

1. **Use FP-Growth** - Faster than Apriori on large datasets
2. **Start with higher support** - Begin with 0.05, decrease if needed
3. **Filter early** - Reduce rules before visualization
4. **Sample large datasets** - Use subset for initial exploration

## Business Applications

### Product Bundling
Create bundles based on high-confidence associations:
- "Milk + Cereal" bundle (confidence: 80%, lift: 2.5)
- "Bread + Butter" combo (confidence: 75%, lift: 2.2)

### Store Layout Optimization
Place associated products near each other:
- Position eggs near bacon (lift: 3.1)
- Place pasta near tomatoes (lift: 2.8)

### Promotional Strategies
Design targeted promotions:
- "Buy Coffee, Get 20% off Sugar"
- "Purchase Chips, Get Soda at Half Price"

### Cross-Selling Training
Train staff on product associations:
- Suggest butter when customers buy bread
- Recommend cereal when customers purchase milk

## Troubleshooting

### No Rules Generated
- **Solution**: Lower support threshold to 0.01 or 0.005
- **Check**: Ensure minimum 100 transactions in dataset
- **Verify**: Data quality (not too many cancelled transactions)

### Too Many Rules
- **Solution**: Increase support threshold to 0.05 or higher
- **Filter**: Use stricter confidence (0.7+) and lift (1.5+) thresholds
- **Focus**: Analyze only top 20-50 rules by lift

### Memory Issues
- **Solution**: Sample dataset (use 10,000-50,000 transactions)
- **Optimize**: Increase support threshold
- **Filter**: Remove low-frequency items before mining

### Visualization Problems
- **Solution**: Limit to top 20-30 rules before creating network
- **Adjust**: Reduce node sizes and edge widths in code
- **Alternative**: Use HTML visualization for better interactivity

## Contributing

This project follows a spec-driven development methodology:

1. Review requirements in `.kiro/specs/market-basket-analysis/requirements.md`
2. Check design document in `.kiro/specs/market-basket-analysis/design.md`
3. Follow task list in `.kiro/specs/market-basket-analysis/tasks.md`
4. Write property-based tests for new features
5. Update documentation

## License

This project is provided as-is for educational and commercial use.

## References

- **Association Rule Mining**: Agrawal, R., & Srikant, R. (1994). Fast algorithms for mining association rules.
- **FP-Growth Algorithm**: Han, J., Pei, J., & Yin, Y. (2000). Mining frequent patterns without candidate generation.
- **mlxtend Library**: Raschka, S. (2018). MLxtend: Providing machine learning and data science utilities.

## Support

For detailed execution instructions, see `MAIN_EXECUTION_GUIDE.md`.

For questions or issues:
- Review the design document for architecture details
- Check test files for usage examples
- Consult the requirements document for feature specifications

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: Production Ready
