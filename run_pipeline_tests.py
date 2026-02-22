"""
Test runner for data pipeline property-based tests.
This script runs all property tests for data loading, cleaning, and transformation.
"""

import sys
import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.preprocessing import TransactionEncoder
from typing import List
import tempfile
import os

print("=" * 70)
print("MARKET BASKET ANALYSIS - DATA PIPELINE TEST SUITE")
print("=" * 70)
print()

# ============================================================================
# DATA LOADING FUNCTIONS AND TESTS
# ============================================================================

def load_transaction_data(file_path: str) -> pd.DataFrame:
    """Load transaction data from a CSV file and validate required columns."""
    required_columns = ['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag']
    
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}. Please check the file path and try again.")
    except pd.errors.EmptyDataError:
        raise ValueError(
            f"Missing required columns: {', '.join(required_columns)}. "
            f"Required columns are: {', '.join(required_columns)}"
        )
    except Exception as e:
        raise ValueError(f"Error reading CSV file: {str(e)}")
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(missing_columns)}. "
            f"Required columns are: {', '.join(required_columns)}"
        )
    
    return df


# Feature: market-basket-analysis, Property 1: Column Validation
# Validates: Requirements 1.2

@given(
    missing_cols=st.lists(
        st.sampled_from(['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag']),
        min_size=1,
        max_size=5,
        unique=True
    )
)
@settings(max_examples=100)
def test_property_column_validation(missing_cols):
    """Property 1: Column Validation"""
    all_columns = ['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag']
    present_cols = [col for col in all_columns if col not in missing_cols]
    
    data = {col: [f'value_{i}' for i in range(5)] for col in present_cols}
    df = pd.DataFrame(data)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, newline='') as f:
        temp_file = f.name
        df.to_csv(f, index=False)
    
    try:
        if len(present_cols) < len(all_columns):
            try:
                load_transaction_data(temp_file)
                assert False, f"Expected ValueError for missing columns {missing_cols}, but no error was raised"
            except ValueError as e:
                error_msg = str(e)
                assert 'Missing required columns' in error_msg, f"Error message should mention missing columns: {error_msg}"
                assert any(col in error_msg for col in missing_cols), f"Error should mention missing columns: {error_msg}"
        else:
            result_df = load_transaction_data(temp_file)
            assert isinstance(result_df, pd.DataFrame), "Should return a DataFrame"
            assert all(col in result_df.columns for col in all_columns), "All required columns should be present"
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)


# ============================================================================
# DATA CLEANING FUNCTIONS AND TESTS
# ============================================================================

def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """Clean transaction data by removing invalid records."""
    initial_count = len(df)
    
    # Remove cancelled transactions
    df = df[df['CancelledFlag'] == False].copy()
    
    # Remove records with null TransactionID
    df = df[df['TransactionID'].notnull()].copy()
    
    # Remove records with null or empty Item values
    df = df[df['Item'].notnull()].copy()
    df = df[df['Item'].astype(str).str.strip() != ''].copy()
    
    # Remove records with Quantity <= 0
    df = df[df['Quantity'] > 0].copy()
    
    return df


# Feature: market-basket-analysis, Property 2: Cancelled Transaction Removal
# Validates: Requirements 2.1

@given(
    n_rows=st.integers(min_value=10, max_value=100),
    cancelled_ratio=st.floats(min_value=0.0, max_value=1.0)
)
@settings(max_examples=100)
def test_property_cancelled_transaction_removal(n_rows, cancelled_ratio):
    """Property 2: Cancelled Transaction Removal"""
    n_cancelled = int(n_rows * cancelled_ratio)
    n_valid = n_rows - n_cancelled
    
    data = {
        'TransactionID': [f'T{i:04d}' for i in range(n_rows)],
        'Item': [f'Item_{i % 20}' for i in range(n_rows)],
        'Quantity': [i % 10 + 1 for i in range(n_rows)],
        'InvoiceDate': [f'2024-01-{(i % 28) + 1:02d}' for i in range(n_rows)],
        'CancelledFlag': [True] * n_cancelled + [False] * n_valid
    }
    
    df = pd.DataFrame(data)
    cleaned_df = clean_transactions(df)
    
    assert (cleaned_df['CancelledFlag'] == False).all(), "All cancelled transactions should be removed"
    assert not (cleaned_df['CancelledFlag'] == True).any(), "No records with CancelledFlag=True should remain"


# Feature: market-basket-analysis, Property 3: Null Item Removal
# Validates: Requirements 2.2

@given(
    n_rows=st.integers(min_value=10, max_value=100),
    null_ratio=st.floats(min_value=0.0, max_value=0.5)
)
@settings(max_examples=100)
def test_property_null_item_removal(n_rows, null_ratio):
    """Property 3: Null Item Removal"""
    n_null = int(n_rows * null_ratio)
    n_valid = n_rows - n_null
    
    items = [f'Item_{i % 20}' for i in range(n_valid)]
    items.extend([None] * (n_null // 2))
    items.extend(['', '  ', '   '] * ((n_null - n_null // 2) // 3 + 1))
    items = items[:n_rows]
    
    data = {
        'TransactionID': [f'T{i:04d}' for i in range(n_rows)],
        'Item': items,
        'Quantity': [i % 10 + 1 for i in range(n_rows)],
        'InvoiceDate': [f'2024-01-{(i % 28) + 1:02d}' for i in range(n_rows)],
        'CancelledFlag': [False] * n_rows
    }
    
    df = pd.DataFrame(data)
    cleaned_df = clean_transactions(df)
    
    assert cleaned_df['Item'].notnull().all(), "All null Item values should be removed"
    assert (cleaned_df['Item'].astype(str).str.strip() != '').all(), "All empty Item values should be removed"


# Feature: market-basket-analysis, Property 4: Null TransactionID Removal
# Validates: Requirements 2.3

@given(
    n_rows=st.integers(min_value=10, max_value=100),
    null_ratio=st.floats(min_value=0.0, max_value=0.5)
)
@settings(max_examples=100)
def test_property_null_transactionid_removal(n_rows, null_ratio):
    """Property 4: Null TransactionID Removal"""
    n_null = int(n_rows * null_ratio)
    n_valid = n_rows - n_null
    
    transaction_ids = [f'T{i:04d}' for i in range(n_valid)]
    transaction_ids.extend([None] * n_null)
    
    data = {
        'TransactionID': transaction_ids,
        'Item': [f'Item_{i % 20}' for i in range(n_rows)],
        'Quantity': [i % 10 + 1 for i in range(n_rows)],
        'InvoiceDate': [f'2024-01-{(i % 28) + 1:02d}' for i in range(n_rows)],
        'CancelledFlag': [False] * n_rows
    }
    
    df = pd.DataFrame(data)
    cleaned_df = clean_transactions(df)
    
    assert cleaned_df['TransactionID'].notnull().all(), "All null TransactionID values should be removed"


# Feature: market-basket-analysis, Property 5: Non-Positive Quantity Removal
# Validates: Requirements 2.4

@given(
    n_rows=st.integers(min_value=10, max_value=100),
    invalid_ratio=st.floats(min_value=0.0, max_value=0.5)
)
@settings(max_examples=100)
def test_property_non_positive_quantity_removal(n_rows, invalid_ratio):
    """Property 5: Non-Positive Quantity Removal"""
    n_invalid = int(n_rows * invalid_ratio)
    n_valid = n_rows - n_invalid
    
    quantities = [i % 10 + 1 for i in range(n_valid)]
    quantities.extend([0] * (n_invalid // 2))
    quantities.extend([-(i % 5 + 1) for i in range(n_invalid - n_invalid // 2)])
    
    data = {
        'TransactionID': [f'T{i:04d}' for i in range(n_rows)],
        'Item': [f'Item_{i % 20}' for i in range(n_rows)],
        'Quantity': quantities,
        'InvoiceDate': [f'2024-01-{(i % 28) + 1:02d}' for i in range(n_rows)],
        'CancelledFlag': [False] * n_rows
    }
    
    df = pd.DataFrame(data)
    cleaned_df = clean_transactions(df)
    
    assert (cleaned_df['Quantity'] > 0).all(), "All non-positive Quantity values should be removed"
    assert not (cleaned_df['Quantity'] <= 0).any(), "No records with Quantity <= 0 should remain"


# ============================================================================
# DATA TRANSFORMATION FUNCTIONS AND TESTS
# ============================================================================

def create_basket_format(df: pd.DataFrame) -> List[List[str]]:
    """Convert transaction data into basket format (list of lists)."""
    baskets = df.groupby('TransactionID')['Item'].apply(list).tolist()
    return baskets


def create_onehot_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Create a one-hot encoded binary matrix from transaction data."""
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
    """Property 6: Basket Format Consistency"""
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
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
    baskets = create_basket_format(df)
    
    assert len(baskets) == df['TransactionID'].nunique(), \
        f"Expected {df['TransactionID'].nunique()} baskets, got {len(baskets)}"
    
    for transaction_id in df['TransactionID'].unique():
        expected_items = set(df[df['TransactionID'] == transaction_id]['Item'].tolist())
        transaction_ids = df['TransactionID'].unique()
        basket_idx = list(transaction_ids).index(transaction_id)
        actual_items = set(baskets[basket_idx])
        
        assert expected_items == actual_items, \
            f"Transaction {transaction_id}: expected items {expected_items}, got {actual_items}"
    
    assert all(isinstance(basket, list) for basket in baskets), "All baskets should be lists"


# Feature: market-basket-analysis, Property 7: One-Hot Encoding Correctness
# Validates: Requirements 3.3

@given(
    n_transactions=st.integers(min_value=5, max_value=50),
    n_unique_items=st.integers(min_value=3, max_value=20),
    items_per_transaction=st.integers(min_value=1, max_value=10)
)
@settings(max_examples=100)
def test_property_onehot_encoding_correctness(n_transactions, n_unique_items, items_per_transaction):
    """Property 7: One-Hot Encoding Correctness"""
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    transaction_items_map = {}
    
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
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
    onehot_df = create_onehot_matrix(df)
    
    assert onehot_df.isin([0, 1]).all().all(), "One-hot matrix should only contain 0s and 1s"
    assert len(onehot_df) == df['TransactionID'].nunique(), \
        f"Expected {df['TransactionID'].nunique()} rows, got {len(onehot_df)}"
    assert len(onehot_df.columns) == df['Item'].nunique(), \
        f"Expected {df['Item'].nunique()} columns, got {len(onehot_df.columns)}"
    
    transaction_ids = df['TransactionID'].unique()
    for idx, transaction_id in enumerate(transaction_ids):
        items_in_transaction = transaction_items_map[transaction_id]
        for item in items_in_transaction:
            if item in onehot_df.columns:
                assert onehot_df.iloc[idx][item] == 1, \
                    f"Transaction {transaction_id} should have 1 for item {item}"
    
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
    """Property 8: Basket and One-Hot Equivalence"""
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    rows = []
    for t in range(n_transactions):
        transaction_id = f'T{t:04d}'
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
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
    baskets = create_basket_format(df)
    onehot_df = create_onehot_matrix(df)
    
    assert len(baskets) == len(onehot_df), \
        f"Basket format has {len(baskets)} transactions, one-hot has {len(onehot_df)}"
    
    for idx in range(len(baskets)):
        basket_items = set(baskets[idx])
        onehot_items = set(onehot_df.columns[onehot_df.iloc[idx] == 1])
        
        assert basket_items == onehot_items, \
            f"Transaction {idx}: basket has {basket_items}, one-hot has {onehot_items}"
    
    total_basket_items = sum(len(basket) for basket in baskets)
    total_onehot_items = onehot_df.sum().sum()
    
    assert total_basket_items == total_onehot_items, \
        f"Total items: basket format has {total_basket_items}, one-hot has {total_onehot_items}"


# ============================================================================
# RUN ALL TESTS
# ============================================================================

def run_all_tests():
    """Run all property-based tests for the data pipeline."""
    tests = [
        ("Property 1: Column Validation", test_property_column_validation, "2.2"),
        ("Property 2: Cancelled Transaction Removal", test_property_cancelled_transaction_removal, "3.2"),
        ("Property 3: Null Item Removal", test_property_null_item_removal, "3.3"),
        ("Property 4: Null TransactionID Removal", test_property_null_transactionid_removal, "3.4"),
        ("Property 5: Non-Positive Quantity Removal", test_property_non_positive_quantity_removal, "3.5"),
        ("Property 6: Basket Format Consistency", test_property_basket_format_consistency, "4.3"),
        ("Property 7: One-Hot Encoding Correctness", test_property_onehot_encoding_correctness, "4.4"),
        ("Property 8: Basket and One-Hot Equivalence", test_property_basket_onehot_equivalence, "4.5"),
    ]
    
    passed = 0
    failed = 0
    failed_tests = []
    
    for test_name, test_func, task_id in tests:
        print(f"\nRunning {test_name} (Task {task_id})...")
        print("-" * 70)
        try:
            test_func()
            print(f"✓ {test_name} PASSED")
            passed += 1
        except Exception as e:
            print(f"✗ {test_name} FAILED")
            print(f"  Error: {str(e)}")
            failed += 1
            failed_tests.append((test_name, task_id, str(e)))
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed > 0:
        print("\nFailed tests:")
        for test_name, task_id, error in failed_tests:
            print(f"  - {test_name} (Task {task_id})")
            print(f"    {error[:100]}...")
        return 1
    else:
        print("\n✓ ALL DATA PIPELINE TESTS PASSED!")
        return 0


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
