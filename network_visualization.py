"""
Network Visualization Module for Market Basket Analysis

This module provides functions to create and export product relationship network graphs.
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from pyvis.network import Network
from typing import Dict, Any
import os


def safe_print(msg):
    """Print with Unicode fallback for Windows console."""
    try:
        print(msg)
    except UnicodeEncodeError:
        print(msg.encode('ascii', 'replace').decode('ascii'))


def create_product_network(rules: pd.DataFrame, item_frequencies: pd.Series) -> nx.DiGraph:
    """
    Create a directed network graph from association rules.
    
    This function creates a NetworkX DiGraph where:
    - Nodes represent products (sized by frequency)
    - Edges represent association rules (weighted by lift)
    
    Parameters:
    -----------
    rules : pd.DataFrame
        DataFrame containing association rules with columns:
        - antecedents: frozenset of items in the 'if' part
        - consequents: frozenset of items in the 'then' part
        - lift: lift value for the rule
    item_frequencies : pd.Series
        Series with item names as index and frequencies as values
    
    Returns:
    --------
    nx.DiGraph
        NetworkX directed graph with:
        - Nodes: products with 'size' attribute proportional to frequency
        - Edges: rules with 'weight' attribute proportional to lift
    """
    safe_print("=" * 60)
    safe_print("CREATING PRODUCT NETWORK GRAPH")
    safe_print("=" * 60)
    
    # Check if we have any rules
    if len(rules) == 0:
        safe_print("\n⚠ No rules provided for network creation.")
        safe_print("  Please generate and filter rules first.")
        safe_print("\n" + "=" * 60)
        return nx.DiGraph()
    
    safe_print(f"\nInput: {len(rules):,} association rules")
    safe_print(f"       {len(item_frequencies):,} unique products")
    
    # Create directed graph
    G = nx.DiGraph()
    
    # Extract all unique products from rules
    all_products = set()
    for _, row in rules.iterrows():
        all_products.update(row['antecedents'])
        all_products.update(row['consequents'])
    
    safe_print(f"\nProducts in rules: {len(all_products):,}")
    
    # Add nodes with size attribute based on frequency
    for product in all_products:
        # Get frequency, default to 1 if not found
        frequency = item_frequencies.get(product, 1)
        G.add_node(product, size=frequency)
    
    safe_print(f"Added {G.number_of_nodes():,} nodes to graph")
    
    # Add edges with weight attribute based on lift
    edge_count = 0
    for _, row in rules.iterrows():
        # Create edges from each antecedent to each consequent
        for antecedent in row['antecedents']:
            for consequent in row['consequents']:
                # Add edge with lift as weight
                G.add_edge(antecedent, consequent, weight=row['lift'])
                edge_count += 1
    
    safe_print(f"Added {edge_count:,} edges to graph")
    
    # Display graph statistics
    safe_print(f"\nGraph Statistics:")
    safe_print(f"  - Nodes: {G.number_of_nodes():,}")
    safe_print(f"  - Edges: {G.number_of_edges():,}")
    safe_print(f"  - Density: {nx.density(G):.4f}")
    
    if G.number_of_nodes() > 0:
        # Calculate degree statistics
        in_degrees = dict(G.in_degree())
        out_degrees = dict(G.out_degree())
        
        if in_degrees:
            safe_print(f"\nIn-Degree Statistics:")
            safe_print(f"  - Min: {min(in_degrees.values())}")
            safe_print(f"  - Max: {max(in_degrees.values())}")
            safe_print(f"  - Mean: {sum(in_degrees.values()) / len(in_degrees):.2f}")
        
        if out_degrees:
            safe_print(f"\nOut-Degree Statistics:")
            safe_print(f"  - Min: {min(out_degrees.values())}")
            safe_print(f"  - Max: {max(out_degrees.values())}")
            safe_print(f"  - Mean: {sum(out_degrees.values()) / len(out_degrees):.2f}")
        
        # Show top products by degree
        total_degrees = {node: in_degrees.get(node, 0) + out_degrees.get(node, 0) 
                        for node in G.nodes()}
        top_products = sorted(total_degrees.items(), key=lambda x: x[1], reverse=True)[:5]
        
        if top_products:
            safe_print(f"\nTop 5 Products by Total Degree:")
            for product, degree in top_products:
                safe_print(f"  - {product}: {degree} connections")
    
    safe_print("\n" + "=" * 60)
    
    return G


def export_network_png(graph: nx.DiGraph, filename: str = "product_network.png", dpi: int = 300) -> None:
    """
    Export network graph as a high-resolution PNG image.
    
    This function renders the NetworkX graph using matplotlib with a minimum
    DPI of 300 for high-quality output suitable for presentations and reports.
    
    Parameters:
    -----------
    graph : nx.DiGraph
        NetworkX directed graph to visualize
    filename : str, optional
        Output filename for the PNG file (default: "product_network.png")
    dpi : int, optional
        Dots per inch for the output image (default: 300, minimum: 300)
    
    Returns:
    --------
    None
        Saves the graph as a PNG file
    """
    safe_print("=" * 60)
    safe_print("EXPORTING NETWORK TO PNG")
    safe_print("=" * 60)
    
    # Check if graph is empty
    if graph.number_of_nodes() == 0:
        safe_print("\n⚠ Cannot export empty graph.")
        safe_print("  Please create a network with nodes first.")
        safe_print("\n" + "=" * 60)
        return
    
    # Ensure minimum DPI
    dpi = max(dpi, 300)
    
    safe_print(f"\nGraph: {graph.number_of_nodes():,} nodes, {graph.number_of_edges():,} edges")
    safe_print(f"Output: {filename}")
    safe_print(f"DPI: {dpi}")
    
    # Create figure with appropriate size
    fig, ax = plt.subplots(figsize=(16, 12))
    
    # Get node sizes from graph attributes
    node_sizes = []
    for node in graph.nodes():
        size = graph.nodes[node].get('size', 1)
        # Scale node sizes for visualization (multiply by a factor)
        node_sizes.append(size * 100)
    
    # Get edge weights from graph attributes
    edge_weights = []
    for u, v in graph.edges():
        weight = graph[u][v].get('weight', 1)
        edge_weights.append(weight)
    
    # Normalize edge weights for visualization (width between 0.5 and 5)
    if edge_weights:
        min_weight = min(edge_weights)
        max_weight = max(edge_weights)
        if max_weight > min_weight:
            edge_widths = [0.5 + 4.5 * (w - min_weight) / (max_weight - min_weight) 
                          for w in edge_weights]
        else:
            edge_widths = [2.5] * len(edge_weights)
    else:
        edge_widths = []
    
    # Use spring layout for better visualization
    pos = nx.spring_layout(graph, k=2, iterations=50, seed=42)
    
    # Draw the network
    nx.draw_networkx_nodes(
        graph, pos,
        node_size=node_sizes,
        node_color='lightblue',
        alpha=0.7,
        ax=ax
    )
    
    nx.draw_networkx_edges(
        graph, pos,
        width=edge_widths,
        alpha=0.5,
        edge_color='gray',
        arrows=True,
        arrowsize=15,
        arrowstyle='->',
        ax=ax
    )
    
    nx.draw_networkx_labels(
        graph, pos,
        font_size=8,
        font_weight='bold',
        ax=ax
    )
    
    # Set title and remove axes
    ax.set_title("Product Association Network", fontsize=16, fontweight='bold', pad=20)
    ax.axis('off')
    
    # Adjust layout to prevent label cutoff
    plt.tight_layout()
    
    # Save with high DPI
    plt.savefig(filename, dpi=dpi, bbox_inches='tight', facecolor='white')
    plt.close()
    
    # Verify file was created
    if os.path.exists(filename):
        file_size = os.path.getsize(filename) / 1024  # Size in KB
        safe_print(f"\n✓ PNG exported successfully")
        safe_print(f"  File: {filename}")
        safe_print(f"  Size: {file_size:.1f} KB")
    else:
        safe_print(f"\n✗ Failed to create PNG file: {filename}")
    
    safe_print("\n" + "=" * 60)


def export_network_html(graph: nx.DiGraph, filename: str = "product_network.html") -> None:
    """
    Export network graph as an interactive HTML visualization.
    
    This function creates an interactive network visualization using PyVis
    with zoom and pan capabilities for exploring product relationships.
    
    Parameters:
    -----------
    graph : nx.DiGraph
        NetworkX directed graph to visualize
    filename : str, optional
        Output filename for the HTML file (default: "product_network.html")
    
    Returns:
    --------
    None
        Saves the interactive graph as an HTML file
    """
    safe_print("=" * 60)
    safe_print("EXPORTING NETWORK TO HTML")
    safe_print("=" * 60)
    
    # Check if graph is empty
    if graph.number_of_nodes() == 0:
        safe_print("\n⚠ Cannot export empty graph.")
        safe_print("  Please create a network with nodes first.")
        safe_print("\n" + "=" * 60)
        return
    
    safe_print(f"\nGraph: {graph.number_of_nodes():,} nodes, {graph.number_of_edges():,} edges")
    safe_print(f"Output: {filename}")
    
    # Create PyVis network
    net = Network(
        height="750px",
        width="100%",
        bgcolor="#ffffff",
        font_color="#000000",
        directed=True
    )
    
    # Enable physics for interactive layout
    net.barnes_hut(
        gravity=-8000,
        central_gravity=0.3,
        spring_length=200,
        spring_strength=0.001,
        damping=0.09
    )
    
    # Add nodes with sizes
    for node in graph.nodes():
        size = graph.nodes[node].get('size', 1)
        # Scale node size for visualization
        node_size = 10 + (size / 10)  # Base size + scaled frequency
        
        net.add_node(
            node,
            label=str(node),
            size=node_size,
            title=f"{node}\nFrequency: {size}",
            color='#97C2FC'
        )
    
    # Add edges with weights
    for u, v in graph.edges():
        weight = graph[u][v].get('weight', 1)
        # Scale edge width
        edge_width = 1 + (weight - 1) * 2  # Thicker for higher lift
        
        net.add_edge(
            u, v,
            value=edge_width,
            title=f"Lift: {weight:.2f}",
            color='#848484'
        )
    
    # Set options for interactivity
    net.set_options("""
    {
        "physics": {
            "enabled": true,
            "stabilization": {
                "enabled": true,
                "iterations": 100
            }
        },
        "interaction": {
            "hover": true,
            "navigationButtons": true,
            "keyboard": true,
            "zoomView": true,
            "dragView": true
        },
        "edges": {
            "smooth": {
                "enabled": true,
                "type": "continuous"
            },
            "arrows": {
                "to": {
                    "enabled": true,
                    "scaleFactor": 0.5
                }
            }
        }
    }
    """)
    
    # Save to HTML file
    net.save_graph(filename)
    
    # Verify file was created
    if os.path.exists(filename):
        file_size = os.path.getsize(filename) / 1024  # Size in KB
        safe_print(f"\n✓ HTML exported successfully")
        safe_print(f"  File: {filename}")
        safe_print(f"  Size: {file_size:.1f} KB")
        safe_print(f"\n  Open in browser to interact with the network:")
        safe_print(f"  - Zoom: Mouse wheel or pinch")
        safe_print(f"  - Pan: Click and drag")
        safe_print(f"  - Hover: View node/edge details")
    else:
        safe_print(f"\n✗ Failed to create HTML file: {filename}")
    
    safe_print("\n" + "=" * 60)
