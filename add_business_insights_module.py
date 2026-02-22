"""
Script to add Business Insights Analysis module to the Jupyter notebook.
"""

import json

# Read the notebook
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Find the Business Insights Analysis section
business_insights_idx = None
for i, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'markdown' and '## 12. Business Insights Analysis' in ''.join(cell['source']):
        business_insights_idx = i
        break

if business_insights_idx is None:
    print("Could not find Business Insights Analysis section")
    exit(1)

# Create the cells to insert
cells_to_insert = [
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def identify_top_rules(rules: pd.DataFrame, n: int = 10) -> pd.DataFrame:\n",
            "    \"\"\"\n",
            "    Identify the top N association rules by lift value.\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    rules : pd.DataFrame\n",
            "        DataFrame containing association rules with at least a 'lift' column\n",
            "    n : int, optional\n",
            "        Number of top rules to return (default: 10)\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    pd.DataFrame\n",
            "        Top N rules sorted by lift in descending order\n",
            "    \"\"\"\n",
            "    if rules.empty:\n",
            "        return rules\n",
            "    \n",
            "    # Sort by lift descending and take top n\n",
            "    top_rules = rules.nlargest(n, 'lift')\n",
            "    \n",
            "    return top_rules\n",
            "\n",
            "print('identify_top_rules function defined')"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def calculate_aov_impact(rules: pd.DataFrame, avg_item_price: float = 10.0) -> pd.DataFrame:\n",
            "    \"\"\"\n",
            "    Calculate the potential impact on Average Order Value (AOV) for each rule.\n",
            "    \n",
            "    The AOV impact is estimated as:\n",
            "    AOV_impact = confidence * avg_item_price * number_of_consequent_items\n",
            "    \n",
            "    This represents the expected additional revenue per transaction when the\n",
            "    antecedent items are purchased.\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    rules : pd.DataFrame\n",
            "        DataFrame containing association rules with 'confidence' and 'consequents' columns\n",
            "    avg_item_price : float, optional\n",
            "        Average price per item (default: 10.0)\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    pd.DataFrame\n",
            "        Rules DataFrame with added 'AOV_impact' column\n",
            "    \"\"\"\n",
            "    if rules.empty:\n",
            "        return rules\n",
            "    \n",
            "    # Create a copy to avoid modifying the original\n",
            "    rules_with_impact = rules.copy()\n",
            "    \n",
            "    # Calculate AOV impact: confidence * avg_price * number of consequent items\n",
            "    rules_with_impact['AOV_impact'] = rules_with_impact.apply(\n",
            "        lambda row: row['confidence'] * avg_item_price * len(row['consequents']),\n",
            "        axis=1\n",
            "    )\n",
            "    \n",
            "    return rules_with_impact\n",
            "\n",
            "print('calculate_aov_impact function defined')"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def categorize_rules_by_strength(rules: pd.DataFrame) -> pd.DataFrame:\n",
            "    \"\"\"\n",
            "    Categorize association rules by relationship strength based on lift values.\n",
            "    \n",
            "    Categories:\n",
            "    - Strong: lift > 3.0\n",
            "    - Moderate: 1.5 <= lift <= 3.0\n",
            "    - Weak: lift < 1.5\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    rules : pd.DataFrame\n",
            "        DataFrame containing association rules with a 'lift' column\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    pd.DataFrame\n",
            "        Rules DataFrame with added 'strength_category' column\n",
            "    \"\"\"\n",
            "    if rules.empty:\n",
            "        return rules\n",
            "    \n",
            "    # Create a copy to avoid modifying the original\n",
            "    rules_with_strength = rules.copy()\n",
            "    \n",
            "    # Categorize based on lift value\n",
            "    def categorize_lift(lift_value):\n",
            "        if lift_value > 3.0:\n",
            "            return 'Strong'\n",
            "        elif lift_value >= 1.5:\n",
            "            return 'Moderate'\n",
            "        else:\n",
            "            return 'Weak'\n",
            "    \n",
            "    rules_with_strength['strength_category'] = rules_with_strength['lift'].apply(categorize_lift)\n",
            "    \n",
            "    return rules_with_strength\n",
            "\n",
            "print('categorize_rules_by_strength function defined')"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def identify_recurring_products(rules: pd.DataFrame, min_lift: float = 2.0) -> List[Tuple[str, int]]:\n",
            "    \"\"\"\n",
            "    Identify products that appear frequently in high-lift association rules.\n",
            "    \n",
            "    This function finds products that appear in multiple rules with lift above\n",
            "    the specified threshold, indicating they are key products for cross-selling.\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    rules : pd.DataFrame\n",
            "        DataFrame containing association rules with 'lift', 'antecedents', and 'consequents' columns\n",
            "    min_lift : float, optional\n",
            "        Minimum lift threshold for considering a rule as \"high-lift\" (default: 2.0)\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    List[Tuple[str, int]]\n",
            "        List of (product, occurrence_count) tuples sorted by occurrence count descending\n",
            "    \"\"\"\n",
            "    if rules.empty:\n",
            "        return []\n",
            "    \n",
            "    # Filter for high-lift rules\n",
            "    high_lift_rules = rules[rules['lift'] >= min_lift]\n",
            "    \n",
            "    if high_lift_rules.empty:\n",
            "        return []\n",
            "    \n",
            "    # Count product occurrences across all high-lift rules\n",
            "    product_counts = {}\n",
            "    \n",
            "    for _, row in high_lift_rules.iterrows():\n",
            "        # Extract products from antecedents\n",
            "        for product in row['antecedents']:\n",
            "            product_counts[product] = product_counts.get(product, 0) + 1\n",
            "        \n",
            "        # Extract products from consequents\n",
            "        for product in row['consequents']:\n",
            "            product_counts[product] = product_counts.get(product, 0) + 1\n",
            "    \n",
            "    # Sort by occurrence count descending\n",
            "    recurring_products = sorted(product_counts.items(), key=lambda x: x[1], reverse=True)\n",
            "    \n",
            "    return recurring_products\n",
            "\n",
            "print('identify_recurring_products function defined')"
        ]
    }
]

# Insert the cells after the Business Insights Analysis header
for i, cell in enumerate(cells_to_insert):
    notebook['cells'].insert(business_insights_idx + 1 + i, cell)

# Write the updated notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1)

print(f"Successfully added {len(cells_to_insert)} cells to the Business Insights Analysis section")
