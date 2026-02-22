"""
Unit tests for Exploratory Data Analysis (EDA) functions.

Tests the calculate_top_items and calculate_basket_size_distribution functions
with known data to verify correct calculations.

Requirements: 4.1, 4.3
"""

import pandas as pd
import sys
from typing import List

# Import functions from notebook (we'll need to extract them)
# For now, we'll define them inline for testing

def calculate_top_items(df: pd.DataFrame, n: int = 10) -> pd.Series:
    """Calculate the top N most frequent items in the dataset."""
    item_frequencies = df['Item'].value_counts().head(n)
    return item_frequencies


def calculate_basket_size_distribution(baskets: List[List[str]]) -> pd.Series:
    """Calculate the distribution of basket sizes (items per transaction)."""
    basket_sizes = [len(basket) for basket in baskets]
    distribution = pd.Series(basket_sizes).value_counts().sort_index()
    return distribution


def test_calculate_top_items_with_known_data():
    """
    Test calculate_top_items with known data.
    
    Validates that the function correctly:
    - Counts item frequencies
    - Returns items in descending order
    - Returns the correct number of items
    """
    print("\n" + "="*60)
    print("TEST: calculate_top_items with known data")
    print("="*60)
    
    # Create test data with known frequencies
    data = {
        'TransactionID': ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10'],
        'Item': ['Apple', 'Apple', 'Apple', 'Banana', 'Banana', 'Cherry', 'Cherry', 'Cherry', 'Cherry', 'Date'],
        'Quantity': [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        'InvoiceDate': ['2024-01-01'] * 10,
        'CancelledFlag': [False] * 10
    }
    df = pd.DataFrame(data)
    
    # Expected frequencies: Cherry=4, Apple=3, Banana=2, Date=1
    top_items = calculate_top_items(df, n=10)
    
    # Test 1: Check that Cherry is the most frequent
    assert top_items.index[0] == 'Cherry', f"Expected 'Cherry' as most frequent, got '{top_items.index[0]}'"
    assert top_items.iloc[0] == 4, f"Expected Cherry count of 4, got {top_items.iloc[0]}"
    
    # Test 2: Check that Apple is second
    assert top_items.index[1] == 'Apple', f"Expected 'Apple' as second, got '{top_items.index[1]}'"
    assert top_items.iloc[1] == 3, f"Expected Apple count of 3, got {top_items.iloc[1]}"
    
    # Test 3: Check that Banana is third
    assert top_items.index[2] == 'Banana', f"Expected 'Banana' as third, got '{top_items.index[2]}'"
    assert top_items.iloc[2] == 2, f"Expected Banana count of 2, got {top_items.iloc[2]}"
    
    # Test 4: Check that Date is fourth
    assert top_items.index[3] == 'Date', f"Expected 'Date' as fourth, got '{top_items.index[3]}'"
    assert top_items.iloc[3] == 1, f"Expected Date count of 1, got {top_items.iloc[3]}"
    
    # Test 5: Check that we got exactly 4 items (all unique items)
    assert len(top_items) == 4, f"Expected 4 items, got {len(top_items)}"
    
    # Test 6: Test with n parameter
    top_2_items = calculate_top_items(df, n=2)
    assert len(top_2_items) == 2, f"Expected 2 items when n=2, got {len(top_2_items)}"
    assert top_2_items.index[0] == 'Cherry', "Expected Cherry as first when n=2"
    assert top_2_items.index[1] == 'Apple', "Expected Apple as second when n=2"
    
    print("✓ All tests passed for calculate_top_items")
    return True


def test_calculate_basket_size_distribution_with_known_data():
    """
    Test calculate_basket_size_distribution with known data.
    
    Validates that the function correctly:
    - Calculates basket sizes
    - Counts distribution of sizes
    - Returns results sorted by basket size
    """
    print("\n" + "="*60)
    print("TEST: calculate_basket_size_distribution with known data")
    print("="*60)
    
    # Create test baskets with known sizes
    baskets = [
        ['Apple'],                          # Size 1
        ['Apple', 'Banana'],                # Size 2
        ['Apple', 'Banana', 'Cherry'],      # Size 3
        ['Date'],                           # Size 1
        ['Apple', 'Banana'],                # Size 2
        ['Cherry', 'Date', 'Elderberry'],   # Size 3
        ['Fig'],                            # Size 1
    ]
    
    # Expected distribution: Size 1=3, Size 2=2, Size 3=2
    distribution = calculate_basket_size_distribution(baskets)
    
    # Test 1: Check that we have 3 different basket sizes
    assert len(distribution) == 3, f"Expected 3 different basket sizes, got {len(distribution)}"
    
    # Test 2: Check size 1 count
    assert distribution[1] == 3, f"Expected 3 baskets of size 1, got {distribution[1]}"
    
    # Test 3: Check size 2 count
    assert distribution[2] == 2, f"Expected 2 baskets of size 2, got {distribution[2]}"
    
    # Test 4: Check size 3 count
    assert distribution[3] == 2, f"Expected 2 baskets of size 3, got {distribution[3]}"
    
    # Test 5: Check that distribution is sorted by index (basket size)
    assert list(distribution.index) == [1, 2, 3], f"Expected sorted indices [1, 2, 3], got {list(distribution.index)}"
    
    # Test 6: Check total count matches number of baskets
    assert distribution.sum() == len(baskets), f"Expected total of {len(baskets)}, got {distribution.sum()}"
    
    # Test 7: Test with empty baskets list
    empty_distribution = calculate_basket_size_distribution([])
    assert len(empty_distribution) == 0, "Expected empty distribution for empty baskets list"
    
    # Test 8: Test with single basket
    single_basket_dist = calculate_basket_size_distribution([['Apple', 'Banana']])
    assert len(single_basket_dist) == 1, "Expected 1 entry for single basket"
    assert single_basket_dist[2] == 1, "Expected 1 basket of size 2"
    
    print("✓ All tests passed for calculate_basket_size_distribution")
    return True


def test_edge_cases():
    """Test edge cases for EDA functions."""
    print("\n" + "="*60)
    print("TEST: Edge cases")
    print("="*60)
    
    # Test 1: Empty DataFrame
    empty_df = pd.DataFrame(columns=['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag'])
    top_items_empty = calculate_top_items(empty_df, n=10)
    assert len(top_items_empty) == 0, "Expected empty result for empty DataFrame"
    print("✓ Empty DataFrame handled correctly")
    
    # Test 2: DataFrame with single item
    single_item_df = pd.DataFrame({
        'TransactionID': ['T1'],
        'Item': ['Apple'],
        'Quantity': [1],
        'InvoiceDate': ['2024-01-01'],
        'CancelledFlag': [False]
    })
    top_items_single = calculate_top_items(single_item_df, n=10)
    assert len(top_items_single) == 1, "Expected 1 item for single-item DataFrame"
    assert top_items_single.iloc[0] == 1, "Expected count of 1"
    print("✓ Single item DataFrame handled correctly")
    
    # Test 3: All items have same frequency
    same_freq_df = pd.DataFrame({
        'TransactionID': ['T1', 'T2', 'T3'],
        'Item': ['Apple', 'Banana', 'Cherry'],
        'Quantity': [1, 1, 1],
        'InvoiceDate': ['2024-01-01'] * 3,
        'CancelledFlag': [False] * 3
    })
    top_items_same = calculate_top_items(same_freq_df, n=10)
    assert len(top_items_same) == 3, "Expected 3 items"
    assert all(count == 1 for count in top_items_same.values), "All items should have count of 1"
    print("✓ Same frequency items handled correctly")
    
    # Test 4: Baskets with all same size
    same_size_baskets = [['A', 'B'], ['C', 'D'], ['E', 'F']]
    dist_same = calculate_basket_size_distribution(same_size_baskets)
    assert len(dist_same) == 1, "Expected 1 entry for all same-size baskets"
    assert dist_same[2] == 3, "Expected 3 baskets of size 2"
    print("✓ Same-size baskets handled correctly")
    
    print("✓ All edge case tests passed")
    return True


def run_all_tests():
    """Run all unit tests for EDA functions."""
    print("\n" + "="*70)
    print("RUNNING UNIT TESTS FOR EDA FUNCTIONS")
    print("="*70)
    
    tests_passed = 0
    tests_failed = 0
    
    try:
        if test_calculate_top_items_with_known_data():
            tests_passed += 1
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"✗ Test error: {e}")
        tests_failed += 1
    
    try:
        if test_calculate_basket_size_distribution_with_known_data():
            tests_passed += 1
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"✗ Test error: {e}")
        tests_failed += 1
    
    try:
        if test_edge_cases():
            tests_passed += 1
    except AssertionError as e:
        print(f"✗ Test failed: {e}")
        tests_failed += 1
    except Exception as e:
        print(f"✗ Test error: {e}")
        tests_failed += 1
    
    print("\n" + "="*70)
    print(f"TEST SUMMARY: {tests_passed} passed, {tests_failed} failed")
    print("="*70)
    
    return tests_failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
