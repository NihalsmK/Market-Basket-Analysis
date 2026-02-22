"""
Business Insights Analysis Module

This module provides functions for analyzing association rules to extract
actionable business insights including top rules identification, AOV impact
calculation, rule strength categorization, and recurring product identification.
"""

import pandas as pd
from typing import List, Tuple, Dict


def safe_print(msg):
    """Print with Unicode fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))


def identify_top_rules(rules: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """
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
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({'lift': [2.5, 3.1, 1.8, 4.2]})
    >>> top = identify_top_rules(rules, n=2)
    >>> len(top)
    2
    """
    if rules.empty:
        return rules
    
    # Sort by lift descending and take top n
    top_rules = rules.nlargest(n, 'lift')
    
    return top_rules


def calculate_aov_impact(rules: pd.DataFrame, avg_item_price: float = 10.0) -> pd.DataFrame:
    """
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
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({
    ...     'confidence': [0.8, 0.6],
    ...     'consequents': [frozenset(['A']), frozenset(['B', 'C'])]
    ... })
    >>> result = calculate_aov_impact(rules, avg_item_price=10.0)
    >>> 'AOV_impact' in result.columns
    True
    """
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


def categorize_rules_by_strength(rules: pd.DataFrame) -> pd.DataFrame:
    """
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
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({'lift': [4.0, 2.0, 1.3]})
    >>> result = categorize_rules_by_strength(rules)
    >>> result['strength_category'].tolist()
    ['Strong', 'Moderate', 'Weak']
    """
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


def identify_recurring_products(rules: pd.DataFrame, min_lift: float = 2.0) -> List[Tuple[str, int]]:
    """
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
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({
    ...     'lift': [2.5, 3.0, 2.8],
    ...     'antecedents': [frozenset(['A']), frozenset(['A']), frozenset(['B'])],
    ...     'consequents': [frozenset(['B']), frozenset(['C']), frozenset(['A'])]
    ... })
    >>> recurring = identify_recurring_products(rules, min_lift=2.0)
    >>> recurring[0][0]  # Most recurring product
    'A'
    """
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
