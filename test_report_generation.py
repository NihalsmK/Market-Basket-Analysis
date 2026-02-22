"""
Property-Based Tests for Report Generation Module

Tests validate correctness properties for business report generation functions
using the Hypothesis library for property-based testing.
"""

import pytest
import pandas as pd
from hypothesis import given, strategies as st, settings
from report_generation import create_recommendations, generate_business_report


# Strategy for generating valid lift values (must be > 0)
lift_strategy = st.floats(min_value=0.1, max_value=10.0, allow_nan=False, allow_infinity=False)

# Strategy for generating valid confidence values (0 to 1)
confidence_strategy = st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)

# Strategy for generating valid support values (0 to 1)
support_strategy = st.floats(min_value=0.01, max_value=1.0, allow_nan=False, allow_infinity=False)

# Strategy for generating product names
product_strategy = st.text(min_size=1, max_size=10, alphabet=st.characters(min_codepoint=65, max_codepoint=90))

# Strategy for generating frozensets of products
frozenset_strategy = st.frozensets(product_strategy, min_size=1, max_size=5)


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=1, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=1, max_size=30),
    supports=st.lists(support_strategy, min_size=1, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=1, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=1, max_size=30)
)
def test_property_38_report_section_completeness(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 38: Report Section Completeness
    
    For any business report generated, it should contain a section explaining
    the strongest product relationships.
    
    Validates: Requirements 14.1
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate report
    report = generate_business_report(rules, insights)
    
    # Property: Report should be a non-empty string
    assert isinstance(report, str), "Report should be a string"
    assert len(report) > 0, "Report should not be empty"
    
    # Property: Report should contain required sections
    required_sections = [
        'EXECUTIVE SUMMARY',
        'STRONGEST PRODUCT RELATIONSHIPS',
        'AVERAGE ORDER VALUE (AOV) IMPACT ANALYSIS',
        'ACTIONABLE RECOMMENDATIONS'
    ]
    
    for section in required_sections:
        assert section in report, f"Report missing required section: {section}"
    
    # Property: Report should contain product relationship explanations
    if not rules.empty:
        assert 'product' in report.lower() or 'association' in report.lower(), \
            "Report should explain product relationships"
        assert 'customers' in report.lower(), \
            "Report should use non-technical language about customers"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=5, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=5, max_size=30),
    supports=st.lists(support_strategy, min_size=5, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=5, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=5, max_size=30)
)
def test_property_39_bundle_recommendations_count(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 39: Bundle Recommendations Count
    
    For any business report generated, it should include at least 5 actionable
    recommendations for product bundles.
    
    Validates: Requirements 14.2
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Property: Should return a dictionary
    assert isinstance(recommendations, dict), "Recommendations should be a dictionary"
    
    # Property: Should have 'bundles' key
    assert 'bundles' in recommendations, "Recommendations should have 'bundles' key"
    
    # Property: Should have at least 5 bundle recommendations
    assert len(recommendations['bundles']) >= 5, \
        f"Should have at least 5 bundle recommendations, got {len(recommendations['bundles'])}"
    
    # Property: Each bundle recommendation should be a non-empty string
    for rec in recommendations['bundles']:
        assert isinstance(rec, str), "Each recommendation should be a string"
        assert len(rec) > 0, "Each recommendation should be non-empty"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=3, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=3, max_size=30),
    supports=st.lists(support_strategy, min_size=3, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=3, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=3, max_size=30)
)
def test_property_40_layout_recommendations_count(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 40: Layout Recommendations Count
    
    For any business report generated, it should include at least 3
    recommendations for store layout improvements.
    
    Validates: Requirements 14.3
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Property: Should have 'layout' key
    assert 'layout' in recommendations, "Recommendations should have 'layout' key"
    
    # Property: Should have at least 3 layout recommendations
    assert len(recommendations['layout']) >= 3, \
        f"Should have at least 3 layout recommendations, got {len(recommendations['layout'])}"
    
    # Property: Each layout recommendation should be a non-empty string
    for rec in recommendations['layout']:
        assert isinstance(rec, str), "Each recommendation should be a string"
        assert len(rec) > 0, "Each recommendation should be non-empty"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=3, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=3, max_size=30),
    supports=st.lists(support_strategy, min_size=3, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=3, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=3, max_size=30)
)
def test_property_41_promotion_recommendations_count(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 41: Promotion Recommendations Count
    
    For any business report generated, it should include at least 3
    recommendations for promotion strategies.
    
    Validates: Requirements 14.4
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Property: Should have 'promotions' key
    assert 'promotions' in recommendations, "Recommendations should have 'promotions' key"
    
    # Property: Should have at least 3 promotion recommendations
    assert len(recommendations['promotions']) >= 3, \
        f"Should have at least 3 promotion recommendations, got {len(recommendations['promotions'])}"
    
    # Property: Each promotion recommendation should be a non-empty string
    for rec in recommendations['promotions']:
        assert isinstance(rec, str), "Each recommendation should be a string"
        assert len(rec) > 0, "Each recommendation should be non-empty"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=3, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=3, max_size=30),
    supports=st.lists(support_strategy, min_size=3, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=3, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=3, max_size=30)
)
def test_property_42_cross_selling_recommendations_count(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 42: Cross-Selling Recommendations Count
    
    For any business report generated, it should include at least 3
    recommendations for cross-selling strategies.
    
    Validates: Requirements 14.5
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Property: Should have 'cross_selling' key
    assert 'cross_selling' in recommendations, "Recommendations should have 'cross_selling' key"
    
    # Property: Should have at least 3 cross-selling recommendations
    assert len(recommendations['cross_selling']) >= 3, \
        f"Should have at least 3 cross-selling recommendations, got {len(recommendations['cross_selling'])}"
    
    # Property: Each cross-selling recommendation should be a non-empty string
    for rec in recommendations['cross_selling']:
        assert isinstance(rec, str), "Each recommendation should be a string"
        assert len(rec) > 0, "Each recommendation should be non-empty"


@settings(max_examples=100)
@given(
    lifts=st.lists(lift_strategy, min_size=5, max_size=30),
    confidences=st.lists(confidence_strategy, min_size=5, max_size=30),
    supports=st.lists(support_strategy, min_size=5, max_size=30),
    antecedents_list=st.lists(frozenset_strategy, min_size=5, max_size=30),
    consequents_list=st.lists(frozenset_strategy, min_size=5, max_size=30)
)
def test_property_43_aov_impact_explanation(lifts, confidences, supports, antecedents_list, consequents_list):
    """
    Feature: market-basket-analysis, Property 43: AOV Impact Explanation
    
    For any recommendation in the business report, it should include an
    explanation of expected impact on Average Order Value.
    
    Validates: Requirements 14.6
    """
    # Ensure lists are same length
    min_len = min(len(lifts), len(confidences), len(supports), len(antecedents_list), len(consequents_list))
    lifts = lifts[:min_len]
    confidences = confidences[:min_len]
    supports = supports[:min_len]
    antecedents_list = antecedents_list[:min_len]
    consequents_list = consequents_list[:min_len]
    
    # Create rules DataFrame
    rules = pd.DataFrame({
        'lift': lifts,
        'confidence': confidences,
        'support': supports,
        'antecedents': antecedents_list,
        'consequents': consequents_list
    })
    
    # Create insights dictionary
    top_rules = rules.nlargest(min(10, len(rules)), 'lift')
    insights = {
        'top_rules': top_rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Property: Bundle recommendations should mention AOV impact
    aov_keywords = ['aov', 'average order value', 'increase', '$', 'revenue', 'transaction']
    
    for rec in recommendations['bundles']:
        has_aov_mention = any(keyword in rec.lower() for keyword in aov_keywords)
        assert has_aov_mention, \
            f"Bundle recommendation should mention AOV impact: {rec[:100]}"
    
    # Property: Promotion recommendations should mention AOV impact
    for rec in recommendations['promotions']:
        has_aov_mention = any(keyword in rec.lower() for keyword in aov_keywords)
        assert has_aov_mention, \
            f"Promotion recommendation should mention AOV impact: {rec[:100]}"
    
    # Property: Cross-selling recommendations should mention AOV impact
    for rec in recommendations['cross_selling']:
        has_aov_mention = any(keyword in rec.lower() for keyword in aov_keywords)
        assert has_aov_mention, \
            f"Cross-selling recommendation should mention AOV impact: {rec[:100]}"
    
    # Property: Report should contain AOV impact section
    report = generate_business_report(rules, insights)
    assert 'AOV' in report or 'Average Order Value' in report, \
        "Report should contain AOV impact analysis section"


# Unit tests for edge cases
def test_create_recommendations_empty_rules():
    """Test create_recommendations with empty DataFrame"""
    rules = pd.DataFrame()
    insights = {
        'top_rules': rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    recommendations = create_recommendations(rules, insights)
    
    assert isinstance(recommendations, dict)
    assert 'bundles' in recommendations
    assert 'layout' in recommendations
    assert 'promotions' in recommendations
    assert 'cross_selling' in recommendations


def test_generate_business_report_empty_rules():
    """Test generate_business_report with empty DataFrame"""
    rules = pd.DataFrame()
    insights = {
        'top_rules': rules,
        'aov_impact': rules,
        'recurring_products': [],
        'strength_categories': rules
    }
    
    report = generate_business_report(rules, insights)
    
    assert isinstance(report, str)
    assert len(report) > 0
    assert 'EXECUTIVE SUMMARY' in report


def test_create_recommendations_minimal_rules():
    """Test create_recommendations with minimal valid rules"""
    rules = pd.DataFrame({
        'antecedents': [frozenset(['A'])],
        'consequents': [frozenset(['B'])],
        'lift': [2.5],
        'confidence': [0.8],
        'support': [0.1]
    })
    
    insights = {
        'top_rules': rules,
        'aov_impact': rules,
        'recurring_products': [('A', 3)],
        'strength_categories': rules
    }
    
    recommendations = create_recommendations(rules, insights)
    
    # Should still generate minimum required recommendations
    assert len(recommendations['bundles']) >= 5
    assert len(recommendations['layout']) >= 3
    assert len(recommendations['promotions']) >= 3
    assert len(recommendations['cross_selling']) >= 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
