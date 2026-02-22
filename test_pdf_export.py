"""
Property-Based Tests for PDF Export Module

Tests Properties 44-46:
- Property 44: PDF Export File Creation
- Property 45: PDF Section Completeness
- Property 46: PDF Title Page Elements
"""

import pytest
import pandas as pd
import os
from hypothesis import given, strategies as st, settings
from report_generation import generate_business_report, export_report_pdf
from pypdf import PdfReader


# Strategy for generating valid association rules DataFrames
@st.composite
def association_rules_strategy(draw):
    """Generate random association rules DataFrames for testing."""
    num_rules = draw(st.integers(min_value=1, max_value=20))
    
    # Generate unique item names - ensure we have enough items
    num_items = draw(st.integers(min_value=5, max_value=15))
    items = [f"Item_{i}" for i in range(num_items)]
    
    rules_data = []
    for _ in range(num_rules):
        # Generate antecedents and consequents with sizes that fit available items
        max_antecedents = min(3, num_items - 1)
        num_antecedents = draw(st.integers(min_value=1, max_value=max_antecedents))
        
        antecedents = frozenset(draw(st.lists(
            st.sampled_from(items),
            min_size=num_antecedents,
            max_size=num_antecedents,
            unique=True
        )))
        
        # Ensure consequents are different from antecedents
        remaining_items = [item for item in items if item not in antecedents]
        max_consequents = min(2, len(remaining_items))
        num_consequents = draw(st.integers(min_value=1, max_value=max(1, max_consequents)))
        
        if len(remaining_items) >= num_consequents:
            consequents = frozenset(draw(st.lists(
                st.sampled_from(remaining_items),
                min_size=num_consequents,
                max_size=num_consequents,
                unique=True
            )))
        else:
            consequents = frozenset(remaining_items[:1] if remaining_items else [f"Extra_Item_{_}"])
        
        # Generate metrics
        support = draw(st.floats(min_value=0.01, max_value=0.5))
        confidence = draw(st.floats(min_value=0.6, max_value=1.0))
        lift = draw(st.floats(min_value=1.2, max_value=5.0))
        
        rules_data.append({
            'antecedents': antecedents,
            'consequents': consequents,
            'support': support,
            'confidence': confidence,
            'lift': lift
        })
    
    return pd.DataFrame(rules_data)


# Strategy for generating insights dictionaries
@st.composite
def insights_strategy(draw, rules_df):
    """Generate insights dictionary from rules DataFrame."""
    top_n = min(10, len(rules_df))
    top_rules = rules_df.nlargest(top_n, 'lift')
    
    # Generate recurring products
    all_products = set()
    for _, row in top_rules.iterrows():
        all_products.update(row['antecedents'])
        all_products.update(row['consequents'])
    
    recurring_products = [(prod, draw(st.integers(min_value=2, max_value=10))) 
                          for prod in list(all_products)[:3]]
    
    return {
        'top_rules': top_rules,
        'aov_impact': top_rules,
        'recurring_products': recurring_products,
        'strength_categories': top_rules
    }


@settings(max_examples=100, deadline=None)
@given(rules_df=association_rules_strategy())
def test_property_44_pdf_export_file_creation(rules_df):
    """
    Feature: market-basket-analysis, Property 44: PDF Export File Creation
    
    Property: For any business report, exporting to PDF should create a valid 
    PDF file at the specified path.
    
    Validates: Requirements 15.1
    """
    # Generate insights
    insights = {
        'top_rules': rules_df.nlargest(min(10, len(rules_df)), 'lift'),
        'aov_impact': rules_df,
        'recurring_products': [],
        'strength_categories': rules_df
    }
    
    # Generate report text
    report_text = generate_business_report(rules_df, insights)
    
    # Export to PDF with unique filename
    test_filename = f"test_report_{hash(report_text) % 10000}.pdf"
    
    try:
        # Export PDF
        export_report_pdf(report_text, test_filename)
        
        # Verify file was created
        assert os.path.exists(test_filename), f"PDF file {test_filename} was not created"
        
        # Verify file is not empty
        assert os.path.getsize(test_filename) > 0, "PDF file is empty"
        
        # Verify file is a valid PDF by reading it
        try:
            reader = PdfReader(test_filename)
            assert len(reader.pages) > 0, "PDF has no pages"
        except Exception as e:
            pytest.fail(f"PDF file is not valid: {e}")
    
    finally:
        # Cleanup
        if os.path.exists(test_filename):
            os.remove(test_filename)


@settings(max_examples=100, deadline=None)
@given(rules_df=association_rules_strategy())
def test_property_45_pdf_section_completeness(rules_df):
    """
    Feature: market-basket-analysis, Property 45: PDF Section Completeness
    
    Property: For any exported PDF report, it should contain all required sections
    (Executive Summary, Product Relationships, AOV Impact, Recommendations).
    
    Validates: Requirements 15.2
    """
    # Generate insights
    insights = {
        'top_rules': rules_df.nlargest(min(10, len(rules_df)), 'lift'),
        'aov_impact': rules_df,
        'recurring_products': [],
        'strength_categories': rules_df
    }
    
    # Generate report text
    report_text = generate_business_report(rules_df, insights)
    
    # Export to PDF with unique filename
    test_filename = f"test_report_{hash(report_text) % 10000}.pdf"
    
    try:
        # Export PDF
        export_report_pdf(report_text, test_filename)
        
        # Read PDF content
        reader = PdfReader(test_filename)
        pdf_text = ""
        for page in reader.pages:
            pdf_text += page.extract_text()
        
        # Verify all required sections are present
        required_sections = [
            "EXECUTIVE SUMMARY",
            "STRONGEST PRODUCT RELATIONSHIPS",
            "AVERAGE ORDER VALUE",
            "ACTIONABLE RECOMMENDATIONS"
        ]
        
        for section in required_sections:
            assert section in pdf_text, f"Required section '{section}' not found in PDF"
        
        # Verify recommendation subsections
        recommendation_subsections = [
            "PRODUCT BUNDLE RECOMMENDATIONS",
            "STORE LAYOUT RECOMMENDATIONS",
            "PROMOTION STRATEGY RECOMMENDATIONS",
            "CROSS-SELLING STRATEGY RECOMMENDATIONS"
        ]
        
        for subsection in recommendation_subsections:
            assert subsection in pdf_text, f"Required subsection '{subsection}' not found in PDF"
    
    finally:
        # Cleanup
        if os.path.exists(test_filename):
            os.remove(test_filename)


@settings(max_examples=100, deadline=None)
@given(rules_df=association_rules_strategy())
def test_property_46_pdf_title_page_elements(rules_df):
    """
    Feature: market-basket-analysis, Property 46: PDF Title Page Elements
    
    Property: For any exported PDF report, it should include a title page with
    project name and generation date.
    
    Validates: Requirements 15.3
    """
    # Generate insights
    insights = {
        'top_rules': rules_df.nlargest(min(10, len(rules_df)), 'lift'),
        'aov_impact': rules_df,
        'recurring_products': [],
        'strength_categories': rules_df
    }
    
    # Generate report text
    report_text = generate_business_report(rules_df, insights)
    
    # Export to PDF with unique filename
    test_filename = f"test_report_{hash(report_text) % 10000}.pdf"
    
    try:
        # Export PDF
        export_report_pdf(report_text, test_filename)
        
        # Read PDF content (especially first page)
        reader = PdfReader(test_filename)
        first_page_text = reader.pages[0].extract_text()
        
        # Verify title page elements
        assert "BUSINESS STRATEGY REPORT" in first_page_text, \
            "Title page missing project name"
        
        assert "Market Basket Analysis Insights" in first_page_text, \
            "Title page missing project description"
        
        assert "Generated:" in first_page_text, \
            "Title page missing generation date"
        
        # Verify date format is present (should contain month, day, year)
        import re
        date_pattern = r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}'
        assert re.search(date_pattern, first_page_text), \
            "Title page missing properly formatted generation date"
    
    finally:
        # Cleanup
        if os.path.exists(test_filename):
            os.remove(test_filename)


# Unit tests for specific scenarios
def test_pdf_export_with_empty_rules():
    """Test PDF export handles empty rules DataFrame gracefully."""
    rules_df = pd.DataFrame(columns=['antecedents', 'consequents', 'support', 'confidence', 'lift'])
    insights = {
        'top_rules': rules_df,
        'aov_impact': rules_df,
        'recurring_products': [],
        'strength_categories': rules_df
    }
    
    report_text = generate_business_report(rules_df, insights)
    test_filename = "test_empty_report.pdf"
    
    try:
        export_report_pdf(report_text, test_filename)
        
        # Verify file was created
        assert os.path.exists(test_filename)
        
        # Verify it's a valid PDF
        reader = PdfReader(test_filename)
        assert len(reader.pages) > 0
        
        # Verify it contains appropriate message
        pdf_text = ""
        for page in reader.pages:
            pdf_text += page.extract_text()
        
        assert "No association rules" in pdf_text or "BUSINESS STRATEGY REPORT" in pdf_text
    
    finally:
        if os.path.exists(test_filename):
            os.remove(test_filename)


def test_pdf_export_with_custom_filename():
    """Test PDF export with custom filename."""
    rules_df = pd.DataFrame({
        'antecedents': [frozenset(['A'])],
        'consequents': [frozenset(['B'])],
        'support': [0.1],
        'confidence': [0.8],
        'lift': [2.5]
    })
    
    insights = {
        'top_rules': rules_df,
        'aov_impact': rules_df,
        'recurring_products': [],
        'strength_categories': rules_df
    }
    
    report_text = generate_business_report(rules_df, insights)
    custom_filename = "custom_business_report.pdf"
    
    try:
        export_report_pdf(report_text, custom_filename)
        
        # Verify file was created with custom name
        assert os.path.exists(custom_filename)
        
        # Verify it's a valid PDF
        reader = PdfReader(custom_filename)
        assert len(reader.pages) > 0
    
    finally:
        if os.path.exists(custom_filename):
            os.remove(custom_filename)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
