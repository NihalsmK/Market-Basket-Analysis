"""
Quick integration test to verify report generation works end-to-end
"""

import pandas as pd
from report_generation import create_recommendations, generate_business_report
from business_insights import (
    identify_top_rules,
    calculate_aov_impact,
    categorize_rules_by_strength,
    identify_recurring_products
)


def test_full_report_generation():
    """Test complete report generation workflow"""
    # Create sample rules
    rules = pd.DataFrame({
        'antecedents': [
            frozenset(['Milk']),
            frozenset(['Bread']),
            frozenset(['Eggs']),
            frozenset(['Butter']),
            frozenset(['Coffee']),
            frozenset(['Tea']),
            frozenset(['Sugar']),
            frozenset(['Flour'])
        ],
        'consequents': [
            frozenset(['Bread']),
            frozenset(['Butter']),
            frozenset(['Bacon']),
            frozenset(['Bread']),
            frozenset(['Sugar']),
            frozenset(['Honey']),
            frozenset(['Coffee']),
            frozenset(['Eggs'])
        ],
        'lift': [3.5, 3.2, 2.8, 2.5, 2.3, 2.1, 1.9, 1.7],
        'confidence': [0.85, 0.80, 0.75, 0.70, 0.68, 0.65, 0.62, 0.60],
        'support': [0.15, 0.12, 0.10, 0.09, 0.08, 0.07, 0.06, 0.05]
    })
    
    # Generate insights
    top_rules = identify_top_rules(rules, n=10)
    aov_rules = calculate_aov_impact(rules, avg_item_price=5.0)
    categorized_rules = categorize_rules_by_strength(rules)
    recurring = identify_recurring_products(rules, min_lift=2.0)
    
    insights = {
        'top_rules': top_rules,
        'aov_impact': aov_rules,
        'recurring_products': recurring,
        'strength_categories': categorized_rules
    }
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    print("\n=== RECOMMENDATIONS ===")
    print(f"\nBundles ({len(recommendations['bundles'])}):")
    for i, rec in enumerate(recommendations['bundles'][:3], 1):
        print(f"{i}. {rec[:100]}...")
    
    print(f"\nLayout ({len(recommendations['layout'])}):")
    for i, rec in enumerate(recommendations['layout'], 1):
        print(f"{i}. {rec[:100]}...")
    
    print(f"\nPromotions ({len(recommendations['promotions'])}):")
    for i, rec in enumerate(recommendations['promotions'], 1):
        print(f"{i}. {rec[:100]}...")
    
    print(f"\nCross-selling ({len(recommendations['cross_selling'])}):")
    for i, rec in enumerate(recommendations['cross_selling'], 1):
        print(f"{i}. {rec[:100]}...")
    
    # Generate full report
    report = generate_business_report(rules, insights)
    
    print("\n\n=== BUSINESS REPORT (First 1000 chars) ===")
    print(report[:1000])
    print("...")
    
    # Verify requirements
    assert len(recommendations['bundles']) >= 5, "Should have at least 5 bundle recommendations"
    assert len(recommendations['layout']) >= 3, "Should have at least 3 layout recommendations"
    assert len(recommendations['promotions']) >= 3, "Should have at least 3 promotion recommendations"
    assert len(recommendations['cross_selling']) >= 3, "Should have at least 3 cross-selling recommendations"
    
    assert 'EXECUTIVE SUMMARY' in report
    assert 'STRONGEST PRODUCT RELATIONSHIPS' in report
    assert 'AOV' in report or 'Average Order Value' in report
    assert 'ACTIONABLE RECOMMENDATIONS' in report
    
    print("\n✓ All integration tests passed!")


if __name__ == '__main__':
    test_full_report_generation()
