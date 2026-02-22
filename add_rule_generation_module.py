import json

# Read the notebook
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    notebook = json.load(f)

# Find the index where we need to insert the rule generation module
# It should be after "## 9. Rule Generation and Filtering" markdown cell
insert_index = None
for i, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'markdown' and '## 9. Rule Generation and Filtering' in ''.join(cell['source']):
        insert_index = i + 1
        break

if insert_index is None:
    print("Could not find insertion point")
    exit(1)

# Create the generate_rules function cell
generate_rules_cell = {
    "cell_type": "code",
    "execution_count": None,
    "metadata": {},
    "outputs": [],
    "source": [
        "def generate_rules(frequent_itemsets: pd.DataFrame, \n",
        "                   metric: str = \"confidence\", \n",
        "                   min_threshold: float = 0.1) -> pd.DataFrame:\n",
        "    \"\"\"\n",
        "    Generate association rules from frequent itemsets.\n",
        "    \n",
        "    This function uses the mlxtend library to generate association rules\n",
        "    and calculates support, confidence, and lift for each rule.\n",
        "    \n",
        "    Parameters:\n",
        "    -----------\n",
        "    frequent_itemsets : pd.DataFrame\n",
        "        DataFrame containing frequent itemsets with 'itemsets' and 'support' columns\n",
        "    metric : str, default='confidence'\n",
        "        Metric to use for filtering rules ('support', 'confidence', 'lift')\n",
        "    min_threshold : float, default=0.1\n",
        "        Minimum threshold value for the specified metric\n",
        "    \n",
        "    Returns:\n",
        "    --------\n",
        "    pd.DataFrame\n",
        "        DataFrame with columns:\n",
        "        - antecedents: Items in the 'if' part of the rule (frozenset)\n",
        "        - consequents: Items in the 'then' part of the rule (frozenset)\n",
        "        - support: P(A ∪ B) - probability of both antecedents and consequents\n",
        "        - confidence: P(B|A) - probability of consequents given antecedents\n",
        "        - lift: P(B|A) / P(B) - how much more likely consequents are given antecedents\n",
        "    \"\"\"\n",
        "    print(\"=\" * 60)\n",
        "    print(\"GENERATING ASSOCIATION RULES\")\n",
        "    print(\"=\" * 60)\n",
        "    \n",
        "    # Check if we have any frequent itemsets\n",
        "    if len(frequent_itemsets) == 0:\n",
        "        print(\"\\n⚠ No frequent itemsets provided. Cannot generate rules.\")\n",
        "        print(\"  Please run Apriori or FP-Growth first to find frequent itemsets.\")\n",
        "        print(\"\\n\" + \"=\" * 60)\n",
        "        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])\n",
        "    \n",
        "    # Check if we have itemsets of size > 1 (needed for rules)\n",
        "    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))\n",
        "    if itemset_sizes.max() < 2:\n",
        "        print(\"\\n⚠ All frequent itemsets have size 1. Cannot generate rules.\")\n",
        "        print(\"  Association rules require itemsets of size 2 or more.\")\n",
        "        print(\"  Consider lowering the support threshold to find larger itemsets.\")\n",
        "        print(\"\\n\" + \"=\" * 60)\n",
        "        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])\n",
        "    \n",
        "    print(f\"\\nInput: {len(frequent_itemsets):,} frequent itemsets\")\n",
        "    print(f\"Metric: {metric} (min_threshold={min_threshold})\")\n",
        "    \n",
        "    # Generate association rules using mlxtend\n",
        "    try:\n",
        "        rules = association_rules(frequent_itemsets, metric=metric, min_threshold=min_threshold)\n",
        "    except Exception as e:\n",
        "        print(f\"\\n✗ Error generating rules: {str(e)}\")\n",
        "        print(\"\\n\" + \"=\" * 60)\n",
        "        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])\n",
        "    \n",
        "    print(f\"\\nGenerated {len(rules):,} association rules\")\n",
        "    \n",
        "    if len(rules) > 0:\n",
        "        # Display statistics about the generated rules\n",
        "        print(f\"\\nRule Metrics Summary:\")\n",
        "        print(f\"\\nSupport:\")\n",
        "        print(f\"  - Min: {rules['support'].min():.4f}\")\n",
        "        print(f\"  - Max: {rules['support'].max():.4f}\")\n",
        "        print(f\"  - Mean: {rules['support'].mean():.4f}\")\n",
        "        print(f\"  - Median: {rules['support'].median():.4f}\")\n",
        "        \n",
        "        print(f\"\\nConfidence:\")\n",
        "        print(f\"  - Min: {rules['confidence'].min():.4f}\")\n",
        "        print(f\"  - Max: {rules['confidence'].max():.4f}\")\n",
        "        print(f\"  - Mean: {rules['confidence'].mean():.4f}\")\n",
        "        print(f\"  - Median: {rules['confidence'].median():.4f}\")\n",
        "        \n",
        "        print(f\"\\nLift:\")\n",
        "        print(f\"  - Min: {rules['lift'].min():.4f}\")\n",
        "        print(f\"  - Max: {rules['lift'].max():.4f}\")\n",
        "        print(f\"  - Mean: {rules['lift'].mean():.4f}\")\n",
        "        print(f\"  - Median: {rules['lift'].median():.4f}\")\n",
        "        \n",
        "        # Show sample rules\n",
        "        print(f\"\\nSample Rules (top 5 by lift):\")\n",
        "        top_rules = rules.nlargest(5, 'lift')\n",
        "        for idx, row in top_rules.iterrows():\n",
        "            antecedents = ', '.join(list(row['antecedents']))\n",
        "            consequents = ', '.join(list(row['consequents']))\n",
        "            print(f\"  {antecedents} → {consequents}\")\n",
        "            print(f\"    Support: {row['support']:.4f}, Confidence: {row['confidence']:.4f}, Lift: {row['lift']:.4f}\")\n",
        "    else:\n",
        "        print(\"\\n⚠ No rules generated with the given threshold.\")\n",
        "        print(f\"  Consider lowering the {metric} threshold.\")\n",
        "    \n",
        "    print(\"\\n\" + \"=\" * 60)\n",
        "    \n",
        "    return rules"
    ]
}

# Insert the cell
notebook['cells'].insert(insert_index, generate_rules_cell)

# Write the updated notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1)

print("✓ Successfully added generate_rules() function to notebook")
