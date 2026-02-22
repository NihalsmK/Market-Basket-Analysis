"""
Report Generation Module

This module provides functions for generating business recommendations and
comprehensive business strategy reports from association rule analysis.
"""

import pandas as pd
from typing import Dict, List
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def safe_print(msg):
    """Print with Unicode fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))


def create_recommendations(rules: pd.DataFrame, insights: Dict) -> Dict[str, List[str]]:
    """
    Generate actionable business recommendations from association rules.
    
    Creates recommendations across four categories:
    - Product bundles (at least 5)
    - Store layout improvements (at least 3)
    - Promotion strategies (at least 3)
    - Cross-selling strategies (at least 3)
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with columns:
        ['antecedents', 'consequents', 'support', 'confidence', 'lift']
    insights : Dict
        Dictionary containing analysis insights with keys:
        - 'top_rules': Top rules by lift
        - 'aov_impact': Rules with AOV impact calculations
        - 'recurring_products': List of (product, count) tuples
        - 'strength_categories': Rules categorized by strength
    
    Returns:
    --------
    Dict[str, List[str]]
        Dictionary with recommendation categories as keys and lists of
        recommendation strings as values
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({
    ...     'antecedents': [frozenset(['Milk'])],
    ...     'consequents': [frozenset(['Bread'])],
    ...     'lift': [2.5],
    ...     'confidence': [0.8]
    ... })
    >>> insights = {'top_rules': rules, 'aov_impact': rules, 
    ...             'recurring_products': [('Milk', 5)], 'strength_categories': rules}
    >>> recs = create_recommendations(rules, insights)
    >>> len(recs['bundles']) >= 5
    True
    """
    recommendations = {
        'bundles': [],
        'layout': [],
        'promotions': [],
        'cross_selling': []
    }
    
    if rules.empty:
        return recommendations
    
    # Get top rules for recommendations
    top_rules = insights.get('top_rules', rules.nlargest(10, 'lift'))
    aov_rules = insights.get('aov_impact', rules)
    recurring = insights.get('recurring_products', [])
    
    # Generate Product Bundle Recommendations (at least 5)
    bundle_count = 0
    for idx, row in top_rules.iterrows():
        if bundle_count >= 5:
            break
        
        antecedents = ', '.join(sorted(row['antecedents']))
        consequents = ', '.join(sorted(row['consequents']))
        lift = row['lift']
        confidence = row['confidence']
        
        # Calculate AOV impact if available
        aov_impact = row.get('AOV_impact', confidence * 10.0 * len(row['consequents']))
        
        recommendation = (
            f"Create a '{antecedents} + {consequents}' bundle. "
            f"Customers who buy {antecedents} have a {confidence*100:.1f}% likelihood "
            f"of purchasing {consequents} (lift: {lift:.2f}). "
            f"Expected AOV increase: ${aov_impact:.2f} per transaction."
        )
        recommendations['bundles'].append(recommendation)
        bundle_count += 1
    
    # Ensure we have at least 5 bundle recommendations
    # If we have fewer rules than needed, reuse existing rules with variations
    while bundle_count < 5:
        if bundle_count < len(rules):
            row = rules.iloc[bundle_count]
            antecedents = ', '.join(sorted(row['antecedents']))
            consequents = ', '.join(sorted(row['consequents']))
            confidence = row['confidence']
            aov_impact = row.get('AOV_impact', confidence * 10.0 * len(row['consequents']))
            
            recommendation = (
                f"Bundle {antecedents} with {consequents}. "
                f"Expected AOV increase: ${aov_impact:.2f} per transaction."
            )
            recommendations['bundles'].append(recommendation)
        else:
            # Generate generic recommendations when we run out of specific rules
            recommendation = (
                f"Create value bundles combining complementary products to increase "
                f"basket size and provide customer convenience."
            )
            recommendations['bundles'].append(recommendation)
        bundle_count += 1
    
    # Generate Store Layout Recommendations (at least 3)
    layout_count = 0
    for idx, row in top_rules.iterrows():
        if layout_count >= 3:
            break
        
        antecedents = ', '.join(sorted(row['antecedents']))
        consequents = ', '.join(sorted(row['consequents']))
        lift = row['lift']
        
        recommendation = (
            f"Place {consequents} near {antecedents} in store layout. "
            f"Strong association (lift: {lift:.2f}) suggests customers buying "
            f"{antecedents} are {lift:.1f}x more likely to purchase {consequents}. "
            f"This proximity can increase impulse purchases."
        )
        recommendations['layout'].append(recommendation)
        layout_count += 1
    
    # Add recurring product layout recommendation if available
    if recurring and layout_count < 3:
        top_recurring = recurring[0][0] if recurring else "popular items"
        recommendation = (
            f"Create a prominent display for {top_recurring}, which appears "
            f"frequently in high-value associations. Position it in high-traffic "
            f"areas to maximize cross-selling opportunities."
        )
        recommendations['layout'].append(recommendation)
        layout_count += 1
    
    # Ensure at least 3 layout recommendations
    while layout_count < 3:
        recommendation = (
            f"Organize products by complementary categories to encourage "
            f"basket building and increase average transaction value."
        )
        recommendations['layout'].append(recommendation)
        layout_count += 1
    
    # Generate Promotion Strategy Recommendations (at least 3)
    promo_count = 0
    for idx, row in top_rules.iterrows():
        if promo_count >= 3:
            break
        
        antecedents = ', '.join(sorted(row['antecedents']))
        consequents = ', '.join(sorted(row['consequents']))
        confidence = row['confidence']
        aov_impact = row.get('AOV_impact', confidence * 10.0 * len(row['consequents']))
        
        recommendation = (
            f"Offer 'Buy {antecedents}, Get {confidence*100:.0f}% off {consequents}' promotion. "
            f"High confidence ({confidence*100:.1f}%) indicates strong purchase intent. "
            f"Expected AOV impact: ${aov_impact:.2f} per participating transaction."
        )
        recommendations['promotions'].append(recommendation)
        promo_count += 1
    
    # Ensure at least 3 promotion recommendations
    while promo_count < 3:
        recommendation = (
            f"Implement targeted email campaigns featuring complementary product "
            f"suggestions based on past purchase patterns to drive repeat purchases."
        )
        recommendations['promotions'].append(recommendation)
        promo_count += 1
    
    # Generate Cross-Selling Strategy Recommendations (at least 3)
    cross_sell_count = 0
    for idx, row in top_rules.iterrows():
        if cross_sell_count >= 3:
            break
        
        antecedents = ', '.join(sorted(row['antecedents']))
        consequents = ', '.join(sorted(row['consequents']))
        lift = row['lift']
        aov_impact = row.get('AOV_impact', row['confidence'] * 10.0 * len(row['consequents']))
        
        recommendation = (
            f"Train staff to suggest {consequents} when customers purchase {antecedents}. "
            f"Strong association (lift: {lift:.2f}) provides natural conversation starter. "
            f"Potential AOV increase: ${aov_impact:.2f} per successful cross-sell."
        )
        recommendations['cross_selling'].append(recommendation)
        cross_sell_count += 1
    
    # Ensure at least 3 cross-selling recommendations
    while cross_sell_count < 3:
        recommendation = (
            f"Implement 'Customers who bought this also bought' recommendations "
            f"at checkout to increase basket size and customer satisfaction."
        )
        recommendations['cross_selling'].append(recommendation)
        cross_sell_count += 1
    
    return recommendations


def generate_business_report(rules: pd.DataFrame, insights: Dict) -> str:
    """
    Generate a comprehensive business strategy report from association rules.
    
    Creates a structured report with the following sections:
    - Executive Summary
    - Strongest Product Relationships (non-technical explanations)
    - AOV Impact Analysis
    - Recommendations (Bundles, Layout, Promotions, Cross-selling)
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with columns:
        ['antecedents', 'consequents', 'support', 'confidence', 'lift']
    insights : Dict
        Dictionary containing analysis insights with keys:
        - 'top_rules': Top rules by lift
        - 'aov_impact': Rules with AOV impact calculations
        - 'recurring_products': List of (product, count) tuples
        - 'strength_categories': Rules categorized by strength
    
    Returns:
    --------
    str
        Formatted business report text with all sections
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({
    ...     'antecedents': [frozenset(['Milk'])],
    ...     'consequents': [frozenset(['Bread'])],
    ...     'lift': [2.5],
    ...     'confidence': [0.8],
    ...     'support': [0.1]
    ... })
    >>> insights = {'top_rules': rules, 'aov_impact': rules,
    ...             'recurring_products': [('Milk', 5)], 'strength_categories': rules}
    >>> report = generate_business_report(rules, insights)
    >>> 'Executive Summary' in report
    True
    """
    report_lines = []
    
    # Title and Generation Date
    report_lines.append("=" * 80)
    report_lines.append("BUSINESS STRATEGY REPORT")
    report_lines.append("Market Basket Analysis Insights")
    report_lines.append(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    report_lines.append("=" * 80)
    report_lines.append("")
    
    # Executive Summary
    report_lines.append("EXECUTIVE SUMMARY")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    if rules.empty:
        report_lines.append("No association rules were generated from the transaction data.")
        report_lines.append("Consider lowering the support or confidence thresholds.")
    else:
        total_rules = len(rules)
        avg_lift = rules['lift'].mean()
        avg_confidence = rules['confidence'].mean()
        top_rules = insights.get('top_rules', rules.nlargest(10, 'lift'))
        
        report_lines.append(
            f"This analysis identified {total_rules} product associations from transaction data. "
            f"The average lift across all rules is {avg_lift:.2f}, indicating that products "
            f"in these associations are purchased together {avg_lift:.1f}x more often than "
            f"would be expected by chance."
        )
        report_lines.append("")
        report_lines.append(
            f"The average confidence is {avg_confidence*100:.1f}%, meaning that when customers "
            f"purchase the first product(s), they have a {avg_confidence*100:.1f}% likelihood "
            f"of also purchasing the associated product(s)."
        )
        report_lines.append("")
        report_lines.append(
            f"The top {len(top_rules)} strongest associations have been analyzed to generate "
            f"actionable recommendations for product bundling, store layout optimization, "
            f"promotional strategies, and cross-selling opportunities."
        )
    
    report_lines.append("")
    report_lines.append("")
    
    # Strongest Product Relationships
    report_lines.append("STRONGEST PRODUCT RELATIONSHIPS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    if not rules.empty:
        top_rules = insights.get('top_rules', rules.nlargest(10, 'lift'))
        
        report_lines.append(
            "The following product relationships represent the strongest associations "
            "discovered in the transaction data. These insights reveal which products "
            "customers naturally purchase together."
        )
        report_lines.append("")
        
        for i, (idx, row) in enumerate(top_rules.iterrows(), 1):
            antecedents = ', '.join(sorted(row['antecedents']))
            consequents = ', '.join(sorted(row['consequents']))
            lift = row['lift']
            confidence = row['confidence']
            support = row['support']
            
            report_lines.append(f"{i}. {antecedents} → {consequents}")
            report_lines.append(
                f"   When customers buy {antecedents}, they are {lift:.1f}x more likely "
                f"to also purchase {consequents}."
            )
            report_lines.append(
                f"   Specifically, {confidence*100:.1f}% of customers who buy {antecedents} "
                f"also buy {consequents}."
            )
            report_lines.append(
                f"   This pattern appears in {support*100:.1f}% of all transactions."
            )
            report_lines.append("")
    else:
        report_lines.append("No strong product relationships were identified.")
    
    report_lines.append("")
    
    # AOV Impact Analysis
    report_lines.append("AVERAGE ORDER VALUE (AOV) IMPACT ANALYSIS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    if not rules.empty:
        aov_rules = insights.get('aov_impact', rules)
        
        if 'AOV_impact' in aov_rules.columns:
            total_aov_potential = aov_rules['AOV_impact'].sum()
            avg_aov_impact = aov_rules['AOV_impact'].mean()
            max_aov_rule = aov_rules.loc[aov_rules['AOV_impact'].idxmax()]
            
            report_lines.append(
                f"By implementing the recommended product associations, the business can "
                f"potentially increase Average Order Value by an average of ${avg_aov_impact:.2f} "
                f"per transaction."
            )
            report_lines.append("")
            
            antecedents = ', '.join(sorted(max_aov_rule['antecedents']))
            consequents = ', '.join(sorted(max_aov_rule['consequents']))
            max_impact = max_aov_rule['AOV_impact']
            
            report_lines.append(
                f"The highest-impact opportunity is the {antecedents} → {consequents} "
                f"association, with a potential AOV increase of ${max_impact:.2f} per transaction."
            )
            report_lines.append("")
            report_lines.append(
                "These estimates are based on the confidence of each association and the "
                "number of additional items that would be added to the basket."
            )
        else:
            report_lines.append(
                "AOV impact calculations are available when average item prices are provided."
            )
    else:
        report_lines.append("No AOV impact analysis available without association rules.")
    
    report_lines.append("")
    report_lines.append("")
    
    # Recommendations Section
    report_lines.append("ACTIONABLE RECOMMENDATIONS")
    report_lines.append("=" * 80)
    report_lines.append("")
    
    # Generate recommendations
    recommendations = create_recommendations(rules, insights)
    
    # Product Bundle Recommendations
    report_lines.append("1. PRODUCT BUNDLE RECOMMENDATIONS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    for i, rec in enumerate(recommendations['bundles'], 1):
        report_lines.append(f"   {i}. {rec}")
        report_lines.append("")
    
    report_lines.append("")
    
    # Store Layout Recommendations
    report_lines.append("2. STORE LAYOUT RECOMMENDATIONS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    for i, rec in enumerate(recommendations['layout'], 1):
        report_lines.append(f"   {i}. {rec}")
        report_lines.append("")
    
    report_lines.append("")
    
    # Promotion Strategy Recommendations
    report_lines.append("3. PROMOTION STRATEGY RECOMMENDATIONS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    for i, rec in enumerate(recommendations['promotions'], 1):
        report_lines.append(f"   {i}. {rec}")
        report_lines.append("")
    
    report_lines.append("")
    
    # Cross-Selling Strategy Recommendations
    report_lines.append("4. CROSS-SELLING STRATEGY RECOMMENDATIONS")
    report_lines.append("-" * 80)
    report_lines.append("")
    
    for i, rec in enumerate(recommendations['cross_selling'], 1):
        report_lines.append(f"   {i}. {rec}")
        report_lines.append("")
    
    report_lines.append("")
    report_lines.append("=" * 80)
    report_lines.append("END OF REPORT")
    report_lines.append("=" * 80)
    
    return '\n'.join(report_lines)



def export_report_pdf(report_text: str, filename: str = "business_strategy_report.pdf") -> None:
    """
    Export business strategy report to PDF format.
    
    Creates a professionally formatted PDF with:
    - Title page with project name and generation date
    - All report sections with proper formatting
    - Professional fonts and consistent styling
    - Page breaks between major sections
    
    Parameters:
    -----------
    report_text : str
        The formatted report text generated by generate_business_report()
    filename : str, optional
        Output PDF filename (default: "business_strategy_report.pdf")
    
    Returns:
    --------
    None
        Prints confirmation message with file path
    
    Examples:
    ---------
    >>> rules = pd.DataFrame({
    ...     'antecedents': [frozenset(['Milk'])],
    ...     'consequents': [frozenset(['Bread'])],
    ...     'lift': [2.5],
    ...     'confidence': [0.8],
    ...     'support': [0.1]
    ... })
    >>> insights = {'top_rules': rules, 'aov_impact': rules,
    ...             'recurring_products': [('Milk', 5)], 'strength_categories': rules}
    >>> report = generate_business_report(rules, insights)
    >>> export_report_pdf(report, "test_report.pdf")
    PDF report exported successfully to: test_report.pdf
    """
    # Create PDF document
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18
    )
    
    # Container for PDF elements
    story = []
    
    # Define styles
    styles = getSampleStyleSheet()
    
    # Custom title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor='#1a1a1a',
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Custom subtitle style
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=14,
        textColor='#4a4a4a',
        spaceAfter=12,
        alignment=TA_CENTER,
        fontName='Helvetica'
    )
    
    # Custom heading style
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor='#1a1a1a',
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    # Custom subheading style
    subheading_style = ParagraphStyle(
        'CustomSubheading',
        parent=styles['Heading3'],
        fontSize=14,
        textColor='#2a2a2a',
        spaceAfter=10,
        spaceBefore=10,
        fontName='Helvetica-Bold'
    )
    
    # Custom body style
    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontSize=11,
        textColor='#3a3a3a',
        spaceAfter=8,
        alignment=TA_LEFT,
        fontName='Helvetica',
        leading=14
    )
    
    # Parse report text into sections
    lines = report_text.split('\n')
    
    # Track if we're on title page
    on_title_page = True
    current_section = None
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines on title page
        if on_title_page and not line:
            continue
        
        # Title page elements
        if line.startswith('=' * 80) and on_title_page:
            continue
        elif line == "BUSINESS STRATEGY REPORT" and on_title_page:
            story.append(Spacer(1, 2 * inch))
            story.append(Paragraph(line, title_style))
        elif line == "Market Basket Analysis Insights" and on_title_page:
            story.append(Paragraph(line, subtitle_style))
        elif line.startswith("Generated:") and on_title_page:
            story.append(Paragraph(line, subtitle_style))
            story.append(PageBreak())
            on_title_page = False
            continue
        
        # Skip separator lines
        if line.startswith('=' * 80) or line.startswith('-' * 80):
            continue
        
        # Major section headings (all caps, no numbers)
        if line.isupper() and len(line) > 5 and not line.startswith('   '):
            # Add page break before major sections (except first one after title)
            if current_section is not None and not line.startswith('EXECUTIVE'):
                story.append(PageBreak())
            
            current_section = line
            story.append(Paragraph(line, heading_style))
            story.append(Spacer(1, 0.2 * inch))
        
        # Numbered section headings (e.g., "1. PRODUCT BUNDLE RECOMMENDATIONS")
        elif line and line[0].isdigit() and '. ' in line and line.split('. ', 1)[1].isupper():
            story.append(Spacer(1, 0.15 * inch))
            story.append(Paragraph(line, subheading_style))
        
        # Regular content
        elif line and not line.startswith('END OF REPORT'):
            # Handle indented content (recommendations)
            if line.startswith('   '):
                line = line.strip()
            
            # Escape special characters for reportlab
            line = line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            
            story.append(Paragraph(line, body_style))
        
        # End of report marker
        elif line.startswith('END OF REPORT'):
            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph(line, subtitle_style))
    
    # Build PDF
    doc.build(story)
    
    safe_print(f"PDF report exported successfully to: {filename}")
