"""
Script to insert business insights functions into the notebook.
This script reads the notebook, finds the right location, and inserts the cells.
"""

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell

# Read the notebook
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    nb = nbformat.read(f, as_version=4)

# Find the Business Insights Analysis section
business_insights_idx = None
for i, cell in enumerate(nb.cells):
    if cell.cell_type == 'markdown' and '## 12. Business Insights Analysis' in cell.source:
        business_insights_idx = i
        break

if business_insights_idx is None:
    print("Could not find Business Insights Analysis section")
    exit(1)

# Create the code cells
code_cells = [
    new_code_cell("""def identify_top_rules(rules: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    \"\"\"
    Identify the top N association rules by lift value.
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with at least a 'lift' column
    n : int, optional
        Number of top rules to return (default: 10)
    
    Returns:
    --------
    pd.DataFrame
        Top N rules sorted by lift in descending order
    \"\"\"
    if rules.empty:
        return rules
    
    # Sort by lift descending and take top n
    top_rules = rules.nlargest(n, 'lift')
    
    return top_rules

print('identify_top_rules function defined')"""),
    
    new_code_cell("""def calculate_aov_impact(rules: pd.DataFrame, avg_item_price: float = 10.0) -> pd.DataFrame:
    \"\"\"
    Calculate the potential impact on Average Order Value (AOV) for each rule.
    
    The AOV impact is estimated as:
    AOV_impact = confidence * avg_item_price * number_of_consequent_items
    
    This represents the expected additional revenue per transaction when the
    antecedent items are purchased.
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with 'confidence' and 'consequents' columns
    avg_item_price : float, optional
        Average price per item (default: 10.0)
    
    Returns:
    --------
    pd.DataFrame
        Rules DataFrame with added 'AOV_impact' column
    \"\"\"
    if rules.empty:
        return rules
    
    # Create a copy to avoid modifying the original
    rules_with_impact = rules.copy()
    
    # Calculate AOV impact: confidence * avg_price * number of consequent items
    rules_with_impact['AOV_impact'] = rules_with_impact.apply(
        lambda row: row['confidence'] * avg_item_price * len(row['consequents']),
        axis=1
    )
    
    return rules_with_impact

print('calculate_aov_impact function defined')"""),
    
    new_code_cell("""def categorize_rules_by_strength(rules: pd.DataFrame) -> pd.DataFrame:
    \"\"\"
    Categorize association rules by relationship strength based on lift values.
    
    Categories:
    - Strong: lift > 3.0
    - Moderate: 1.5 <= lift <= 3.0
    - Weak: lift < 1.5
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with a 'lift' column
    
    Returns:
    --------
    pd.DataFrame
        Rules DataFrame with added 'strength_category' column
    \"\"\"
    if rules.empty:
        return rules
    
    # Create a copy to avoid modifying the original
    rules_with_strength = rules.copy()
    
    # Categorize based on lift value
    def categorize_lift(lift_value):
        if lift_value > 3.0:
            return 'Strong'
        elif lift_value >= 1.5:
            return 'Moderate'
        else:
            return 'Weak'
    
    rules_with_strength['strength_category'] = rules_with_strength['lift'].apply(categorize_lift)
    
    return rules_with_strength

print('categorize_rules_by_strength function defined')"""),
    
    new_code_cell("""def identify_recurring_products(rules: pd.DataFrame, min_lift: float = 2.0) -> List[Tuple[str, int]]:
    \"\"\"
    Identify products that appear frequently in high-lift association rules.
    
    This function finds products that appear in multiple rules with lift above
    the specified threshold, indicating they are key products for cross-selling.
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with 'lift', 'antecedents', and 'consequents' columns
    min_lift : float, optional
        Minimum lift threshold for considering a rule as "high-lift" (default: 2.0)
    
    Returns:
    --------
    List[Tuple[str, int]]
        List of (product, occurrence_count) tuples sorted by occurrence count descending
    \"\"\"
    if rules.empty:
        return []
    
    # Filter for high-lift rules
    high_lift_rules = rules[rules['lift'] >= min_lift]
    
    if high_lift_rules.empty:
        return []
    
    # Count product occurrences across all high-lift rules
    product_counts = {}
    
    for _, row in high_lift_rules.iterrows():
        # Extract products from antecedents
        for product in row['antecedents']:
            product_counts[product] = product_counts.get(product, 0) + 1
        
        # Extract products from consequents
        for product in row['consequents']:
            product_counts[product] = product_counts.get(product, 0) + 1
    
    # Sort by occurrence count descending
    recurring_products = sorted(product_counts.items(), key=lambda x: x[1], reverse=True)
    
    return recurring_products

print('identify_recurring_products function defined')""")
]

# Insert the cells after the Business Insights Analysis header
for i, cell in enumerate(code_cells):
    nb.cells.insert(business_insights_idx + 1 + i, cell)

# Write the updated notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
    nbformat.write(nb, f)

print(f"Successfully added {len(code_cells)} cells to the Business Insights Analysis section")
