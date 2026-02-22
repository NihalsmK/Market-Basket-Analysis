import json
import sys

try:
    # Read the notebook with error handling
    with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
        content = f.read()
        notebook = json.loads(content)
except json.JSONDecodeError as e:
    print(f"Error parsing JSON: {e}")
    print("Attempting to fix common JSON issues...")
    
    # Try to fix common issues
    content = content.replace('\r\n', '\n')  # Normalize line endings
    content = content.replace('\r', '\n')
    
    try:
        notebook = json.loads(content)
        print("Successfully parsed after fixing line endings")
    except json.JSONDecodeError as e2:
        print(f"Still failed: {e2}")
        print(f"Error at position {e2.pos}")
        print(f"Context: {content[max(0, e2.pos-50):e2.pos+50]}")
        sys.exit(1)

# Find the index where we need to insert the Apriori code
insert_index = None
for i, cell in enumerate(notebook['cells']):
    if cell['cell_type'] == 'markdown':
        source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
        if '## 6. Association Rule Mining - Apriori Algorithm' in source:
            insert_index = i + 1
            break

if insert_index is None:
    print("Could not find the Apriori section marker")
    sys.exit(1)

print(f"Found insertion point at index {insert_index}")

# Check if functions already exist
existing_functions = []
for cell in notebook['cells']:
    if cell['cell_type'] == 'code':
        source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
        if 'def run_apriori(' in source:
            existing_functions.append('run_apriori')
        if 'def run_apriori_multiple_supports(' in source:
            existing_functions.append('run_apriori_multiple_supports')

if existing_functions:
    print(f"Functions already exist: {existing_functions}")
    print("Skipping insertion")
    sys.exit(0)

# Define the new cells to insert
new_cells = [
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def run_apriori(onehot_df: pd.DataFrame, min_support: float) -> Tuple[pd.DataFrame, float]:\n",
            "    \"\"\"\n",
            "    Execute the Apriori algorithm to find frequent itemsets.\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    onehot_df : pd.DataFrame\n",
            "        One-hot encoded binary matrix where rows are transactions and columns are items\n",
            "    min_support : float\n",
            "        Minimum support threshold (0 to 1)\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    Tuple[pd.DataFrame, float]\n",
            "        - DataFrame containing frequent itemsets with their support values\n",
            "        - Execution time in seconds\n",
            "    \"\"\"\n",
            "    print(\"=\" * 60)\n",
            "    print(f\"RUNNING APRIORI ALGORITHM (min_support={min_support})\")\n",
            "    print(\"=\" * 60)\n",
            "    \n",
            "    # Measure execution time\n",
            "    start_time = time.time()\n",
            "    \n",
            "    # Run Apriori algorithm\n",
            "    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)\n",
            "    \n",
            "    # Calculate execution time\n",
            "    execution_time = time.time() - start_time\n",
            "    \n",
            "    print(f\"\\nExecution completed in {execution_time:.4f} seconds\")\n",
            "    print(f\"Number of frequent itemsets found: {len(frequent_itemsets):,}\")\n",
            "    \n",
            "    if len(frequent_itemsets) > 0:\n",
            "        print(f\"\\nSupport range:\")\n",
            "        print(f\"  - Minimum: {frequent_itemsets['support'].min():.4f}\")\n",
            "        print(f\"  - Maximum: {frequent_itemsets['support'].max():.4f}\")\n",
            "        print(f\"  - Average: {frequent_itemsets['support'].mean():.4f}\")\n",
            "        \n",
            "        # Show itemset size distribution\n",
            "        frequent_itemsets['length'] = frequent_itemsets['itemsets'].apply(lambda x: len(x))\n",
            "        print(f\"\\nItemset size distribution:\")\n",
            "        for size, count in frequent_itemsets['length'].value_counts().sort_index().items():\n",
            "            print(f\"  - Size {size}: {count:,} itemsets\")\n",
            "        \n",
            "        # Remove the temporary length column\n",
            "        frequent_itemsets = frequent_itemsets.drop('length', axis=1)\n",
            "        \n",
            "        print(f\"\\nSample frequent itemsets (first 5):\")\n",
            "        for idx, row in frequent_itemsets.head().iterrows():\n",
            "            items = ', '.join(list(row['itemsets']))\n",
            "            print(f\"  {items[:60]}{'...' if len(items) > 60 else ''} (support: {row['support']:.4f})\")\n",
            "    else:\n",
            "        print(\"\\n⚠ No frequent itemsets found with the given support threshold\")\n",
            "        print(\"  Consider lowering the min_support value\")\n",
            "    \n",
            "    print(\"\\n\" + \"=\" * 60)\n",
            "    \n",
            "    return frequent_itemsets, execution_time"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "def run_apriori_multiple_supports(onehot_df: pd.DataFrame, \n",
            "                                   support_values: List[float] = [0.01, 0.03, 0.05]) -> Dict:\n",
            "    \"\"\"\n",
            "    Execute Apriori algorithm with multiple support thresholds.\n",
            "    \n",
            "    Parameters:\n",
            "    -----------\n",
            "    onehot_df : pd.DataFrame\n",
            "        One-hot encoded binary matrix where rows are transactions and columns are items\n",
            "    support_values : List[float], default=[0.01, 0.03, 0.05]\n",
            "        List of minimum support thresholds to test\n",
            "    \n",
            "    Returns:\n",
            "    --------\n",
            "    Dict\n",
            "        Dictionary with support values as keys and tuples of (frequent_itemsets, execution_time) as values\n",
            "        Format: {support: (itemsets_df, time_seconds)}\n",
            "    \"\"\"\n",
            "    print(\"\\n\" + \"=\" * 60)\n",
            "    print(\"APRIORI ALGORITHM - MULTIPLE SUPPORT THRESHOLDS\")\n",
            "    print(\"=\" * 60)\n",
            "    print(f\"\\nTesting support values: {support_values}\")\n",
            "    print(f\"Dataset size: {len(onehot_df):,} transactions × {len(onehot_df.columns):,} items\")\n",
            "    print(\"\\n\" + \"=\" * 60)\n",
            "    \n",
            "    results = {}\n",
            "    \n",
            "    for support in support_values:\n",
            "        print(f\"\\n\\n{'='*60}\")\n",
            "        print(f\"Testing with min_support = {support}\")\n",
            "        print(f\"{'='*60}\")\n",
            "        \n",
            "        # Run Apriori for this support threshold\n",
            "        itemsets, exec_time = run_apriori(onehot_df, support)\n",
            "        \n",
            "        # Store results\n",
            "        results[support] = (itemsets, exec_time)\n",
            "    \n",
            "    # Print summary\n",
            "    print(\"\\n\\n\" + \"=\" * 60)\n",
            "    print(\"APRIORI RESULTS SUMMARY\")\n",
            "    print(\"=\" * 60)\n",
            "    print(f\"\\n{'Support':<12} {'Itemsets':<15} {'Time (s)':<12}\")\n",
            "    print(\"-\" * 60)\n",
            "    \n",
            "    for support in support_values:\n",
            "        itemsets, exec_time = results[support]\n",
            "        print(f\"{support:<12.2f} {len(itemsets):<15,} {exec_time:<12.4f}\")\n",
            "    \n",
            "    print(\"\\n\" + \"=\" * 60)\n",
            "    \n",
            "    return results"
        ]
    }
]

# Insert the new cells
for i, cell in enumerate(new_cells):
    notebook['cells'].insert(insert_index + i, cell)

# Write the updated notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8', newline='\n') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print(f"✓ Successfully added Apriori algorithm functions to the notebook")
print(f"  - Added {len(new_cells)} code cells")
print(f"  - Inserted at position {insert_index}")
