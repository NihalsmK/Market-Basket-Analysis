"""
Property-based tests for data transformation module.
Tests Properties 6, 7, and 8 from the design document.
"""

import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.preprocessing import TransactionEncoder
from typing import List


def create_basket_format(df: pd.DataFrame) -> List[List[str]]:
    """
    Convert transaction data into basket format (list of lists).
    """
    baskets = df.groupby('TransactionID')['Item'].apply(list).tolist()
    return baskets


def create_onehot_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create a one-hot encoded binary matrix from transaction data.
    """
    baskets = df.groupby('TransactionID')['Item'].apply(list).tolist()
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 6: Basket Format Consistency
# Validates: Requirements 3.1

@given(
    n_transactions=st.integers(min_value=5, max_value=50),
    n_unique_items=st.integers(min_value=3, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100)
def test_property_basket_format_consistency(n_transactions, n_unique_items, items_per_transaction):
    """
    Property 6: Basket Format Consistency
    For any valid cleaned DataFrame, converting to basket format should produce
    a list where each element corresponds to one unique TransactionID and contains
    all items from that transaction.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, n_items)
        
        for item in items:
            rows.append({
                'TransactionID': transaction_id,
                'Item': item,
                'Quantity': 1,
                'InvoiceDate': '2024-01-01',
                'CancelledFlag': False
            })
    
    df = pd.DataFrame(rows)
    
    # Convert to basket format
    baskets = create_basket_format(df)
    
    # Property 1: Number of baskets should equal number of unique transactions
    assert len(baskets) == df['TransactionID'].nunique(), \
        f"Expected {df['TransactionID'].nunique()} baskets, got {len(baskets)}"
    
    # Property 2: Each basket should contain all items from its transaction
    for transaction_id in df['TransactionID'].unique():
        expected_items = set(df[df['TransactionID'] == transaction_id]['Item'].tolist())
        # Find the corresponding basket (baskets are in order of unique TransactionIDs)
        transaction_ids = df['TransactionID'].unique()
        basket_idx = list(transaction_ids).index(transaction_id)
        actual_items = set(baskets[basket_idx])
        
        assert expected_items == actual_items, \
            f"Transaction {transaction_id}: expected items {expected_items}, got {actual_items}"
    
    # Property 3: Each basket should be a list
    assert all(isinstance(basket, list) for basket in baskets), \
        "All baskets should be lists"


# Feature: market-basket-analysis, Property 7: One-Hot Encoding Correctness
# Validates: Requirements 3.3

@given(
    n_transactions=st.integers(min_value=5, max_value=50),
    n_unique_items=st.integers(min_value=3, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100)
def test_property_onehot_encoding_correctness(n_transactions, n_unique_items, items_per_transaction):
    """
    Property 7: One-Hot Encoding Correctness
    For any valid cleaned DataFrame, the one-hot encoded matrix should have 1
    where an item appears in a transaction and 0 where it does not.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    transaction_items_map = {}  # Track which items are in each transaction
    
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, n_items)
        transaction_items_map[transaction_id] = set(items)
        
        for item in items:
            rows.append({
                'TransactionID': transaction_id,
                'Item': item,
                'Quantity': 1,
                'InvoiceDate': '2024-01-01',
                'CancelledFlag': False
            })
    
    df = pd.DataFrame(rows)
    
    # Create one-hot matrix
    onehot_df = create_onehot_matrix(df)
    
    # Property 1: Matrix should only contain 0s and 1s
    assert onehot_df.isin([0, 1]).all().all(), \
        "One-hot matrix should only contain 0s and 1s"
    
    # Property 2: Number of rows should equal number of unique transactions
    assert len(onehot_df) == df['TransactionID'].nunique(), \
        f"Expected {df['TransactionID'].nunique()} rows, got {len(onehot_df)}"
    
    # Property 3: Number of columns should equal number of unique items
    assert len(onehot_df.columns) == df['Item'].nunique(), \
        f"Expected {df['Item'].nunique()} columns, got {len(onehot_df.columns)}"
    
    # Property 4: For each transaction, items present should have value 1
    transaction_ids = df['TransactionID'].unique()
    for idx, transaction_id in enumerate(transaction_ids):
        items_in_transaction = transaction_items_map[transaction_id]
        for item in items_in_transaction:
            if item in onehot_df.columns:
                assert onehot_df.iloc[idx][item] == 1, \
                    f"Transaction {transaction_id} should have 1 for item {item}"
    
    # Property 5: For each transaction, items not present should have value 0
    for idx, transaction_id in enumerate(transaction_ids):
        items_in_transaction = transaction_items_map[transaction_id]
        items_not_in_transaction = set(onehot_df.columns) - items_in_transaction
        for item in items_not_in_transaction:
            assert onehot_df.iloc[idx][item] == 0, \
                f"Transaction {transaction_id} should have 0 for item {item}"


# Feature: market-basket-analysis, Property 8: Basket and One-Hot Equivalence
# Validates: Requirements 3.4

@given(
    n_transactions=st.integers(min_value=5, max_value=50),
    n_unique_items=st.integers(min_value=3, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100)
def test_property_basket_onehot_equivalence(n_transactions, n_unique_items, items_per_transaction):
    """
    Property 8: Basket and One-Hot Equivalence
    For any valid cleaned DataFrame, the basket format and one-hot matrix should
    represent the same transaction data (round-trip consistency).
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        # Randomly select items for this transaction
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)  # For reproducibility
        items = random.sample(item_pool, n_items)
        
        for item in items:
            rows.append({
                'TransactionID': transaction_id,
                'Item': item,
                'Quantity': 1,
                'InvoiceDate': '2024-01-01',
                'CancelledFlag': False
            })
    
    df = pd.DataFrame(rows)
    
    # Create both formats
    baskets = create_basket_format(df)
    onehot_df = create_onehot_matrix(df)
    
    # Property: Both representations should have the same number of transactions
    assert len(baskets) == len(onehot_df), \
        f"Basket format has {len(baskets)} transactions, one-hot has {len(onehot_df)}"
    
    # Property: For each transaction, the items in the basket should match
    # the items with value 1 in the one-hot matrix
    for idx in range(len(baskets)):
        basket_items = set(baskets[idx])
        onehot_items = set(onehot_df.columns[onehot_df.iloc[idx] == 1])
        
        assert basket_items == onehot_items, \
            f"Transaction {idx}: basket has {basket_items}, one-hot has {onehot_items}"
    
    # Property: Total number of items across all transactions should be the same
    total_basket_items = sum(len(basket) for basket in baskets)
    total_onehot_items = onehot_df.sum().sum()
    
    assert total_basket_items == total_onehot_items, \
        f"Total items: basket format has {total_basket_items}, one-hot has {total_onehot_items}"


if __name__ == "__main__":
    print("Running Property Test 6: Basket Format Consistency...")
    try:
        test_property_basket_format_consistency()
        print("✓ Property Test 6 PASSED: Basket format is consistent")
    except Exception as e:
        print(f"✗ Property Test 6 FAILED: {str(e)}")
        raise
    
    print("\nRunning Property Test 7: One-Hot Encoding Correctness...")
    try:
        test_property_onehot_encoding_correctness()
        print("✓ Property Test 7 PASSED: One-hot encoding is correct")
    except Exception as e:
        print(f"✗ Property Test 7 FAILED: {str(e)}")
        raise
    
    print("\nRunning Property Test 8: Basket and One-Hot Equivalence...")
    try:
        test_property_basket_onehot_equivalence()
        print("✓ Property Test 8 PASSED: Basket and one-hot formats are equivalent")
    except Exception as e:
        print(f"✗ Property Test 8 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("ALL PROPERTY TESTS PASSED!")
    print("=" * 60)
