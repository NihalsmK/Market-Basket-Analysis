"""
Property-based tests for rule generation.

This module tests Properties 18, 19, 20, and 21 from the design document.
"""

import pandas as pd
import numpy as np
from hypothesis import given, strategies as st, settings
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import List
import warnings
warnings.filterwarnings('ignore')

# Import the function we're testing
from rule_generation import generate_rules


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Feature: market-basket-analysis, Property 18: Rule Support Calculation
# Validates: Requirements 8.2

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.2)
)
@settings(max_examples=100, deadline=None)
def test_property_rule_support_calculation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 18: Rule Support Calculation
    For any association rules generated, each rule should have a calculated support value.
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
    
    # Property: If rules were generated, each should have a support value
    if len(rules) > 0:
        # Property: Support column should exist
        assert 'support' in rules.columns, \
            "Rules should have 'support' column"
        
        # Property: All support values should be present (no nulls)
        assert rules['support'].notnull().all(), \
            "All rules should have non-null support values"
        
        # Property: All support values should be between 0 and 1
        assert (rules['support'] >= 0).all(), \
            "All support values should be >= 0"
        assert (rules['support'] <= 1).all(), \
            "All support values should be <= 1"
        
        # Property: Support values should be numeric
        assert pd.api.types.is_numeric_dtype(rules['support']), \
            "Support values should be numeric"


# Feature: market-basket-analysis, Property 19: Rule Confidence Calculation
# Validates: Requirements 8.3

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.2)
)
@settings(max_examples=100, deadline=None)
def test_property_rule_confidence_calculation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 19: Rule Confidence Calculation
    For any association rules generated, each rule should have a calculated confidence value.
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
    
    # Property: If rules were generated, each should have a confidence value
    if len(rules) > 0:
        # Property: Confidence column should exist
        assert 'confidence' in rules.columns, \
            "Rules should have 'confidence' column"
        
        # Property: All confidence values should be present (no nulls)
        assert rules['confidence'].notnull().all(), \
            "All rules should have non-null confidence values"
        
        # Property: All confidence values should be between 0 and 1
        assert (rules['confidence'] >= 0).all(), \
            "All confidence values should be >= 0"
        assert (rules['confidence'] <= 1).all(), \
            "All confidence values should be <= 1"
        
        # Property: Confidence values should be numeric
        assert pd.api.types.is_numeric_dtype(rules['confidence']), \
            "Confidence values should be numeric"


# Feature: market-basket-analysis, Property 20: Rule Lift Calculation
# Validates: Requirements 8.4

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.2)
)
@settings(max_examples=100, deadline=None)
def test_property_rule_lift_calculation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 20: Rule Lift Calculation
    For any association rules generated, each rule should have a calculated lift value.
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
    
    # Property: If rules were generated, each should have a lift value
    if len(rules) > 0:
        # Property: Lift column should exist
        assert 'lift' in rules.columns, \
            "Rules should have 'lift' column"
        
        # Property: All lift values should be present (no nulls)
        assert rules['lift'].notnull().all(), \
            "All rules should have non-null lift values"
        
        # Property: All lift values should be positive (lift > 0)
        assert (rules['lift'] > 0).all(), \
            "All lift values should be > 0"
        
        # Property: Lift values should be numeric
        assert pd.api.types.is_numeric_dtype(rules['lift']), \
            "Lift values should be numeric"


# Feature: market-basket-analysis, Property 21: Rule Structure Completeness
# Validates: Requirements 8.5

@given(
    n_transactions=st.integers(min_value=20, max_value=100),
    n_unique_items=st.integers(min_value=5, max_value=15),
    items_per_transaction=st.integers(min_value=2, max_value=6),
    min_support=st.floats(min_value=0.05, max_value=0.2)
)
@settings(max_examples=100, deadline=None)
def test_property_rule_structure_completeness(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 21: Rule Structure Completeness
    For any association rules generated, each rule should include both antecedents and consequents.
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
    
    # Property: If rules were generated, each should have antecedents and consequents
    if len(rules) > 0:
        # Property: Antecedents column should exist
        assert 'antecedents' in rules.columns, \
            "Rules should have 'antecedents' column"
        
        # Property: Consequents column should exist
        assert 'consequents' in rules.columns, \
            "Rules should have 'consequents' column"
        
        # Property: All antecedents should be present (no nulls)
        assert rules['antecedents'].notnull().all(), \
            "All rules should have non-null antecedents"
        
        # Property: All consequents should be present (no nulls)
        assert rules['consequents'].notnull().all(), \
            "All rules should have non-null consequents"
        
        # Property: All antecedents should be frozensets
        assert all(isinstance(ant, frozenset) for ant in rules['antecedents']), \
            "All antecedents should be frozensets"
        
        # Property: All consequents should be frozensets
        assert all(isinstance(cons, frozenset) for cons in rules['consequents']), \
            "All consequents should be frozensets"
        
        # Property: All antecedents should be non-empty
        assert all(len(ant) > 0 for ant in rules['antecedents']), \
            "All antecedents should be non-empty"
        
        # Property: All consequents should be non-empty
        assert all(len(cons) > 0 for cons in rules['consequents']), \
            "All consequents should be non-empty"


if __name__ == "__main__":
    print("Running Property-Based Tests for Rule Generation...")
    print("=" * 60)
    
    # Run Property 18: Rule Support Calculation
    print("\nRunning Property Test 18: Rule Support Calculation...")
    try:
        test_property_rule_support_calculation()
        print("✓ Property Test 18 PASSED: Rules correctly have support values")
    except Exception as e:
        print(f"✗ Property Test 18 FAILED: {str(e)}")
        raise
    
    # Run Property 19: Rule Confidence Calculation
    print("\nRunning Property Test 19: Rule Confidence Calculation...")
    try:
        test_property_rule_confidence_calculation()
        print("✓ Property Test 19 PASSED: Rules correctly have confidence values")
    except Exception as e:
        print(f"✗ Property Test 19 FAILED: {str(e)}")
        raise
    
    # Run Property 20: Rule Lift Calculation
    print("\nRunning Property Test 20: Rule Lift Calculation...")
    try:
        test_property_rule_lift_calculation()
        print("✓ Property Test 20 PASSED: Rules correctly have lift values")
    except Exception as e:
        print(f"✗ Property Test 20 FAILED: {str(e)}")
        raise
    
    # Run Property 21: Rule Structure Completeness
    print("\nRunning Property Test 21: Rule Structure Completeness...")
    try:
        test_property_rule_structure_completeness()
        print("✓ Property Test 21 PASSED: Rules correctly have antecedents and consequents")
    except Exception as e:
        print(f"✗ Property Test 21 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All rule generation property tests completed successfully!")
