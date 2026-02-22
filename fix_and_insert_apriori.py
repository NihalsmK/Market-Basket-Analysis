import re

# Read the notebook as text
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the problematic section and fix it
# The issue is around line 624 where there's a missing closing bracket and quote
# Look for the pattern: return baskets\n\n\ndef create_onehot_matrix
pattern = r'(return baskets)\n\n\n(def create_onehot_matrix)'
replacement = r'\1"\n        ]\n    },\n    {\n        "cell_type": "code",\n        "execution_count": null,\n        "metadata": {},\n        "outputs": [],\n        "source": [\n            "\2'

content = re.sub(pattern, replacement, content)

# Write the fixed content
with open('market_basket_analysis_fixed.ipynb', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)

print("Fixed notebook saved as market_basket_analysis_fixed.ipynb")

# Now try to parse it
import json
try:
    with open('market_basket_analysis_fixed.ipynb', 'r', encoding='utf-8') as f:
        notebook = json.load(f)
    print("✓ Successfully parsed the fixed notebook")
    
    # Find the Apriori section
    insert_index = None
    for i, cell in enumerate(notebook['cells']):
        if cell['cell_type'] == 'markdown':
            source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
            if '## 6. Association Rule Mining - Apriori Algorithm' in source:
                insert_index = i + 1
                break
    
    if insert_index:
        print(f"Found insertion point at index {insert_index}")
        
        # Check if functions already exist
        has_run_apriori = False
        for cell in notebook['cells']:
            if cell['cell_type'] == 'code':
                source = ''.join(cell['source']) if isinstance(cell['source'], list) else cell['source']
                if 'def run_apriori(' in source:
                    has_run_apriori = True
                    break
        
        if not has_run_apriori:
            # Add the Apriori functions
            new_cells = [
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "def run_apriori(onehot_df: pd.DataFrame, min_support: float) -> Tuple[pd.DataFrame, float]:\\n",
                        "    \\\"\\\"\\\"\\n",
                        "    Execute the Apriori algorithm to find frequent itemsets.\\n",
                        "    \\n",
                        "    Parameters:\\n",
                        "    -----------\\n",
                        "    onehot_df : pd.DataFrame\\n",
                        "        One-hot encoded binary matrix where rows are transactions and columns are items\\n",
                        "    min_support : float\\n",
                        "        Minimum support threshold (0 to 1)\\n",
                        "    \\n",
                        "    Returns:\\n",
                        "    --------\\n",
                        "    Tuple[pd.DataFrame, float]\\n",
                        "        - DataFrame containing frequent itemsets with their support values\\n",
                        "        - Execution time in seconds\\n",
                        "    \\\"\\\"\\\"\\n",
                        "    print(\\\"=\\\" * 60)\\n",
                        "    print(f\\\"RUNNING APRIORI ALGORITHM (min_support={min_support})\\\")\\n",
                        "    print(\\\"=\\\" * 60)\\n",
                        "    \\n",
                        "    # Measure execution time\\n",
                        "    start_time = time.time()\\n",
                        "    \\n",
                        "    # Run Apriori algorithm\\n",
                        "    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)\\n",
                        "    \\n",
                        "    # Calculate execution time\\n",
                        "    execution_time = time.time() - start_time\\n",
                        "    \\n",
                        "    print(f\\\"\\\\nExecution completed in {execution_time:.4f} seconds\\\")\\n",
                        "    print(f\\\"Number of frequent itemsets found: {len(frequent_itemsets):,}\\\")\\n",
                        "    \\n",
                        "    if len(frequent_itemsets) > 0:\\n",
                        "        print(f\\\"\\\\nSupport range:\\\")\\n",
                        "        print(f\\\"  - Minimum: {frequent_itemsets['support'].min():.4f}\\\")\\n",
                        "        print(f\\\"  - Maximum: {frequent_itemsets['support'].max():.4f}\\\")\\n",
                        "        print(f\\\"  - Average: {frequent_itemsets['support'].mean():.4f}\\\")\\n",
                        "        \\n",
                        "        # Show itemset size distribution\\n",
                        "        frequent_itemsets['length'] = frequent_itemsets['itemsets'].apply(lambda x: len(x))\\n",
                        "        print(f\\\"\\\\nItemset size distribution:\\\")\\n",
                        "        for size, count in frequent_itemsets['length'].value_counts().sort_index().items():\\n",
                        "            print(f\\\"  - Size {size}: {count:,} itemsets\\\")\\n",
                        "        \\n",
                        "        # Remove the temporary length column\\n",
                        "        frequent_itemsets = frequent_itemsets.drop('length', axis=1)\\n",
                        "        \\n",
                        "        print(f\\\"\\\\nSample frequent itemsets (first 5):\\\")\\n",
                        "        for idx, row in frequent_itemsets.head().iterrows():\\n",
                        "            items = ', '.join(list(row['itemsets']))\\n",
                        "            print(f\\\"  {items[:60]}{'...' if len(items) > 60 else ''} (support: {row['support']:.4f})\\\")\\n",
                        "    else:\\n",
                        "        print(\\\"\\\\n⚠ No frequent itemsets found with the given support threshold\\\")\\n",
                        "        print(\\\"  Consider lowering the min_support value\\\")\\n",
                        "    \\n",
                        "    print(\\\"\\\\n\\\" + \\\"=\\\" * 60)\\n",
                        "    \\n",
                        "    return frequent_itemsets, execution_time"
                    ]
                },
                {
                    "cell_type": "code",
                    "execution_count": None,
                    "metadata": {},
                    "outputs": [],
                    "source": [
                        "def run_apriori_multiple_supports(onehot_df: pd.DataFrame, \\n",
                        "                                   support_values: List[float] = [0.01, 0.03, 0.05]) -> Dict:\\n",
                        "    \\\"\\\"\\\"\\n",
                        "    Execute Apriori algorithm with multiple support thresholds.\\n",
                        "    \\n",
                        "    Parameters:\\n",
                        "    -----------\\n",
                        "    onehot_df : pd.DataFrame\\n",
                        "        One-hot encoded binary matrix where rows are transactions and columns are items\\n",
                        "    support_values : List[float], default=[0.01, 0.03, 0.05]\\n",
                        "        List of minimum support thresholds to test\\n",
                        "    \\n",
                        "    Returns:\\n",
                        "    --------\\n",
                        "    Dict\\n",
                        "        Dictionary with support values as keys and tuples of (frequent_itemsets, execution_time) as values\\n",
                        "        Format: {support: (itemsets_df, time_seconds)}\\n",
                        "    \\\"\\\"\\\"\\n",
                        "    print(\\\"\\\\n\\\" + \\\"=\\\" * 60)\\n",
                        "    print(\\\"APRIORI ALGORITHM - MULTIPLE SUPPORT THRESHOLDS\\\")\\n",
                        "    print(\\\"=\\\" * 60)\\n",
                        "    print(f\\\"\\\\nTesting support values: {support_values}\\\")\\n",
                        "    print(f\\\"Dataset size: {len(onehot_df):,} transactions × {len(onehot_df.columns):,} items\\\")\\n",
                        "    print(\\\"\\\\n\\\" + \\\"=\\\" * 60)\\n",
                        "    \\n",
                        "    results = {}\\n",
                        "    \\n",
                        "    for support in support_values:\\n",
                        "    print(f\\\"\\\\n\\\\n{'='*60}\\\")\\n",
                        "        print(f\\\"Testing with min_support = {support}\\\")\\n",
                        "        print(f\\\"{'='*60}\\\")\\n",
                        "        \\n",
                        "        # Run Apriori for this support threshold\\n",
                        "        itemsets, exec_time = run_apriori(onehot_df, support)\\n",
                        "        \\n",
                        "        # Store results\\n",
                        "        results[support] = (itemsets, exec_time)\\n",
                        "    \\n",
                        "    # Print summary\\n",
                        "    print(\\\"\\\\n\\\\n\\\" + \\\"=\\\" * 60)\\n",
                        "    print(\\\"APRIORI RESULTS SUMMARY\\\")\\n",
                        "    print(\\\"=\\\" * 60)\\n",
                        "    print(f\\\"\\\\n{'Support':<12} {'Itemsets':<15} {'Time (s)':<12}\\\")\\n",
                        "    print(\\\"-\\\" * 60)\\n",
                        "    \\n",
                        "    for support in support_values:\\n",
                        "        itemsets, exec_time = results[support]\\n",
                        "        print(f\\\"{support:<12.2f} {len(itemsets):<15,} {exec_time:<12.4f}\\\")\\n",
                        "    \\n",
                        "    print(\\\"\\\\n\\\" + \\\"=\\\" * 60)\\n",
                        "    \\n",
                        "    return results"
                    ]
                }
            ]
            
            for i, cell in enumerate(new_cells):
                notebook['cells'].insert(insert_index + i, cell)
            
            # Save the updated notebook
            with open('market_basket_analysis.ipynb', 'w', encoding='utf-8', newline='\n') as f:
                json.dump(notebook, f, indent=1, ensure_ascii=False)
            
            print(f"✓ Successfully added Apriori functions at position {insert_index}")
        else:
            print("Apriori functions already exist")
    else:
        print("Could not find Apriori section")
        
except json.JSONDecodeError as e:
    print(f"Still has JSON error: {e}")
