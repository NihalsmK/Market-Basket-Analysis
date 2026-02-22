"""
Rule Generation Module for Market Basket Analysis

This module provides functions to generate association rules from frequent itemsets.
"""

import pandas as pd
from mlxtend.frequent_patterns import association_rules


def generate_rules(frequent_itemsets: pd.DataFrame, 
                   metric: str = "confidence", 
                   min_threshold: float = 0.1) -> pd.DataFrame:
    """
    Generate association rules from frequent itemsets.
    
    This function uses the mlxtend library to generate association rules
    and calculates support, confidence, and lift for each rule.
    
    Parameters:
    -----------
    frequent_itemsets : pd.DataFrame
        DataFrame containing frequent itemsets with 'itemsets' and 'support' columns
    metric : str, default='confidence'
        Metric to use for filtering rules ('support', 'confidence', 'lift')
    min_threshold : float, default=0.1
        Minimum threshold value for the specified metric
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with columns:
        - antecedents: Items in the 'if' part of the rule (frozenset)
        - consequents: Items in the 'then' part of the rule (frozenset)
        - support: P(A ∪ B) - probability of both antecedents and consequents
        - confidence: P(B|A) - probability of consequents given antecedents
        - lift: P(B|A) / P(B) - how much more likely consequents are given antecedents
    """
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("GENERATING ASSOCIATION RULES")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    
    # Check if we have any frequent itemsets
    if len(frequent_itemsets) == 0:
        try:
        try:
            print("\n⚠ No frequent itemsets provided. Cannot generate rules.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("  Please run Apriori or FP-Growth first to find frequent itemsets.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    # Check if we have itemsets of size > 1 (needed for rules)
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        try:
        try:
            print("\n⚠ All frequent itemsets have size 1. Cannot generate rules.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("  Association rules require itemsets of size 2 or more.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("  Consider lowering the support threshold to find larger itemsets.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    try:
        try:
            print(f"\nInput: {len(frequent_itemsets)
        except UnicodeEncodeError:
            pass:,} frequent itemsets")
    try:
        try:
            print(f"Metric: {metric} (min_threshold={min_threshold})
        except UnicodeEncodeError:
            pass")
    
    # Generate association rules using mlxtend
    try:
        rules = association_rules(frequent_itemsets, metric=metric, min_threshold=min_threshold)
    except Exception as e:
        try:
        try:
            print(f"\n✗ Error generating rules: {str(e)
        except UnicodeEncodeError:
            pass}")
        try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    try:
        try:
            print(f"\nGenerated {len(rules)
        except UnicodeEncodeError:
            pass:,} association rules")
    
    if len(rules) > 0:
        # Display statistics about the generated rules
        try:
        try:
            print(f"\nRule Metrics Summary:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"\nSupport:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Min: {rules['support'].min()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Max: {rules['support'].max()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Mean: {rules['support'].mean()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Median: {rules['support'].median()
        except UnicodeEncodeError:
            pass:.4f}")
        
        try:
        try:
            print(f"\nConfidence:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Min: {rules['confidence'].min()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Max: {rules['confidence'].max()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Mean: {rules['confidence'].mean()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Median: {rules['confidence'].median()
        except UnicodeEncodeError:
            pass:.4f}")
        
        try:
        try:
            print(f"\nLift:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Min: {rules['lift'].min()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Max: {rules['lift'].max()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Mean: {rules['lift'].mean()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Median: {rules['lift'].median()
        except UnicodeEncodeError:
            pass:.4f}")
        
        # Show sample rules
        try:
        try:
            print(f"\nSample Rules (top 5 by lift)
        except UnicodeEncodeError:
            pass:")
        top_rules = rules.nlargest(5, 'lift')
        for idx, row in top_rules.iterrows():
            antecedents = ', '.join(list(row['antecedents']))
            consequents = ', '.join(list(row['consequents']))
            try:
        try:
            print(f"  {antecedents} -> {consequents}")
        except UnicodeEncodeError:
            pass
            try:
        try:
            print(f"    Support: {row['support']:.4f}, Confidence: {row['confidence']:.4f}, Lift: {row['lift']:.4f}")
        except UnicodeEncodeError:
            pass
    else:
        try:
        try:
            print("\n⚠ No rules generated with the given threshold.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  Consider lowering the {metric} threshold.")
        except UnicodeEncodeError:
            pass
    
    try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
    
    return rules


def filter_rules(rules: pd.DataFrame, 
                 min_confidence: float = 0.6, 
                 min_lift: float = 1.2) -> pd.DataFrame:
    """
    Filter and rank association rules by quality metrics.
    
    This function filters rules based on confidence and lift thresholds,
    then sorts the remaining rules by lift in descending order.
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with 'confidence' and 'lift' columns
    min_confidence : float, default=0.6
        Minimum confidence threshold (rules with confidence <= threshold are removed)
    min_lift : float, default=1.2
        Minimum lift threshold (rules with lift <= threshold are removed)
    
    Returns:
    --------
    pd.DataFrame
        Filtered and sorted DataFrame containing only high-quality rules,
        sorted by lift in descending order
    """
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("FILTERING AND RANKING ASSOCIATION RULES")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    
    # Check if we have any rules
    if len(rules) == 0:
        try:
        try:
            print("\n⚠ No rules provided for filtering.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
        return rules
    
    # Log initial count
    initial_count = len(rules)
    try:
        try:
            print(f"\nInitial rules count: {initial_count:,}")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"\nFiltering criteria:")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Confidence > {min_confidence}")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Lift > {min_lift}")
        except UnicodeEncodeError:
            pass
    
    # Filter by confidence
    filtered_rules = rules[rules['confidence'] > min_confidence].copy()
    after_confidence = len(filtered_rules)
    removed_by_confidence = initial_count - after_confidence
    
    # Filter by lift
    filtered_rules = filtered_rules[filtered_rules['lift'] > min_lift].copy()
    after_lift = len(filtered_rules)
    removed_by_lift = after_confidence - after_lift
    
    # Sort by lift descending
    filtered_rules = filtered_rules.sort_values('lift', ascending=False).reset_index(drop=True)
    
    # Log filtering results
    try:
        try:
            print(f"\nFiltering results:")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Removed by confidence threshold: {removed_by_confidence:,} rules")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Removed by lift threshold: {removed_by_lift:,} rules")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Total removed: {initial_count - after_lift:,} rules")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print(f"  - Retained: {after_lift:,} rules ({100 * after_lift / initial_count:.1f}%)
        except UnicodeEncodeError:
            pass")
    
    if len(filtered_rules) > 0:
        try:
        try:
            print(f"\nFiltered rules statistics:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"\nConfidence:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Min: {filtered_rules['confidence'].min()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Max: {filtered_rules['confidence'].max()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Mean: {filtered_rules['confidence'].mean()
        except UnicodeEncodeError:
            pass:.4f}")
        
        try:
        try:
            print(f"\nLift:")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Min: {filtered_rules['lift'].min()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Max: {filtered_rules['lift'].max()
        except UnicodeEncodeError:
            pass:.4f}")
        try:
        try:
            print(f"  - Mean: {filtered_rules['lift'].mean()
        except UnicodeEncodeError:
            pass:.4f}")
        
        # Show top rules
        try:
        try:
            print(f"\nTop 5 rules by lift:")
        except UnicodeEncodeError:
            pass
        top_rules = filtered_rules.head(5)
        for idx, row in top_rules.iterrows():
            antecedents = ', '.join(list(row['antecedents']))
            consequents = ', '.join(list(row['consequents']))
            try:
        try:
            print(f"  {idx+1}. {antecedents} -> {consequents}")
        except UnicodeEncodeError:
            pass
            try:
        try:
            print(f"     Confidence: {row['confidence']:.4f}, Lift: {row['lift']:.4f}")
        except UnicodeEncodeError:
            pass
    else:
        try:
        try:
            print("\n⚠ No rules passed the filtering criteria.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  Consider lowering the confidence or lift thresholds.")
        except UnicodeEncodeError:
            pass
    
    try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
    
    return filtered_rules


def export_rules_csv(rules: pd.DataFrame, filename: str = "association_rules.csv") -> None:
    """
    Export association rules to CSV file with readable formatting.
    
    This function formats antecedents and consequents as readable comma-separated
    strings (converting from frozenset) and exports the rules to a CSV file.
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with 'antecedents', 'consequents',
        'support', 'confidence', and 'lift' columns
    filename : str, default='association_rules.csv'
        Name of the CSV file to create
    
    Returns:
    --------
    None
        Prints confirmation message with file path and rule count
    """
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("EXPORTING ASSOCIATION RULES TO CSV")
        except UnicodeEncodeError:
            pass
    try:
        try:
            print("=" * 60)
        except UnicodeEncodeError:
            pass
    
    # Check if we have any rules
    if len(rules) == 0:
        try:
        try:
            print("\n⚠ No rules provided for export.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("  Please generate and filter rules first.")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
        return
    
    try:
        try:
            print(f"\nExporting {len(rules)
        except UnicodeEncodeError:
            pass:,} rules to '{filename}'")
    
    # Create a copy to avoid modifying the original DataFrame
    export_df = rules.copy()
    
    # Format antecedents and consequents as readable strings
    # Convert frozenset to comma-separated string
    export_df['antecedents'] = export_df['antecedents'].apply(
        lambda x: ', '.join(sorted(list(x))) if isinstance(x, frozenset) else str(x)
    )
    export_df['consequents'] = export_df['consequents'].apply(
        lambda x: ', '.join(sorted(list(x))) if isinstance(x, frozenset) else str(x)
    )
    
    # Select only the required columns
    columns_to_export = ['antecedents', 'consequents', 'support', 'confidence', 'lift']
    export_df = export_df[columns_to_export]
    
    # Export to CSV
    try:
        export_df.to_csv(filename, index=False)
        try:
        try:
            print(f"\n✓ Successfully exported rules to '{filename}'")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - File path: {filename}")
        except UnicodeEncodeError:
            pass
        try:
        try:
            print(f"  - Rules exported: {len(rules)
        except UnicodeEncodeError:
            pass:,}")
        try:
        try:
            print(f"  - Columns: {', '.join(columns_to_export)
        except UnicodeEncodeError:
            pass}")
    except Exception as e:
        try:
        try:
            print(f"\n✗ Error exporting rules: {str(e)
        except UnicodeEncodeError:
            pass}")
        try:
        try:
            print("  Please check file permissions and path.")
        except UnicodeEncodeError:
            pass
    
    try:
        try:
            print("\n" + "=" * 60)
        except UnicodeEncodeError:
            pass
