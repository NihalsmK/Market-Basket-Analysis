"""
Script to add algorithm comparison cells to the notebook using text manipulation.
"""

# Read the notebook as text
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the new cells to insert
comparison_function = '''  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "def compare_algorithms(apriori_results: Dict, fpgrowth_results: Dict) -> pd.DataFrame:\\n",
    "    \\"\\"\\"\\n",
    "    Compare Apriori and FP-Growth algorithm performance across multiple support thresholds.\\n",
    "    \\n",
    "    Parameters:\\n",
    "    -----------\\n",
    "    apriori_results : Dict\\n",
    "        Dictionary with support values as keys and tuples of (itemsets_df, execution_time) as values\\n",
    "        Format: {support: (itemsets_df, time_seconds)}\\n",
    "    fpgrowth_results : Dict\\n",
    "        Dictionary with support values as keys and tuples of (itemsets_df, execution_time) as values\\n",
    "        Format: {support: (itemsets_df, time_seconds)}\\n",
    "    \\n",
    "    Returns:\\n",
    "    --------\\n",
    "    pd.DataFrame\\n",
    "        Comparison table with columns [Algorithm, Support, Itemsets_Count, Time_Seconds, Faster]\\n",
    "    \\"\\"\\"\\n",
    "    print(\\"=\\" * 60)\\n",
    "    print(\\"ALGORITHM PERFORMANCE COMPARISON\\")\\n",
    "    print(\\"=\\" * 60)\\n",
    "    \\n",
    "    # Collect comparison data\\n",
    "    comparison_data = []\\n",
    "    \\n",
    "    # Get all support values (should be the same for both algorithms)\\n",
    "    support_values = sorted(apriori_results.keys())\\n",
    "    \\n",
    "    for support in support_values:\\n",
    "        # Get Apriori results\\n",
    "        apriori_itemsets, apriori_time = apriori_results[support]\\n",
    "        apriori_count = len(apriori_itemsets)\\n",
    "        \\n",
    "        # Get FP-Growth results\\n",
    "        fpgrowth_itemsets, fpgrowth_time = fpgrowth_results[support]\\n",
    "        fpgrowth_count = len(fpgrowth_itemsets)\\n",
    "        \\n",
    "        # Determine which algorithm was faster\\n",
    "        faster_algorithm = 'Apriori' if apriori_time < fpgrowth_time else 'FP-Growth'\\n",
    "        \\n",
    "        # Add Apriori row\\n",
    "        comparison_data.append({\\n",
    "            'Algorithm': 'Apriori',\\n",
    "            'Support': support,\\n",
    "            'Itemsets_Count': apriori_count,\\n",
    "            'Time_Seconds': round(apriori_time, 4),  # Format to 4 decimal places\\n",
    "            'Faster': '✓' if faster_algorithm == 'Apriori' else ''\\n",
    "        })\\n",
    "        \\n",
    "        # Add FP-Growth row\\n",
    "        comparison_data.append({\\n",
    "            'Algorithm': 'FP-Growth',\\n",
    "            'Support': support,\\n",
    "            'Itemsets_Count': fpgrowth_count,\\n",
    "            'Time_Seconds': round(fpgrowth_time, 4),  # Format to 4 decimal places\\n",
    "            'Faster': '✓' if faster_algorithm == 'FP-Growth' else ''\\n",
    "        })\\n",
    "    \\n",
    "    # Create DataFrame\\n",
    "    comparison_df = pd.DataFrame(comparison_data)\\n",
    "    \\n",
    "    # Display the comparison table\\n",
    "    print(\\"\\\\nComparison Results:\\")\\n",
    "    print(\\"-\\" * 60)\\n",
    "    print(f\\"{'Algorithm':<12} {'Support':<10} {'Itemsets':<12} {'Time (s)':<12} {'Faster':<8}\\")\\n",
    "    print(\\"-\\" * 60)\\n",
    "    \\n",
    "    for _, row in comparison_df.iterrows():\\n",
    "        print(f\\"{row['Algorithm']:<12} {row['Support']:<10.2f} {row['Itemsets_Count']:<12,} \\"\\n",
    "              f\\"{row['Time_Seconds']:<12.4f} {row['Faster']:<8}\\")\\n",
    "    \\n",
    "    print(\\"-\\" * 60)\\n",
    "    \\n",
    "    # Print summary statistics\\n",
    "    print(\\"\\\\nSummary:\\")\\n",
    "    for support in support_values:\\n",
    "        apriori_time = comparison_df[(comparison_df['Algorithm'] == 'Apriori') & \\n",
    "                                      (comparison_df['Support'] == support)]['Time_Seconds'].values[0]\\n",
    "        fpgrowth_time = comparison_df[(comparison_df['Algorithm'] == 'FP-Growth') & \\n",
    "                                       (comparison_df['Support'] == support)]['Time_Seconds'].values[0]\\n",
    "        \\n",
    "        faster = 'Apriori' if apriori_time < fpgrowth_time else 'FP-Growth'\\n",
    "        speedup = max(apriori_time, fpgrowth_time) / min(apriori_time, fpgrowth_time)\\n",
    "        \\n",
    "        print(f\\"  Support {support:.2f}: {faster} was faster by {speedup:.2f}x\\")\\n",
    "    \\n",
    "    # Calculate overall winner\\n",
    "    apriori_wins = len(comparison_df[(comparison_df['Algorithm'] == 'Apriori') & \\n",
    "                                      (comparison_df['Faster'] == '✓')])\\n",
    "    fpgrowth_wins = len(comparison_df[(comparison_df['Algorithm'] == 'FP-Growth') & \\n",
    "                                       (comparison_df['Faster'] == '✓')])\\n",
    "    \\n",
    "    print(f\\"\\\\nOverall Performance:\\")\\n",
    "    print(f\\"  - Apriori was faster: {apriori_wins} time(s)\\")\\n",
    "    print(f\\"  - FP-Growth was faster: {fpgrowth_wins} time(s)\\")\\n",
    "    \\n",
    "    if apriori_wins > fpgrowth_wins:\\n",
    "        print(f\\"  - Winner: Apriori\\")\\n",
    "    elif fpgrowth_wins > apriori_wins:\\n",
    "        print(f\\"  - Winner: FP-Growth\\")\\n",
    "    else:\\n",
    "        print(f\\"  - Result: Tie\\")\\n",
    "    \\n",
    "    print(\\"\\\\n\\" + \\"=\\" * 60)\\n",
    "    \\n",
    "    return comparison_df"
   ]
  },'''

# Find the section 8 marker
section_8_marker = '''  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 8. Algorithm Performance Comparison"
   ]
  },'''

# Find the section 9 marker
section_9_marker = '''  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 9. Rule Generation and Filtering"
   ]
  },'''

# Check if the function already exists
if 'def compare_algorithms' in content:
    print("✓ compare_algorithms() function already exists in the notebook")
else:
    # Insert the new cell between section 8 and section 9
    content = content.replace(section_9_marker, comparison_function + '\n' + section_9_marker)
    
    # Write the updated notebook
    with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✓ Successfully added compare_algorithms() function to the notebook")
