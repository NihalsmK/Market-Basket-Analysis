"""
Property-based tests for Apriori algorithm execution.

This module tests Properties 9, 10, and 11 from the design document.
"""

import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.frequent_patterns import apriori
from mlxtend.preprocessing import TransactionEncoder
import time
from typing import List, Tuple, Dict

# Import the functions from the notebook (we'll need to extract them or run the notebook)
# For now, we'll define them inline for testing

def run_apriori(onehot_df: pd.DataFrame, min_support: float) -> Tuple[pd.DataFrame, float]:
    """
    Execute the Apriori algorithm to find frequent itemsets.
    
    Parameters:
    -----------
    onehot_df : pd.DataFrame
        One-hot encoded binary matrix where rows are transactions and columns are items
    min_support : float
        Minimum support threshold (0 to 1)
    
    Returns:
    --------
    Tuple[pd.DataFrame, float]
        - DataFrame containing frequent itemsets with their support values
        - Execution time in seconds
    """
    # Measure execution time
    start_time = time.time()
    
    # Run Apriori algorithm
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Calculate execution time
    execution_time = time.time() - start_time
    
    return frequent_itemsets, execution_time


def run_apriori_multiple_supports(onehot_df: pd.DataFrame, 
                                   support_values: List[float] = [0.01, 0.03, 0.05]) -> Dict:
    """
    Execute Apriori algorithm with multiple support thresholds.
    
    Parameters:
    -----------
    onehot_df : pd.DataFrame
        One-hot encoded binary matrix where rows are transactions and columns are items
    support_values : List[float], default=[0.01, 0.03, 0.05]
        List of minimum support thresholds to test
    
    Returns:
    --------
    Dict
        Dictionary with support values as keys and tuples of (frequent_itemsets, execution_time) as values
        Format: {support: (itemsets_df, time_seconds)}
    """
    results = {}
    
    for support in support_values:
        # Run Apriori for this support threshold
        itemsets, exec_time = run_apriori(onehot_df, support)
        
        # Store results
        results[support] = (itemsets, exec_time)
    
    return results


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 9: Apriori Itemset Recording
# Validates: Requirements 5.3

@given(
    n_transactions=st.integers(min_value=10, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    min_support=st.floats(min_value=0.01, max_value=0.3)
)
@settings(max_examples=100, deadline=None)
def test_property_apriori_itemset_recording(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 9: Apriori Itemset Recording
    For any execution of Apriori, the system should record the number of frequent itemsets generated.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Run Apriori
    frequent_itemsets, execution_time = run_apriori(onehot_df, min_support)
    
    # Property: The system should return a DataFrame with itemsets
    assert isinstance(frequent_itemsets, pd.DataFrame), \
        "Apriori should return a DataFrame"
    
    # Property: The number of itemsets should be recorded (accessible via len())
    itemset_count = len(frequent_itemsets)
    assert isinstance(itemset_count, int), \
        "Number of itemsets should be an integer"
    
    assert itemset_count >= 0, \
        "Number of itemsets should be non-negative"
    
    # Property: If itemsets exist, they should have the required columns
    if itemset_count > 0:
        assert 'itemsets' in frequent_itemsets.columns, \
            "Frequent itemsets DataFrame should have 'itemsets' column"
        assert 'support' in frequent_itemsets.columns, \
            "Frequent itemsets DataFrame should have 'support' column"


# Feature: market-basket-analysis, Property 10: Apriori Timing Recording
# Validates: Requirements 5.4

@given(
    n_transactions=st.integers(min_value=10, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    min_support=st.floats(min_value=0.01, max_value=0.3)
)
@settings(max_examples=100, deadline=None)
def test_property_apriori_timing_recording(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 10: Apriori Timing Recording
    For any execution of Apriori, the system should measure and record execution time in seconds.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Run Apriori
    frequent_itemsets, execution_time = run_apriori(onehot_df, min_support)
    
    # Property: Execution time should be returned
    assert execution_time is not None, \
        "Execution time should be returned"
    
    # Property: Execution time should be a number (float)
    assert isinstance(execution_time, (int, float)), \
        f"Execution time should be a number, got {type(execution_time)}"
    
    # Property: Execution time should be non-negative
    assert execution_time >= 0, \
        f"Execution time should be non-negative, got {execution_time}"
    
    # Property: Execution time should be reasonable (less than 60 seconds for small datasets)
    assert execution_time < 60, \
        f"Execution time seems unreasonably long: {execution_time} seconds"


# Feature: market-basket-analysis, Property 11: Apriori Support Values
# Validates: Requirements 5.5

@given(
    n_transactions=st.integers(min_value=10, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    min_support=st.floats(min_value=0.01, max_value=0.3)
)
@settings(max_examples=100, deadline=None)
def test_property_apriori_support_values(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 11: Apriori Support Values
    For any frequent itemsets generated by Apriori, each itemset should have an associated support value.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Run Apriori
    frequent_itemsets, execution_time = run_apriori(onehot_df, min_support)
    
    # Property: If itemsets were found, each should have a support value
    if len(frequent_itemsets) > 0:
        # Property: Support column should exist
        assert 'support' in frequent_itemsets.columns, \
            "Frequent itemsets should have 'support' column"
        
        # Property: All support values should be present (no nulls)
        assert frequent_itemsets['support'].notnull().all(), \
            "All itemsets should have non-null support values"
        
        # Property: All support values should be between 0 and 1
        assert (frequent_itemsets['support'] >= 0).all(), \
            "All support values should be >= 0"
        assert (frequent_itemsets['support'] <= 1).all(), \
            "All support values should be <= 1"
        
        # Property: All support values should be >= min_support
        assert (frequent_itemsets['support'] >= min_support).all(), \
            f"All support values should be >= min_support ({min_support})"
        
        # Property: Support values should be numeric
        assert pd.api.types.is_numeric_dtype(frequent_itemsets['support']), \
            "Support values should be numeric"


if __name__ == "__main__":
    print("Running Property-Based Tests for Apriori Algorithm...")
    print("=" * 60)
    
    # Run Property 9: Apriori Itemset Recording
    print("\nRunning Property Test 9: Apriori Itemset Recording...")
    try:
        test_property_apriori_itemset_recording()
        print("✓ Property Test 9 PASSED: Apriori correctly records itemset count")
    except Exception as e:
        print(f"✗ Property Test 9 FAILED: {str(e)}")
        raise
    
    # Run Property 10: Apriori Timing Recording
    print("\nRunning Property Test 10: Apriori Timing Recording...")
    try:
        test_property_apriori_timing_recording()
        print("✓ Property Test 10 PASSED: Apriori correctly records execution time")
    except Exception as e:
        print(f"✗ Property Test 10 FAILED: {str(e)}")
        raise
    
    # Run Property 11: Apriori Support Values
    print("\nRunning Property Test 11: Apriori Support Values...")
    try:
        test_property_apriori_support_values()
        print("✓ Property Test 11 PASSED: Apriori correctly associates support values with itemsets")
    except Exception as e:
        print(f"✗ Property Test 11 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All Apriori property tests completed successfully!")
