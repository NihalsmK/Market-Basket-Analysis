"""
Rule Generation Module for Market Basket Analysis

This module provides functions to generate association rules from frequent itemsets.
"""

import pandas as pd
from mlxtend.frequent_patterns import association_rules


def safe_print(msg):
    """Print with Unicode fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        ascii_msg = msg.encode('ascii', 'replace').decode('ascii')
        print(ascii_msg)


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
    safe_print("=" * 60)
    safe_print("GENERATING ASSOCIATION RULES")
    safe_print("=" * 60)
    
    # Check if we have any frequent itemsets
    if len(frequent_itemsets) == 0:
        safe_print("\n⚠ No frequent itemsets provided. Cannot generate rules.")
        safe_print("  Please run Apriori or FP-Growth first to find frequent itemsets.")
        safe_print("\n" + "=" * 60)
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    # Check if we have itemsets of size > 1 (needed for rules)
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        safe_print("\n⚠ All frequent itemsets have size 1. Cannot generate rules.")
        safe_print("  Association rules require itemsets of size 2 or more.")
        safe_print("  Consider lowering the support threshold to find larger itemsets.")
        safe_print("\n" + "=" * 60)
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    safe_print(f"\nInput: {len(frequent_itemsets):,} frequent itemsets")
    safe_print(f"Metric: {metric} (min_threshold={min_threshold})")
    
    # Generate association rules using mlxtend
    try:
        rules = association_rules(frequent_itemsets, metric=metric, min_threshold=min_threshold)
    except Exception as e:
        safe_print(f"\n✗ Error generating rules: {str(e)}")
        safe_print("\n" + "=" * 60)
        return pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    
    safe_print(f"\nGenerated {len(rules):,} association rules")
    
    if len(rules) > 0:
        # Display statistics about the generated rules
        safe_print(f"\nRule Metrics Summary:")
        safe_print(f"\nSupport:")
        safe_print(f"  - Min: {rules['support'].min():.4f}")
        safe_print(f"  - Max: {rules['support'].max():.4f}")
        safe_print(f"  - Mean: {rules['support'].mean():.4f}")
        safe_print(f"  - Median: {rules['support'].median():.4f}")
        
        safe_print(f"\nConfidence:")
        safe_print(f"  - Min: {rules['confidence'].min():.4f}")
        safe_print(f"  - Max: {rules['confidence'].max():.4f}")
        safe_print(f"  - Mean: {rules['confidence'].mean():.4f}")
        safe_print(f"  - Median: {rules['confidence'].median():.4f}")
        
        safe_print(f"\nLift:")
        safe_print(f"  - Min: {rules['lift'].min():.4f}")
        safe_print(f"  - Max: {rules['lift'].max():.4f}")
        safe_print(f"  - Mean: {rules['lift'].mean():.4f}")
        safe_print(f"  - Median: {rules['lift'].median():.4f}")
        
        # Show sample rules
        safe_print(f"\nSample Rules (top 5 by lift):")
        top_rules = rules.nlargest(5, 'lift')
        for idx, row in top_rules.iterrows():
            antecedents = ', '.join(list(row['antecedents']))
            consequents = ', '.join(list(row['consequents']))
            safe_print(f"  {antecedents} -> {consequents}")
            safe_print(f"    Support: {row['support']:.4f}, Confidence: {row['confidence']:.4f}, Lift: {row['lift']:.4f}")
    else:
        safe_print("\n⚠ No rules generated with the given threshold.")
        safe_print(f"  Consider lowering the {metric} threshold.")
    
    safe_print("\n" + "=" * 60)
    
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
    safe_print("=" * 60)
    safe_print("FILTERING AND RANKING ASSOCIATION RULES")
    safe_print("=" * 60)
    
    # Check if we have any rules
    if len(rules) == 0:
        safe_print("\n⚠ No rules provided for filtering.")
        safe_print("\n" + "=" * 60)
        return rules
    
    # Log initial count
    initial_count = len(rules)
    safe_print(f"\nInitial rules count: {initial_count:,}")
    safe_print(f"\nFiltering criteria:")
    safe_print(f"  - Confidence > {min_confidence}")
    safe_print(f"  - Lift > {min_lift}")
    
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
    safe_print(f"\nFiltering results:")
    safe_print(f"  - Removed by confidence threshold: {removed_by_confidence:,} rules")
    safe_print(f"  - Removed by lift threshold: {removed_by_lift:,} rules")
    safe_print(f"  - Total removed: {initial_count - after_lift:,} rules")
    safe_print(f"  - Retained: {after_lift:,} rules ({100 * after_lift / initial_count:.1f}%)")
    
    if len(filtered_rules) > 0:
        safe_print(f"\nFiltered rules statistics:")
        safe_print(f"\nConfidence:")
        safe_print(f"  - Min: {filtered_rules['confidence'].min():.4f}")
        safe_print(f"  - Max: {filtered_rules['confidence'].max():.4f}")
        safe_print(f"  - Mean: {filtered_rules['confidence'].mean():.4f}")
        
        safe_print(f"\nLift:")
        safe_print(f"  - Min: {filtered_rules['lift'].min():.4f}")
        safe_print(f"  - Max: {filtered_rules['lift'].max():.4f}")
        safe_print(f"  - Mean: {filtered_rules['lift'].mean():.4f}")
        
        # Show top rules
        safe_print(f"\nTop 5 rules by lift:")
        top_rules = filtered_rules.head(5)
        for idx, row in top_rules.iterrows():
            antecedents = ', '.join(list(row['antecedents']))
            consequents = ', '.join(list(row['consequents']))
            safe_print(f"  {idx+1}. {antecedents} -> {consequents}")
            safe_print(f"     Confidence: {row['confidence']:.4f}, Lift: {row['lift']:.4f}")
    else:
        safe_print("\n⚠ No rules passed the filtering criteria.")
        safe_print(f"  Consider lowering the confidence or lift thresholds.")
    
    safe_print("\n" + "=" * 60)
    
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
    safe_print("=" * 60)
    safe_print("EXPORTING ASSOCIATION RULES TO CSV")
    safe_print("=" * 60)
    
    # Check if we have any rules
    if len(rules) == 0:
        safe_print("\n⚠ No rules provided for export.")
        safe_print("  Please generate and filter rules first.")
        safe_print("\n" + "=" * 60)
        return
    
    safe_print(f"\nExporting {len(rules):,} rules to '{filename}'")
    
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
        safe_print(f"\n✓ Successfully exported rules to '{filename}'")
        safe_print(f"  - File path: {filename}")
        safe_print(f"  - Rules exported: {len(rules):,}")
        safe_print(f"  - Columns: {', '.join(columns_to_export)}")
    except Exception as e:
        safe_print(f"\n✗ Error exporting rules: {str(e)}")
        safe_print("  Please check file permissions and path.")
    
    safe_print("\n" + "=" * 60)
