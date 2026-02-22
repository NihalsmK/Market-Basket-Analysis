"""
Property-based tests for rule filtering and ranking.

This module tests Properties 22, 23, and 24 from the design document.
"""

import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import List
import warnings
warnings.filterwarnings('ignore')

# Import the functions we're testing
from rule_generation import generate_rules, filter_rules


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 22: Confidence Filtering
# Validates: Requirements 9.1

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15),
    min_confidence=st.floats(min_value=0.5, max_value=0.8)
)
@settings(max_examples=100, deadline=None)
def test_property_confidence_filtering(n_transactions, n_unique_items, items_per_transaction, min_support, min_confidence):
    """
    Property 22: Confidence Filtering
    For any set of association rules, filtering should retain only rules where confidence is greater than 0.6.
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
    
    # Filter rules with the given confidence threshold
    filtered_rules = filter_rules(rules, min_confidence=min_confidence, min_lift=0.0)
    
    # Property: All filtered rules should have confidence > min_confidence
    if len(filtered_rules) > 0:
        assert (filtered_rules['confidence'] > min_confidence).all(), \
            f"All filtered rules should have confidence > {min_confidence}"
    
    # Property: No rule with confidence <= min_confidence should be in filtered results
    low_confidence_rules = rules[rules['confidence'] <= min_confidence]
    if len(low_confidence_rules) > 0 and len(filtered_rules) > 0:
        # Check that none of the low confidence rules are in filtered results
        for idx, low_rule in low_confidence_rules.iterrows():
            # Check if this rule appears in filtered results (it shouldn't)
            matching = filtered_rules[
                (filtered_rules['antecedents'] == low_rule['antecedents']) &
                (filtered_rules['consequents'] == low_rule['consequents'])
            ]
            assert len(matching) == 0, \
                f"Rule with confidence {low_rule['confidence']:.4f} should not be in filtered results"


# Feature: market-basket-analysis, Property 23: Lift Filtering
# Validates: Requirements 9.2

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15),
    min_lift=st.floats(min_value=1.0, max_value=2.0)
)
@settings(max_examples=100, deadline=None)
def test_property_lift_filtering(n_transactions, n_unique_items, items_per_transaction, min_support, min_lift):
    """
    Property 23: Lift Filtering
    For any set of association rules, filtering should retain only rules where lift is greater than 1.2.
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
    
    # Filter rules with the given lift threshold
    filtered_rules = filter_rules(rules, min_confidence=0.0, min_lift=min_lift)
    
    # Property: All filtered rules should have lift > min_lift
    if len(filtered_rules) > 0:
        assert (filtered_rules['lift'] > min_lift).all(), \
            f"All filtered rules should have lift > {min_lift}"
    
    # Property: No rule with lift <= min_lift should be in filtered results
    low_lift_rules = rules[rules['lift'] <= min_lift]
    if len(low_lift_rules) > 0 and len(filtered_rules) > 0:
        # Check that none of the low lift rules are in filtered results
        for idx, low_rule in low_lift_rules.iterrows():
            # Check if this rule appears in filtered results (it shouldn't)
            matching = filtered_rules[
                (filtered_rules['antecedents'] == low_rule['antecedents']) &
                (filtered_rules['consequents'] == low_rule['consequents'])
            ]
            assert len(matching) == 0, \
                f"Rule with lift {low_rule['lift']:.4f} should not be in filtered results"


# Feature: market-basket-analysis, Property 24: Lift Sorting Invariant
# Validates: Requirements 9.3

@given(
    n_transactions=st.integers(min_value=30, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.15)
)
@settings(max_examples=100, deadline=None)
def test_property_lift_sorting_invariant(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 24: Lift Sorting Invariant
    For any filtered set of association rules, the output should be sorted by lift in descending order
    (i.e., for all adjacent rules i and i+1, lift[i] >= lift[i+1]).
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
    
    # Filter rules
    filtered_rules = filter_rules(rules, min_confidence=0.6, min_lift=1.2)
    
    # Property: Filtered rules should be sorted by lift in descending order
    if len(filtered_rules) > 1:
        lift_values = filtered_rules['lift'].values
        
        # Check that each lift value is >= the next one
        for i in range(len(lift_values) - 1):
            assert lift_values[i] >= lift_values[i + 1], \
                f"Lift values should be in descending order: lift[{i}]={lift_values[i]:.4f} should be >= lift[{i+1}]={lift_values[i+1]:.4f}"
        
        # Alternative check: verify the list is sorted
        assert all(lift_values[i] >= lift_values[i + 1] for i in range(len(lift_values) - 1)), \
            "All lift values should be in descending order"


if __name__ == "__main__":
    print("Running Property-Based Tests for Rule Filtering...")
    print("=" * 60)
    
    # Run Property 22: Confidence Filtering
    print("\nRunning Property Test 22: Confidence Filtering...")
    try:
        test_property_confidence_filtering()
        print("✓ Property Test 22 PASSED: Rules correctly filtered by confidence")
    except Exception as e:
        print(f"✗ Property Test 22 FAILED: {str(e)}")
        raise
    
    # Run Property 23: Lift Filtering
    print("\nRunning Property Test 23: Lift Filtering...")
    try:
        test_property_lift_filtering()
        print("✓ Property Test 23 PASSED: Rules correctly filtered by lift")
    except Exception as e:
        print(f"✗ Property Test 23 FAILED: {str(e)}")
        raise
    
    # Run Property 24: Lift Sorting Invariant
    print("\nRunning Property Test 24: Lift Sorting Invariant...")
    try:
        test_property_lift_sorting_invariant()
        print("✓ Property Test 24 PASSED: Rules correctly sorted by lift")
    except Exception as e:
        print(f"✗ Property Test 24 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All rule filtering property tests completed successfully!")
