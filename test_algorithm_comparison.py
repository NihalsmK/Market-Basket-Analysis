"""
Property-based tests for algorithm comparison module.

This module tests Properties 15, 16, and 17 from the design document.
"""

import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.frequent_patterns import apriori, fpgrowth
from mlxtend.preprocessing import TransactionEncoder
import time
from typing import List, Tuple, Dict


def run_apriori(onehot_df: pd.DataFrame, min_support: float) -> Tuple[pd.DataFrame, float]:
    """Execute the Apriori algorithm to find frequent itemsets."""
    start_time = time.time()
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    execution_time = time.time() - start_time
    return frequent_itemsets, execution_time


def run_fpgrowth(onehot_df: pd.DataFrame, min_support: float) -> Tuple[pd.DataFrame, float]:
    """Execute the FP-Growth algorithm to find frequent itemsets."""
    start_time = time.time()
    frequent_itemsets = fpgrowth(onehot_df, min_support=min_support, use_colnames=True)
    execution_time = time.time() - start_time
    return frequent_itemsets, execution_time


def compare_algorithms(apriori_results: Dict, fpgrowth_results: Dict) -> pd.DataFrame:
    """
    Compare Apriori and FP-Growth algorithm performance across multiple support thresholds.
    
    Parameters:
    -----------
    apriori_results : Dict
        Dictionary with support values as keys and tuples of (itemsets_df, execution_time) as values
        Format: {support: (itemsets_df, time_seconds)}
    fpgrowth_results : Dict
        Dictionary with support values as keys and tuples of (itemsets_df, execution_time) as values
        Format: {support: (itemsets_df, time_seconds)}
    
    Returns:
    --------
    pd.DataFrame
        Comparison table with columns [Algorithm, Support, Itemsets_Count, Time_Seconds, Faster]
    """
    # Collect comparison data
    comparison_data = []
    
    # Get all support values (should be the same for both algorithms)
    support_values = sorted(apriori_results.keys())
    
    for support in support_values:
        # Get Apriori results
        apriori_itemsets, apriori_time = apriori_results[support]
        apriori_count = len(apriori_itemsets)
        
        # Get FP-Growth results
        fpgrowth_itemsets, fpgrowth_time = fpgrowth_results[support]
        fpgrowth_count = len(fpgrowth_itemsets)
        
        # Determine which algorithm was faster
        faster_algorithm = 'Apriori' if apriori_time < fpgrowth_time else 'FP-Growth'
        
        # Add Apriori row
        comparison_data.append({
            'Algorithm': 'Apriori',
            'Support': support,
            'Itemsets_Count': apriori_count,
            'Time_Seconds': round(apriori_time, 4),  # Format to 4 decimal places
            'Faster': '✓' if faster_algorithm == 'Apriori' else ''
        })
        
        # Add FP-Growth row
        comparison_data.append({
            'Algorithm': 'FP-Growth',
            'Support': support,
            'Itemsets_Count': fpgrowth_count,
            'Time_Seconds': round(fpgrowth_time, 4),  # Format to 4 decimal places
            'Faster': '✓' if faster_algorithm == 'FP-Growth' else ''
        })
    
    # Create DataFrame
    comparison_df = pd.DataFrame(comparison_data)
    
    return comparison_df


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 15: Algorithm Comparison Table Generation
# Validates: Requirements 7.1

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    n_support_values=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=100, deadline=None)
def test_property_comparison_table_generation(n_transactions, n_unique_items, items_per_transaction, n_support_values):
    """
    Property 15: Algorithm Comparison Table Generation
    For any pair of algorithm executions (Apriori and FP-Growth), the system should generate
    a comparison table containing algorithm name, support threshold, itemset count, and execution time.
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
    
    # Generate support values
    support_values = [0.05 + i * 0.05 for i in range(n_support_values)]
    
    # Run both algorithms with multiple support values
    apriori_results = {}
    fpgrowth_results = {}
    
    for support in support_values:
        apriori_results[support] = run_apriori(onehot_df, support)
        fpgrowth_results[support] = run_fpgrowth(onehot_df, support)
    
    # Compare algorithms
    comparison_df = compare_algorithms(apriori_results, fpgrowth_results)
    
    # Property 1: Comparison table should be a DataFrame
    assert isinstance(comparison_df, pd.DataFrame), \
        "Comparison should return a DataFrame"
    
    # Property 2: DataFrame should have required columns
    required_columns = ['Algorithm', 'Support', 'Itemsets_Count', 'Time_Seconds']
    for col in required_columns:
        assert col in comparison_df.columns, \
            f"Comparison table should have '{col}' column"
    
    # Property 3: Should have 2 rows per support value (one for each algorithm)
    expected_rows = len(support_values) * 2
    assert len(comparison_df) == expected_rows, \
        f"Expected {expected_rows} rows (2 per support value), got {len(comparison_df)}"
    
    # Property 4: Should have both algorithms represented
    algorithms = comparison_df['Algorithm'].unique()
    assert 'Apriori' in algorithms, "Comparison should include Apriori"
    assert 'FP-Growth' in algorithms, "Comparison should include FP-Growth"
    
    # Property 5: Each support value should appear twice (once per algorithm)
    for support in support_values:
        support_rows = comparison_df[comparison_df['Support'] == support]
        assert len(support_rows) == 2, \
            f"Support {support} should appear twice, got {len(support_rows)}"
    
    # Property 6: Itemset counts should be non-negative integers
    assert (comparison_df['Itemsets_Count'] >= 0).all(), \
        "All itemset counts should be non-negative"
    assert comparison_df['Itemsets_Count'].dtype in [np.int64, np.int32, int], \
        "Itemset counts should be integers"
    
    # Property 7: Execution times should be non-negative numbers
    assert (comparison_df['Time_Seconds'] >= 0).all(), \
        "All execution times should be non-negative"
    assert pd.api.types.is_numeric_dtype(comparison_df['Time_Seconds']), \
        "Execution times should be numeric"


# Feature: market-basket-analysis, Property 16: Time Formatting Precision
# Validates: Requirements 7.2

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    n_support_values=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=100, deadline=None)
def test_property_time_formatting_precision(n_transactions, n_unique_items, items_per_transaction, n_support_values):
    """
    Property 16: Time Formatting Precision
    For any execution time value in the comparison table, it should be formatted with exactly 4 decimal places.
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
    
    # Generate support values
    support_values = [0.05 + i * 0.05 for i in range(n_support_values)]
    
    # Run both algorithms with multiple support values
    apriori_results = {}
    fpgrowth_results = {}
    
    for support in support_values:
        apriori_results[support] = run_apriori(onehot_df, support)
        fpgrowth_results[support] = run_fpgrowth(onehot_df, support)
    
    # Compare algorithms
    comparison_df = compare_algorithms(apriori_results, fpgrowth_results)
    
    # Property: All time values should be rounded to 4 decimal places
    for time_value in comparison_df['Time_Seconds']:
        # Convert to string to check decimal places
        time_str = str(time_value)
        
        # If there's a decimal point, check the number of decimal places
        if '.' in time_str:
            decimal_part = time_str.split('.')[1]
            # Should have at most 4 decimal places
            assert len(decimal_part) <= 4, \
                f"Time value {time_value} should have at most 4 decimal places, got {len(decimal_part)}"
        
        # Verify that rounding to 4 decimal places gives the same value
        rounded_value = round(time_value, 4)
        assert time_value == rounded_value, \
            f"Time value {time_value} should be rounded to 4 decimal places"


# Feature: market-basket-analysis, Property 17: Faster Algorithm Identification
# Validates: Requirements 7.3

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=8),
    n_support_values=st.integers(min_value=1, max_value=3)
)
@settings(max_examples=100, deadline=None)
def test_property_faster_algorithm_identification(n_transactions, n_unique_items, items_per_transaction, n_support_values):
    """
    Property 17: Faster Algorithm Identification
    For any two algorithm execution times at the same support threshold, the comparison should
    correctly identify which algorithm was faster.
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
    
    # Generate support values
    support_values = [0.05 + i * 0.05 for i in range(n_support_values)]
    
    # Run both algorithms with multiple support values
    apriori_results = {}
    fpgrowth_results = {}
    
    for support in support_values:
        apriori_results[support] = run_apriori(onehot_df, support)
        fpgrowth_results[support] = run_fpgrowth(onehot_df, support)
    
    # Compare algorithms
    comparison_df = compare_algorithms(apriori_results, fpgrowth_results)
    
    # Property: For each support value, exactly one algorithm should be marked as faster
    for support in support_values:
        support_rows = comparison_df[comparison_df['Support'] == support]
        
        # Get the times for both algorithms
        apriori_row = support_rows[support_rows['Algorithm'] == 'Apriori']
        fpgrowth_row = support_rows[support_rows['Algorithm'] == 'FP-Growth']
        
        apriori_time = apriori_row['Time_Seconds'].values[0]
        fpgrowth_time = fpgrowth_row['Time_Seconds'].values[0]
        
        apriori_faster = apriori_row['Faster'].values[0]
        fpgrowth_faster = fpgrowth_row['Faster'].values[0]
        
        # Property 1: Exactly one should be marked as faster (unless they're equal)
        if apriori_time != fpgrowth_time:
            faster_count = (apriori_faster == '✓') + (fpgrowth_faster == '✓')
            assert faster_count == 1, \
                f"Exactly one algorithm should be marked as faster for support {support}"
        
        # Property 2: The algorithm with lower time should be marked as faster
        if apriori_time < fpgrowth_time:
            assert apriori_faster == '✓', \
                f"Apriori should be marked as faster (time: {apriori_time} < {fpgrowth_time})"
            assert fpgrowth_faster == '', \
                f"FP-Growth should not be marked as faster (time: {fpgrowth_time} > {apriori_time})"
        elif fpgrowth_time < apriori_time:
            assert fpgrowth_faster == '✓', \
                f"FP-Growth should be marked as faster (time: {fpgrowth_time} < {apriori_time})"
            assert apriori_faster == '', \
                f"Apriori should not be marked as faster (time: {apriori_time} > {fpgrowth_time})"
        # If times are equal, either could be marked (implementation dependent)


if __name__ == "__main__":
    print("Running Property-Based Tests for Algorithm Comparison...")
    print("=" * 60)
    
    # Run Property 15: Algorithm Comparison Table Generation
    print("\nRunning Property Test 15: Algorithm Comparison Table Generation...")
    try:
        test_property_comparison_table_generation()
        print("✓ Property Test 15 PASSED: Comparison table is correctly generated")
    except Exception as e:
        print(f"✗ Property Test 15 FAILED: {str(e)}")
        raise
    
    # Run Property 16: Time Formatting Precision
    print("\nRunning Property Test 16: Time Formatting Precision...")
    try:
        test_property_time_formatting_precision()
        print("✓ Property Test 16 PASSED: Execution times are formatted to 4 decimal places")
    except Exception as e:
        print(f"✗ Property Test 16 FAILED: {str(e)}")
        raise
    
    # Run Property 17: Faster Algorithm Identification
    print("\nRunning Property Test 17: Faster Algorithm Identification...")
    try:
        test_property_faster_algorithm_identification()
        print("✓ Property Test 17 PASSED: Faster algorithm is correctly identified")
    except Exception as e:
        print(f"✗ Property Test 17 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All algorithm comparison property tests completed successfully!")
