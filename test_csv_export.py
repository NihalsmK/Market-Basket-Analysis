"""
Property-based tests for CSV export functionality.

This module tests Properties 25, 26, and 27 from the design document.
"""

import pandas as pd
import numpy as np
import os
from hypothesis import given, strategies as st, settings
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import List
import warnings
warnings.filterwarnings('ignore')

# Import the functions we're testing
from rule_generation import generate_rules, filter_rules, export_rules_csv


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 25: CSV Export File Creation
# Validates: Requirements 10.1

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15)
)
@settings(max_examples=100, deadline=None)
def test_property_csv_export_file_creation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 25: CSV Export File Creation
    For any set of association rules, exporting to CSV should create a file at the specified path.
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
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1 (can't generate rules)
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return  # Skip this test case
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Use a unique filename for this test
    test_filename = f"test_export_{n_transactions}_{n_unique_items}.csv"
    
    # Clean up any existing file
    if os.path.exists(test_filename):
        os.remove(test_filename)
    
    # Export rules to CSV
    export_rules_csv(rules, filename=test_filename)
    
    # Property: File should be created
    assert os.path.exists(test_filename), \
        f"CSV file '{test_filename}' should be created"
    
    # Property: File should not be empty
    assert os.path.getsize(test_filename) > 0, \
        f"CSV file '{test_filename}' should not be empty"
    
    # Clean up
    if os.path.exists(test_filename):
        os.remove(test_filename)


# Feature: market-basket-analysis, Property 26: CSV Export Column Completeness
# Validates: Requirements 10.2

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15)
)
@settings(max_examples=100, deadline=None)
def test_property_csv_export_column_completeness(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 26: CSV Export Column Completeness
    For any exported CSV file, it should contain columns for antecedents, consequents, 
    support, confidence, and lift.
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
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1 (can't generate rules)
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return  # Skip this test case
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Use a unique filename for this test
    test_filename = f"test_columns_{n_transactions}_{n_unique_items}.csv"
    
    # Clean up any existing file
    if os.path.exists(test_filename):
        os.remove(test_filename)
    
    # Export rules to CSV
    export_rules_csv(rules, filename=test_filename)
    
    # Read the exported CSV
    exported_df = pd.read_csv(test_filename)
    
    # Property: Required columns should exist
    required_columns = ['antecedents', 'consequents', 'support', 'confidence', 'lift']
    for col in required_columns:
        assert col in exported_df.columns, \
            f"Exported CSV should contain '{col}' column"
    
    # Property: All required columns should have data (no completely empty columns)
    for col in required_columns:
        assert exported_df[col].notnull().any(), \
            f"Column '{col}' should have at least some non-null values"
    
    # Property: Number of rows should match number of rules
    assert len(exported_df) == len(rules), \
        f"Exported CSV should have {len(rules)} rows, but has {len(exported_df)}"
    
    # Clean up
    if os.path.exists(test_filename):
        os.remove(test_filename)


# Feature: market-basket-analysis, Property 27: CSV Export Formatting
# Validates: Requirements 10.3

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15)
)
@settings(max_examples=100, deadline=None)
def test_property_csv_export_formatting(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 27: CSV Export Formatting
    For any exported CSV file, antecedents and consequents should be formatted as 
    readable strings (not frozenset representations).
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
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1 (can't generate rules)
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return  # Skip this test case
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Use a unique filename for this test
    test_filename = f"test_format_{n_transactions}_{n_unique_items}.csv"
    
    # Clean up any existing file
    if os.path.exists(test_filename):
        os.remove(test_filename)
    
    # Export rules to CSV
    export_rules_csv(rules, filename=test_filename)
    
    # Read the exported CSV
    exported_df = pd.read_csv(test_filename)
    
    # Property: Antecedents should be strings (not frozenset representations)
    for ant in exported_df['antecedents']:
        # Should be a string
        assert isinstance(ant, str), \
            f"Antecedents should be strings, got {type(ant)}"
        
        # Should NOT contain 'frozenset' keyword
        assert 'frozenset' not in ant.lower(), \
            f"Antecedents should not contain 'frozenset' keyword: {ant}"
        
        # Should be comma-separated items (or single item)
        # Valid formats: "Item_1" or "Item_1, Item_2"
        assert all(c.isalnum() or c in [',', ' ', '_'] for c in ant), \
            f"Antecedents should be readable comma-separated strings: {ant}"
    
    # Property: Consequents should be strings (not frozenset representations)
    for cons in exported_df['consequents']:
        # Should be a string
        assert isinstance(cons, str), \
            f"Consequents should be strings, got {type(cons)}"
        
        # Should NOT contain 'frozenset' keyword
        assert 'frozenset' not in cons.lower(), \
            f"Consequents should not contain 'frozenset' keyword: {cons}"
        
        # Should be comma-separated items (or single item)
        assert all(c.isalnum() or c in [',', ' ', '_'] for c in cons), \
            f"Consequents should be readable comma-separated strings: {cons}"
    
    # Property: Support, confidence, and lift should be numeric
    assert pd.api.types.is_numeric_dtype(exported_df['support']), \
        "Support column should be numeric"
    assert pd.api.types.is_numeric_dtype(exported_df['confidence']), \
        "Confidence column should be numeric"
    assert pd.api.types.is_numeric_dtype(exported_df['lift']), \
        "Lift column should be numeric"
    
    # Clean up
    if os.path.exists(test_filename):
        os.remove(test_filename)


if __name__ == "__main__":
    print("Running Property-Based Tests for CSV Export...")
    print("=" * 60)
    
    # Run Property 25: CSV Export File Creation
    print("\nRunning Property Test 25: CSV Export File Creation...")
    try:
        test_property_csv_export_file_creation()
        print("✓ Property Test 25 PASSED: CSV files are correctly created")
    except Exception as e:
        print(f"✗ Property Test 25 FAILED: {str(e)}")
        raise
    
    # Run Property 26: CSV Export Column Completeness
    print("\nRunning Property Test 26: CSV Export Column Completeness...")
    try:
        test_property_csv_export_column_completeness()
        print("✓ Property Test 26 PASSED: CSV files contain all required columns")
    except Exception as e:
        print(f"✗ Property Test 26 FAILED: {str(e)}")
        raise
    
    # Run Property 27: CSV Export Formatting
    print("\nRunning Property Test 27: CSV Export Formatting...")
    try:
        test_property_csv_export_formatting()
        print("✓ Property Test 27 PASSED: CSV files have correct formatting")
    except Exception as e:
        print(f"✗ Property Test 27 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All CSV export property tests completed successfully!")
