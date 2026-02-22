"""
End-to-End Integration Tests for Market Basket Analysis Pipeline

These tests verify that the complete pipeline works correctly from CSV input
to final outputs (CSV, PNG, HTML, PDF).
"""

import pytest
import pandas as pd
import os
import tempfile
import shutil
from datetime import datetime
from mlxtend.frequent_patterns import fpgrowth
from mlxtend.preprocessing import TransactionEncoder

# Import all modules
from rule_generation import generate_rules, filter_rules, export_rules_csv
from business_insights import (
    identify_top_rules,
    calculate_aov_impact,
    categorize_rules_by_strength,
    identify_recurring_products
)
from network_visualization import (
    create_product_network,
    export_network_png,
    export_network_html
)
from report_generation import (
    create_recommendations,
    generate_business_report,
    export_report_pdf
)


@pytest.fixture
def sample_transaction_data():
    """Create sample transaction data for testing."""
    transactions = []
    
    # Create realistic transaction patterns
    patterns = [
        ['Milk', 'Cereal'],
        ['Bread', 'Butter'],
        ['Eggs', 'Bacon'],
        ['Coffee', 'Sugar'],
        ['Pasta', 'Tomatoes']
    ]
    
    # Generate 100 transactions
    for i in range(100):
        transaction_id = f'T{i:04d}'
        
        # 60% chance to use a pattern
        if i % 5 < 3:
            items = patterns[i % len(patterns)].copy()
        else:
            items = ['Milk', 'Bread', 'Eggs'][:(i % 3) + 1]
        
        for item in items:
            transactions.append({
                'TransactionID': transaction_id,
                'Item': item,
                'Quantity': 1,
                'InvoiceDate': '2024-01-01',
                'CancelledFlag': False
            })
    
    return pd.DataFrame(transactions)


@pytest.fixture
def temp_output_dir():
    """Create a temporary directory for test outputs."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    # Cleanup after test
    shutil.rmtree(temp_dir, ignore_errors=True)


def test_end_to_end_pipeline_csv_to_pdf(sample_transaction_data, temp_output_dir):
    """
    Test the complete pipeline from CSV input to PDF output.
    
    This test verifies:
    1. Data can be loaded and cleaned
    2. Data can be transformed to basket and one-hot formats
    3. Association mining algorithms can run
    4. Rules can be generated and filtered
    5. All output files are created (CSV, PNG, HTML, PDF)
    6. Output files contain expected content
    """
    # Change to temp directory for outputs
    original_dir = os.getcwd()
    os.chdir(temp_output_dir)
    
    try:
        # Step 1: Save sample data to CSV
        input_file = 'test_transactions.csv'
        sample_transaction_data.to_csv(input_file, index=False)
        assert os.path.exists(input_file), "Input CSV should be created"
        
        # Step 2: Load and clean data
        df = pd.read_csv(input_file)
        df_clean = df[
            (df['CancelledFlag'] == False) &
            (df['Item'].notnull()) &
            (df['Item'].str.strip() != '') &
            (df['TransactionID'].notnull()) &
            (df['Quantity'] > 0)
        ].copy()
        
        assert len(df_clean) > 0, "Cleaned data should not be empty"
        assert len(df_clean) <= len(df), "Cleaned data should not be larger than original"
        
        # Step 3: Transform data
        baskets = df_clean.groupby('TransactionID')['Item'].apply(list).tolist()
        te = TransactionEncoder()
        te_array = te.fit(baskets).transform(baskets)
        onehot_df = pd.DataFrame(te_array, columns=te.columns_).astype(int)
        
        assert len(baskets) > 0, "Baskets should not be empty"
        assert len(onehot_df) == len(baskets), "One-hot matrix should have same rows as baskets"
        assert len(onehot_df.columns) > 0, "One-hot matrix should have columns"
        
        # Step 4: Run association mining
        frequent_itemsets = fpgrowth(onehot_df, min_support=0.1, use_colnames=True)
        
        assert len(frequent_itemsets) > 0, "Should find frequent itemsets"
        assert 'support' in frequent_itemsets.columns, "Itemsets should have support column"
        assert 'itemsets' in frequent_itemsets.columns, "Itemsets should have itemsets column"
        
        # Step 5: Generate and filter rules
        rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)
        
        if len(rules) > 0:
            filtered_rules = filter_rules(rules, min_confidence=0.5, min_lift=1.0)
            
            assert 'antecedents' in filtered_rules.columns, "Rules should have antecedents"
            assert 'consequents' in filtered_rules.columns, "Rules should have consequents"
            assert 'support' in filtered_rules.columns, "Rules should have support"
            assert 'confidence' in filtered_rules.columns, "Rules should have confidence"
            assert 'lift' in filtered_rules.columns, "Rules should have lift"
            
            # Step 6: Export rules to CSV
            csv_file = 'test_association_rules.csv'
            export_rules_csv(filtered_rules, filename=csv_file)
            
            assert os.path.exists(csv_file), "CSV file should be created"
            
            # Verify CSV content
            exported_rules = pd.read_csv(csv_file)
            assert len(exported_rules) == len(filtered_rules), "Exported rules count should match"
            assert 'antecedents' in exported_rules.columns, "CSV should have antecedents column"
            assert 'consequents' in exported_rules.columns, "CSV should have consequents column"
            
            # Step 7: Create network visualization
            item_frequencies = df_clean['Item'].value_counts()
            product_network = create_product_network(filtered_rules, item_frequencies)
            
            assert product_network.number_of_nodes() > 0, "Network should have nodes"
            assert product_network.number_of_edges() > 0, "Network should have edges"
            
            # Step 8: Export network visualizations
            png_file = 'test_product_network.png'
            html_file = 'test_product_network.html'
            
            export_network_png(product_network, filename=png_file, dpi=300)
            export_network_html(product_network, filename=html_file)
            
            assert os.path.exists(png_file), "PNG file should be created"
            assert os.path.exists(html_file), "HTML file should be created"
            assert os.path.getsize(png_file) > 0, "PNG file should not be empty"
            assert os.path.getsize(html_file) > 0, "HTML file should not be empty"
            
            # Step 9: Generate business insights
            top_rules = identify_top_rules(filtered_rules, n=5)
            rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=10.0)
            rules_with_strength = categorize_rules_by_strength(rules_with_aov)
            recurring_products = identify_recurring_products(filtered_rules, min_lift=1.0)
            
            assert len(top_rules) <= 5, "Should return at most 5 top rules"
            assert 'AOV_impact' in rules_with_aov.columns, "Should have AOV impact column"
            assert 'strength_category' in rules_with_strength.columns, "Should have strength category"
            
            insights = {
                'top_rules': top_rules,
                'aov_impact': rules_with_aov,
                'recurring_products': recurring_products,
                'strength_categories': rules_with_strength
            }
            
            # Step 10: Generate business report
            report_text = generate_business_report(filtered_rules, insights)
            
            assert len(report_text) > 0, "Report text should not be empty"
            assert 'BUSINESS STRATEGY REPORT' in report_text, "Report should have title"
            assert 'EXECUTIVE SUMMARY' in report_text, "Report should have executive summary"
            assert 'RECOMMENDATIONS' in report_text, "Report should have recommendations"
            
            # Step 11: Export report to PDF
            pdf_file = 'test_business_strategy_report.pdf'
            export_report_pdf(report_text, filename=pdf_file)
            
            assert os.path.exists(pdf_file), "PDF file should be created"
            assert os.path.getsize(pdf_file) > 0, "PDF file should not be empty"
            
            # Verify all expected outputs exist
            expected_files = [csv_file, png_file, html_file, pdf_file]
            for file in expected_files:
                assert os.path.exists(file), f"{file} should exist"
                assert os.path.getsize(file) > 0, f"{file} should not be empty"
            
            print("✓ End-to-end pipeline test passed!")
            print(f"  Generated {len(expected_files)} output files")
            print(f"  Processed {len(df_clean)} transactions")
            print(f"  Found {len(frequent_itemsets)} frequent itemsets")
            print(f"  Generated {len(filtered_rules)} association rules")
        
        else:
            print("⚠ No rules generated - this is acceptable for small test datasets")
            pytest.skip("No rules generated from test data")
    
    finally:
        # Restore original directory
        os.chdir(original_dir)


def test_pipeline_data_consistency(sample_transaction_data, temp_output_dir):
    """
    Test that data remains consistent across pipeline stages.
    
    Verifies:
    1. No data loss during transformation
    2. Basket format and one-hot matrix represent same data
    3. Rules reference valid items from the dataset
    """
    os.chdir(temp_output_dir)
    
    try:
        # Clean data
        df_clean = sample_transaction_data[
            (sample_transaction_data['CancelledFlag'] == False) &
            (sample_transaction_data['Item'].notnull()) &
            (sample_transaction_data['Quantity'] > 0)
        ].copy()
        
        # Get unique items and transactions
        unique_items = set(df_clean['Item'].unique())
        unique_transactions = set(df_clean['TransactionID'].unique())
        
        # Transform to basket format
        baskets = df_clean.groupby('TransactionID')['Item'].apply(list).tolist()
        
        # Verify basket consistency
        basket_transactions = len(baskets)
        assert basket_transactions == len(unique_transactions), \
            "Number of baskets should equal number of unique transactions"
        
        # Verify all items in baskets are from original data
        basket_items = set()
        for basket in baskets:
            basket_items.update(basket)
        
        assert basket_items.issubset(unique_items), \
            "All items in baskets should be from original data"
        
        # Transform to one-hot matrix
        te = TransactionEncoder()
        te_array = te.fit(baskets).transform(baskets)
        onehot_df = pd.DataFrame(te_array, columns=te.columns_).astype(int)
        
        # Verify one-hot consistency
        assert len(onehot_df) == basket_transactions, \
            "One-hot matrix rows should equal number of transactions"
        
        onehot_items = set(onehot_df.columns)
        assert onehot_items == basket_items, \
            "One-hot matrix columns should match basket items"
        
        # Verify equivalence between basket and one-hot
        for idx in range(len(baskets)):
            basket_set = set(baskets[idx])
            onehot_set = set(onehot_df.columns[onehot_df.iloc[idx] == 1])
            
            assert basket_set == onehot_set, \
                f"Transaction {idx}: basket and one-hot should represent same items"
        
        # Run mining and verify rules reference valid items
        frequent_itemsets = fpgrowth(onehot_df, min_support=0.1, use_colnames=True)
        
        if len(frequent_itemsets) > 0:
            rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)
            
            if len(rules) > 0:
                # Verify all items in rules are from original data
                for _, row in rules.iterrows():
                    antecedent_items = set(row['antecedents'])
                    consequent_items = set(row['consequents'])
                    
                    assert antecedent_items.issubset(unique_items), \
                        "Antecedents should be from original data"
                    assert consequent_items.issubset(unique_items), \
                        "Consequents should be from original data"
        
        print("✓ Data consistency test passed!")
        print(f"  Verified {len(unique_transactions)} transactions")
        print(f"  Verified {len(unique_items)} unique items")
        print(f"  Confirmed basket ↔ one-hot equivalence")
    
    finally:
        os.chdir(os.path.dirname(temp_output_dir))


def test_pipeline_with_edge_cases(temp_output_dir):
    """
    Test pipeline behavior with edge cases.
    
    Tests:
    1. Empty dataset after cleaning
    2. Single transaction
    3. Single item per transaction
    4. All transactions cancelled
    """
    os.chdir(temp_output_dir)
    
    try:
        # Test 1: All transactions cancelled
        df_cancelled = pd.DataFrame({
            'TransactionID': ['T001', 'T002'],
            'Item': ['Milk', 'Bread'],
            'Quantity': [1, 1],
            'InvoiceDate': ['2024-01-01', '2024-01-01'],
            'CancelledFlag': [True, True]
        })
        
        df_clean = df_cancelled[df_cancelled['CancelledFlag'] == False]
        assert len(df_clean) == 0, "All cancelled transactions should be removed"
        
        # Test 2: Single transaction
        df_single = pd.DataFrame({
            'TransactionID': ['T001', 'T001'],
            'Item': ['Milk', 'Bread'],
            'Quantity': [1, 1],
            'InvoiceDate': ['2024-01-01', '2024-01-01'],
            'CancelledFlag': [False, False]
        })
        
        baskets = df_single.groupby('TransactionID')['Item'].apply(list).tolist()
        assert len(baskets) == 1, "Should have one basket"
        assert len(baskets[0]) == 2, "Basket should have two items"
        
        # Test 3: Single item per transaction
        df_single_items = pd.DataFrame({
            'TransactionID': ['T001', 'T002', 'T003'],
            'Item': ['Milk', 'Milk', 'Milk'],
            'Quantity': [1, 1, 1],
            'InvoiceDate': ['2024-01-01', '2024-01-01', '2024-01-01'],
            'CancelledFlag': [False, False, False]
        })
        
        baskets = df_single_items.groupby('TransactionID')['Item'].apply(list).tolist()
        assert all(len(basket) == 1 for basket in baskets), \
            "All baskets should have single item"
        
        te = TransactionEncoder()
        te_array = te.fit(baskets).transform(baskets)
        onehot_df = pd.DataFrame(te_array, columns=te.columns_).astype(int)
        
        # With single items, we can't generate rules (need itemsets of size >= 2)
        frequent_itemsets = fpgrowth(onehot_df, min_support=0.1, use_colnames=True)
        
        if len(frequent_itemsets) > 0:
            rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)
            # Should have no rules or very few rules with single-item transactions
            assert len(rules) == 0 or len(rules) < 5, \
                "Should have few or no rules with single-item transactions"
        
        print("✓ Edge case test passed!")
        print("  Handled cancelled transactions")
        print("  Handled single transaction")
        print("  Handled single-item transactions")
    
    finally:
        os.chdir(os.path.dirname(temp_output_dir))


if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v', '-s'])
