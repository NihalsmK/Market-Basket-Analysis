"""
Property-Based Tests for Business Insights Analysis Module

Tests validate correctness properties for business insights functions using
the Hypothesis library for property-based testing.
"""

import pytest
import pandas as pd
from hypothesis import given, strategies as st, settings
from business_insights import (
    identify_top_rules,
    calculate_aov_impact,
    categorize_rules_by_strength,
    identify_recurring_products
)


# Strategy for generating valid lift values (must be > 0)
lift_strategy = st.floats(min_value=0.1, max_value=10.0, allow_nan=False, allow_infinity=False)

# Strategy for generating valid confidence values (0 to 1)
confidence_strategy = st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)

# Strategy for generating product names
product_strategy = st.text(min_size=1, max_size=10, alphabet=st.characters(min_codepoint=65, max_codepoint=90))

# Strategy for generating frozensets of products
frozenset_strategy = st.frozensets(product_strategy, min_size=1, max_size=5)


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=1, max_size=50),
    n=st.integers(min_value=1, max_value=20)
)
def test_property_34_top_rules_identification(lifts, n):
    """
    Feature: market-basket-analysis, Property 34: Top Rules Identification
    
    For any set of association rules, the insights analysis should correctly
    identify the top N rules by lift value.
    
    Validates: Requirements 13.1
    """
    # Create rules DataFrame
    rules = pd.DataFrame({'lift': lifts})
    
    # Identify top rules
    top_rules = identify_top_rules(rules, n=n)
    
    # Property: Result should contain at most n rules
    assert len(top_rules) <= n
    
    # Property: Result should contain min(n, len(rules)) rules
    assert len(top_rules) == min(n, len(rules))
    
    # Property: All returned rules should be from the original set
    assert all(lift in lifts for lift in top_rules['lift'].tolist())
    
    # Property: Rules should be sorted by lift descending
    lift_values = top_rules['lift'].tolist()
    for i in range(len(lift_values) - 1):
        assert lift_values[i] >= lift_values[i + 1], \
            f"Rules not sorted: {lift_values[i]} < {lift_values[i + 1]}"
    
    # Property: If we have at least n rules, the smallest lift in top_rules
    # should be >= any lift not in top_rules
    if len(rules) >= n and len(top_rules) == n:
        min_top_lift = top_rules['lift'].min()
        remaining_lifts = [l for l in lifts if l not in top_rules['lift'].tolist()]
        if remaining_lifts:
            max_remaining_lift = max(remaining_lifts)
            assert min_top_lift >= max_remaining_lift, \
                f"Top rules don't contain highest lifts: {min_top_lift} < {max_remaining_lift}"


@settings(max_examples=100)
@given(
    confidences=st.lists(confidence_strategy, min_size=1, max_size=50),
    consequents_list=st.lists(frozenset_strategy, min_size=1, max_size=50),
    avg_price=st.floats(min_value=1.0, max_value=100.0, allow_nan=False, allow_infinity=False)
)
def test_property_35_aov_impact_calculation(confidences, consequents_list, avg_price):
    """
    Feature: market-basket-analysis, Property 35: AOV Impact Calculation
    
    For any top rule, the insights analysis should calculate a potential
    impact on Average Order Value.
    
    Validates: Requirements 13.2
    """
    # Ensure lists are same length
    min_len = min(len(confidences), len(consequents_list))
    confidences = confidences[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'confidence': confidences,
        'consequents': consequents_list
    })
    
    # Calculate AOV impact
    result = calculate_aov_impact(rules, avg_item_price=avg_price)
    
    # Property: Result should have AOV_impact column
    assert 'AOV_impact' in result.columns, "AOV_impact column not added"
    
    # Property: AOV_impact should be calculated correctly for each rule
    for idx, row in result.iterrows():
        expected_impact = row['confidence'] * avg_price * len(row['consequents'])
        actual_impact = row['AOV_impact']
        assert abs(actual_impact - expected_impact) < 0.01, \
            f"AOV impact incorrect: expected {expected_impact}, got {actual_impact}"
    
    # Property: AOV_impact should be non-negative
    assert all(result['AOV_impact'] >= 0), "AOV impact should be non-negative"
    
    # Property: Higher confidence should lead to higher AOV impact (for same consequent size)
    # Group by consequent size and check monotonicity
    result['consequent_size'] = result['consequents'].apply(len)
    for size in result['consequent_size'].unique():
        subset = result[result['consequent_size'] == size].sort_values('confidence')
        if len(subset) > 1:
            aov_impacts = subset['AOV_impact'].tolist()
            # Check that AOV impacts are non-decreasing
            for i in range(len(aov_impacts) - 1):
                assert aov_impacts[i] <= aov_impacts[i + 1] + 0.01, \
                    "AOV impact should increase with confidence"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=1, max_size=50)
)
def test_property_37_rule_strength_categorization(lifts):
    """
    Feature: market-basket-analysis, Property 37: Rule Strength Categorization
    
    For any association rule, it should be categorized as strong (lift > 3),
    moderate (lift 1.5-3), or weak (lift < 1.5).
    
    Validates: Requirements 13.4
    """
    # Create rules DataFrame
    rules = pd.DataFrame({'lift': lifts})
    
    # Categorize rules
    result = categorize_rules_by_strength(rules)
    
    # Property: Result should have strength_category column
    assert 'strength_category' in result.columns, "strength_category column not added"
    
    # Property: All categories should be valid
    valid_categories = {'Strong', 'Moderate', 'Weak'}
    assert all(cat in valid_categories for cat in result['strength_category']), \
        "Invalid category found"
    
    # Property: Categorization should be correct for each rule
    for idx, row in result.iterrows():
        lift = row['lift']
        category = row['strength_category']
        
        if lift > 3.0:
            assert category == 'Strong', \
                f"Lift {lift} should be Strong, got {category}"
        elif lift >= 1.5:
            assert category == 'Moderate', \
                f"Lift {lift} should be Moderate, got {category}"
        else:
            assert category == 'Weak', \
                f"Lift {lift} should be Weak, got {category}"
    
    # Property: Strong rules should have higher lift than Moderate rules
    strong_rules = result[result['strength_category'] == 'Strong']
    moderate_rules = result[result['strength_category'] == 'Moderate']
    
    if not strong_rules.empty and not moderate_rules.empty:
        min_strong_lift = strong_rules['lift'].min()
        max_moderate_lift = moderate_rules['lift'].max()
        assert min_strong_lift > max_moderate_lift, \
            "Strong rules should have higher lift than Moderate rules"
    
    # Property: Moderate rules should have higher lift than Weak rules
    weak_rules = result[result['strength_category'] == 'Weak']
    
    if not moderate_rules.empty and not weak_rules.empty:
        min_moderate_lift = moderate_rules['lift'].min()
        max_weak_lift = weak_rules['lift'].max()
        assert min_moderate_lift > max_weak_lift, \
            "Moderate rules should have higher lift than Weak rules"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=1, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=1, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=1, max_size=30),
    min_lift=st.floats(min_value=1.0, max_value=5.0, allow_nan=False, allow_infinity=False)
)
def test_property_36_recurring_product_identification(lifts, antecedents_list, consequents_list, min_lift):
    """
    Feature: market-basket-analysis, Property 36: Recurring Product Identification
    
    For any set of high-lift rules, the insights analysis should identify
    products that appear in multiple rules.
    
    Validates: Requirements 13.3
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Identify recurring products
    recurring = identify_recurring_products(rules, min_lift=min_lift)
    
    # Property: Result should be a list of tuples
    assert isinstance(recurring, list), "Result should be a list"
    assert all(isinstance(item, tuple) and len(item) == 2 for item in recurring), \
        "Each item should be a (product, count) tuple"
    
    # Property: Counts should be positive integers
    assert all(isinstance(count, int) and count > 0 for _, count in recurring), \
        "Counts should be positive integers"
    
    # Property: Result should be sorted by count descending
    counts = [count for _, count in recurring]
    for i in range(len(counts) - 1):
        assert counts[i] >= counts[i + 1], \
            f"Recurring products not sorted by count: {counts[i]} < {counts[i + 1]}"
    
    # Property: Only products from high-lift rules should appear
    high_lift_rules = rules[rules['lift'] >= min_lift]
    all_products_in_high_lift = set()
    for _, row in high_lift_rules.iterrows():
        all_products_in_high_lift.update(row['antecedents'])
        all_products_in_high_lift.update(row['consequents'])
    
    recurring_products = {product for product, _ in recurring}
    assert recurring_products.issubset(all_products_in_high_lift), \
        "Recurring products should only come from high-lift rules"
    
    # Property: If a product appears in the result, it should appear at least once
    # in high-lift rules
    for product, count in recurring:
        actual_count = 0
        for _, row in high_lift_rules.iterrows():
            if product in row['antecedents']:
                actual_count += 1
            if product in row['consequents']:
                actual_count += 1
        
        assert actual_count == count, \
            f"Product {product} count mismatch: expected {count}, got {actual_count}"


# Unit tests for edge cases
def test_identify_top_rules_empty():
    """Test identify_top_rules with empty DataFrame"""
    rules = pd.DataFrame()
    result = identify_top_rules(rules, n=10)
    assert result.empty


def test_calculate_aov_impact_empty():
    """Test calculate_aov_impact with empty DataFrame"""
    rules = pd.DataFrame()
    result = calculate_aov_impact(rules)
    assert result.empty


def test_categorize_rules_by_strength_empty():
    """Test categorize_rules_by_strength with empty DataFrame"""
    rules = pd.DataFrame()
    result = categorize_rules_by_strength(rules)
    assert result.empty


def test_identify_recurring_products_empty():
    """Test identify_recurring_products with empty DataFrame"""
    rules = pd.DataFrame()
    result = identify_recurring_products(rules)
    assert result == []


def test_identify_recurring_products_no_high_lift():
    """Test identify_recurring_products when no rules meet min_lift threshold"""
    rules = pd.DataFrame({
        'lift': [1.0, 1.2, 1.5],
        'antecedents': [frozenset(['A']), frozenset(['B']), frozenset(['C'])],
        'consequents': [frozenset(['D']), frozenset(['E']), frozenset(['F'])]
    })
    result = identify_recurring_products(rules, min_lift=5.0)
    assert result == []


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
