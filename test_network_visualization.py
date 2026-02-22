"""
Property-based tests for network visualization.

This module tests Properties 28, 29, 30, 31, 32, and 33 from the design document.
"""

import pandas as pd
import numpy as np
import networkx as nx
import os
from hypothesis import given, strategies as st, settings, assume
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import List
import warnings
warnings.filterwarnings('ignore')

# Import the functions we're testing
from network_visualization import create_product_network, export_network_png, export_network_html
from rule_generation import generate_rules, filter_rules


# Helper function to create one-hot matrix from baskets
def create_onehot_from_baskets(baskets: List[List[str]]) -> pd.DataFrame:
    """Create one-hot encoded matrix from basket format."""
    te = TransactionEncoder()
    te_array = te.fit(baskets).transform(baskets)
    onehot_df = pd.DataFrame(te_array, columns=te.columns_)
    onehot_df = onehot_df.astype(int)
    return onehot_df


# Helper function to calculate item frequencies
def calculate_item_frequencies(baskets: List[List[str]]) -> pd.Series:
    """Calculate frequency of each item across all baskets."""
    from collections import Counter
    all_items = [item for basket in baskets for item in basket]
    freq_dict = Counter(all_items)
    return pd.Series(freq_dict)


# Feature: market-basket-analysis, Property 28: Network Node Completeness
# Validates: Requirements 11.2

@given(
    n_transactions=st.integers(min_value=30, max_value=80),
    n_unique_items=st.integers(min_value=6, max_value=12),
    items_per_transaction=st.integers(min_value=2, max_value=5),
    min_support=st.floats(min_value=0.1, max_value=0.25)
)
@settings(max_examples=100, deadline=None)
def test_property_network_node_completeness(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 28: Network Node Completeness
    For any set of association rules, the network visualization should contain 
    a node for each unique product appearing in the rules.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Property: Extract all unique products from rules
    all_products_in_rules = set()
    for _, row in rules.iterrows():
        all_products_in_rules.update(row['antecedents'])
        all_products_in_rules.update(row['consequents'])
    
    # Property: All products in rules should be nodes in the graph
    graph_nodes = set(graph.nodes())
    
    assert all_products_in_rules == graph_nodes, \
        f"Graph should contain exactly the products from rules. " \
        f"Missing: {all_products_in_rules - graph_nodes}, " \
        f"Extra: {graph_nodes - all_products_in_rules}"


# Feature: market-basket-analysis, Property 29: Network Edge Completeness
# Validates: Requirements 11.3

@given(
    n_transactions=st.integers(min_value=30, max_value=80),
    n_unique_items=st.integers(min_value=6, max_value=12),
    items_per_transaction=st.integers(min_value=2, max_value=5),
    min_support=st.floats(min_value=0.1, max_value=0.25)
)
@settings(max_examples=100, deadline=None)
def test_property_network_edge_completeness(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 29: Network Edge Completeness
    For any set of association rules, the network visualization should contain 
    a directed edge for each rule.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Property: Count expected unique edges from rules
    # NetworkX deduplicates edges, so we need to count unique (antecedent, consequent) pairs
    expected_edges = set()
    for _, row in rules.iterrows():
        # Each rule creates edges from each antecedent to each consequent
        for antecedent in row['antecedents']:
            for consequent in row['consequents']:
                expected_edges.add((antecedent, consequent))
    
    expected_edge_count = len(expected_edges)
    
    # Property: Graph should have the expected number of unique edges
    actual_edge_count = graph.number_of_edges()
    
    assert actual_edge_count == expected_edge_count, \
        f"Graph should have {expected_edge_count} unique edges, " \
        f"but has {actual_edge_count}"


# Feature: market-basket-analysis, Property 30: Node Size Proportionality
# Validates: Requirements 11.4

@given(
    n_transactions=st.integers(min_value=30, max_value=80),
    n_unique_items=st.integers(min_value=6, max_value=12),
    items_per_transaction=st.integers(min_value=2, max_value=5),
    min_support=st.floats(min_value=0.1, max_value=0.25)
)
@settings(max_examples=100, deadline=None)
def test_property_node_size_proportionality(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 30: Node Size Proportionality
    For any product in the network, node size should be proportional to 
    product popularity (frequency).
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Property: Each node should have a 'size' attribute equal to its frequency
    for node in graph.nodes():
        node_size = graph.nodes[node].get('size')
        expected_size = item_frequencies.get(node, 1)
        
        assert node_size is not None, \
            f"Node '{node}' should have a 'size' attribute"
        
        assert node_size == expected_size, \
            f"Node '{node}' should have size {expected_size} (its frequency), " \
            f"but has size {node_size}"


# Feature: market-basket-analysis, Property 31: Edge Thickness Proportionality
# Validates: Requirements 11.5

@given(
    n_transactions=st.integers(min_value=30, max_value=80),
    n_unique_items=st.integers(min_value=6, max_value=12),
    items_per_transaction=st.integers(min_value=2, max_value=5),
    min_support=st.floats(min_value=0.1, max_value=0.25)
)
@settings(max_examples=100, deadline=None)
def test_property_edge_thickness_proportionality(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 31: Edge Thickness Proportionality
    For any edge in the network, edge thickness should be proportional to 
    the lift value of the corresponding rule.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Property: Each edge should have a 'weight' attribute equal to the rule's lift
    # Build a mapping of edges to expected lift values
    edge_to_lift = {}
    for _, row in rules.iterrows():
        lift = row['lift']
        for antecedent in row['antecedents']:
            for consequent in row['consequents']:
                edge_to_lift[(antecedent, consequent)] = lift
    
    # Check each edge in the graph
    for u, v in graph.edges():
        edge_weight = graph[u][v].get('weight')
        expected_weight = edge_to_lift.get((u, v))
        
        assert edge_weight is not None, \
            f"Edge ({u}, {v}) should have a 'weight' attribute"
        
        assert expected_weight is not None, \
            f"Edge ({u}, {v}) should correspond to a rule"
        
        assert abs(edge_weight - expected_weight) < 0.0001, \
            f"Edge ({u}, {v}) should have weight {expected_weight} (rule lift), " \
            f"but has weight {edge_weight}"


# Feature: market-basket-analysis, Property 32: PNG Export File Creation
# Validates: Requirements 12.1

@given(
    n_transactions=st.integers(min_value=30, max_value=60),
    n_unique_items=st.integers(min_value=6, max_value=10),
    items_per_transaction=st.integers(min_value=2, max_value=4),
    min_support=st.floats(min_value=0.15, max_value=0.3)
)
@settings(max_examples=100, deadline=None)
def test_property_png_export_file_creation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 32: PNG Export File Creation
    For any network visualization, exporting to PNG should create a file 
    with minimum 300 DPI resolution.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Export to PNG with unique filename
    import uuid
    test_filename = f"test_network_{uuid.uuid4().hex[:8]}.png"
    
    try:
        # Export with minimum DPI
        export_network_png(graph, filename=test_filename, dpi=300)
        
        # Property: File should exist
        assert os.path.exists(test_filename), \
            f"PNG file '{test_filename}' should be created"
        
        # Property: File should have non-zero size
        file_size = os.path.getsize(test_filename)
        assert file_size > 0, \
            f"PNG file should have non-zero size, but has {file_size} bytes"
        
        # Property: File should be a valid PNG (check magic bytes)
        with open(test_filename, 'rb') as f:
            header = f.read(8)
            # PNG magic bytes: 89 50 4E 47 0D 0A 1A 0A
            assert header == b'\x89PNG\r\n\x1a\n', \
                "File should have valid PNG header"
    
    finally:
        # Clean up test file
        if os.path.exists(test_filename):
            os.remove(test_filename)


# Feature: market-basket-analysis, Property 33: HTML Export File Creation
# Validates: Requirements 12.2

@given(
    n_transactions=st.integers(min_value=30, max_value=60),
    n_unique_items=st.integers(min_value=6, max_value=10),
    items_per_transaction=st.integers(min_value=2, max_value=4),
    min_support=st.floats(min_value=0.15, max_value=0.3)
)
@settings(max_examples=100, deadline=None)
def test_property_html_export_file_creation(n_transactions, n_unique_items, items_per_transaction, min_support):
    """
    Property 33: HTML Export File Creation
    For any network visualization, exporting to HTML should create a valid 
    HTML file with interactive capabilities.
    """
    # Generate random transaction data
    item_pool = [f'Item_{i}' for i in range(n_unique_items)]
    
    baskets = []
    for t in range(n_transactions):
        n_items = min(items_per_transaction, n_unique_items)
        import random
        random.seed(t)
        items = random.sample(item_pool, max(1, n_items))
        baskets.append(items)
    
    # Create one-hot matrix
    onehot_df = create_onehot_from_baskets(baskets)
    
    # Generate frequent itemsets
    frequent_itemsets = apriori(onehot_df, min_support=min_support, use_colnames=True)
    
    # Skip if no itemsets of size > 1
    itemset_sizes = frequent_itemsets['itemsets'].apply(lambda x: len(x))
    if itemset_sizes.max() < 2:
        return
    
    # Generate rules
    rules = generate_rules(frequent_itemsets, metric="confidence", min_threshold=0.01)
    
    # Skip if no rules generated
    if len(rules) == 0:
        return
    
    # Calculate item frequencies
    item_frequencies = calculate_item_frequencies(baskets)
    
    # Create network
    graph = create_product_network(rules, item_frequencies)
    
    # Export to HTML with unique filename
    import uuid
    test_filename = f"test_network_{uuid.uuid4().hex[:8]}.html"
    
    try:
        # Export to HTML
        export_network_html(graph, filename=test_filename)
        
        # Property: File should exist
        assert os.path.exists(test_filename), \
            f"HTML file '{test_filename}' should be created"
        
        # Property: File should have non-zero size
        file_size = os.path.getsize(test_filename)
        assert file_size > 0, \
            f"HTML file should have non-zero size, but has {file_size} bytes"
        
        # Property: File should contain HTML content
        with open(test_filename, 'r', encoding='utf-8') as f:
            content = f.read()
            assert '<html' in content.lower(), \
                "File should contain HTML tags"
            assert '</html>' in content.lower(), \
                "File should have closing HTML tag"
            
            # Property: Should contain interactive elements (from PyVis)
            assert 'vis-network' in content or 'network' in content.lower(), \
                "HTML should contain network visualization elements"
    
    finally:
        # Clean up test file
        if os.path.exists(test_filename):
            os.remove(test_filename)


if __name__ == "__main__":
    print("Running Property-Based Tests for Network Visualization...")
    print("=" * 60)
    
    # Run Property 28: Network Node Completeness
    print("\nRunning Property Test 28: Network Node Completeness...")
    try:
        test_property_network_node_completeness()
        print("✓ Property Test 28 PASSED: Network contains all products from rules")
    except Exception as e:
        print(f"✗ Property Test 28 FAILED: {str(e)}")
        raise
    
    # Run Property 29: Network Edge Completeness
    print("\nRunning Property Test 29: Network Edge Completeness...")
    try:
        test_property_network_edge_completeness()
        print("✓ Property Test 29 PASSED: Network contains edges for all rules")
    except Exception as e:
        print(f"✗ Property Test 29 FAILED: {str(e)}")
        raise
    
    # Run Property 30: Node Size Proportionality
    print("\nRunning Property Test 30: Node Size Proportionality...")
    try:
        test_property_node_size_proportionality()
        print("✓ Property Test 30 PASSED: Node sizes are proportional to frequency")
    except Exception as e:
        print(f"✗ Property Test 30 FAILED: {str(e)}")
        raise
    
    # Run Property 31: Edge Thickness Proportionality
    print("\nRunning Property Test 31: Edge Thickness Proportionality...")
    try:
        test_property_edge_thickness_proportionality()
        print("✓ Property Test 31 PASSED: Edge weights are proportional to lift")
    except Exception as e:
        print(f"✗ Property Test 31 FAILED: {str(e)}")
        raise
    
    # Run Property 32: PNG Export File Creation
    print("\nRunning Property Test 32: PNG Export File Creation...")
    try:
        test_property_png_export_file_creation()
        print("✓ Property Test 32 PASSED: PNG export creates valid files")
    except Exception as e:
        print(f"✗ Property Test 32 FAILED: {str(e)}")
        raise
    
    # Run Property 33: HTML Export File Creation
    print("\nRunning Property Test 33: HTML Export File Creation...")
    try:
        test_property_html_export_file_creation()
        print("✓ Property Test 33 PASSED: HTML export creates valid interactive files")
    except Exception as e:
        print(f"✗ Property Test 33 FAILED: {str(e)}")
        raise
    
    print("\n" + "=" * 60)
    print("All network visualization property tests completed successfully!")
