#!/usr/bin/env python3
"""
Market Basket Analysis - Production Deployment Script

This script runs the complete Market Basket Analysis pipeline on production data.
It can be scheduled via cron or Windows Task Scheduler for automated execution.

Usage:
    python deploy_pipeline.py --input transactions.csv --output-dir ./results
    python deploy_pipeline.py --input data.csv --support 0.02 --confidence 0.7
"""

import argparse
import sys
import os
from datetime import datetime
import json

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    parser = argparse.ArgumentParser(description='Market Basket Analysis Pipeline')
    parser.add_argument('--input', required=True, help='Input CSV file path')
    parser.add_argument('--output-dir', default='./output', help='Output directory')
    parser.add_argument('--support', type=float, default=0.01, help='Minimum support threshold')
    parser.add_argument('--confidence', type=float, default=0.6, help='Minimum confidence threshold')
    parser.add_argument('--lift', type=float, default=1.2, help='Minimum lift threshold')
    parser.add_argument('--avg-price', type=float, default=15.0, help='Average item price for AOV calculation')
    parser.add_argument('--top-rules', type=int, default=20, help='Number of top rules for visualization')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Setup logging
    log_file = os.path.join(args.output_dir, f'pipeline_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')
    
    def log(message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"[{timestamp}] {message}"
        try:
            print(log_msg)
        except UnicodeEncodeError:
            # Fallback for Windows console
            print(log_msg.encode('ascii', 'replace').decode('ascii'))
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_msg + '\n')
    
    log("=" * 80)
    log("MARKET BASKET ANALYSIS - PRODUCTION PIPELINE")
    log("=" * 80)
    log(f"Input file: {args.input}")
    log(f"Output directory: {args.output_dir}")
    log(f"Parameters: support={args.support}, confidence={args.confidence}, lift={args.lift}")
    
    try:
        # Import required libraries
        log("\n[1/10] Loading libraries...")
        import pandas as pd
        import numpy as np
        from mlxtend.frequent_patterns import fpgrowth, association_rules
        import matplotlib
        matplotlib.use('Agg')  # Non-interactive backend
        import matplotlib.pyplot as plt
        
        # Import custom modules
        from rule_generation import generate_rules, filter_rules, export_rules_csv
        from network_visualization import create_product_network, export_network_png, export_network_html
        from business_insights import identify_top_rules, calculate_aov_impact, categorize_rules_by_strength, identify_recurring_products
        from report_generation import create_recommendations, generate_business_report, export_report_pdf
        
        log("   [OK] Libraries loaded successfully")
        
        # Load data
        log("\n[2/10] Loading transaction data...")
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input file not found: {args.input}")
        
        df = pd.read_csv(args.input)
        log(f"   [OK] Loaded {len(df)} records")
        
        # Validate columns
        required_cols = ['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")
        log(f"   [OK] All required columns present")
        
        # Clean data
        log("\n[3/10] Cleaning data...")
        initial_count = len(df)
        df = df[df['CancelledFlag'] == False]
        df = df[df['Item'].notna() & (df['Item'] != '')]
        df = df[df['TransactionID'].notna()]
        df = df[df['Quantity'] > 0]
        log(f"   [OK] Removed {initial_count - len(df)} invalid records")
        log(f"   [OK] Retained {len(df)} valid records")
        
        if len(df) == 0:
            raise ValueError("No valid records after cleaning")
        
        # Transform to basket format
        log("\n[4/10] Transforming data...")
        baskets = df.groupby('TransactionID')['Item'].apply(list).values.tolist()
        
        # Create one-hot matrix
        from mlxtend.preprocessing import TransactionEncoder
        te = TransactionEncoder()
        te_ary = te.fit(baskets).transform(baskets)
        onehot_df = pd.DataFrame(te_ary, columns=te.columns_)
        log(f"   [OK] Created {len(baskets)} baskets")
        log(f"   [OK] One-hot matrix: {onehot_df.shape[0]} transactions × {onehot_df.shape[1]} items")
        
        # Run FP-Growth
        log("\n[5/10] Running FP-Growth algorithm...")
        import time
        start_time = time.time()
        frequent_itemsets = fpgrowth(onehot_df, min_support=args.support, use_colnames=True)
        exec_time = time.time() - start_time
        log(f"   [OK] Found {len(frequent_itemsets)} frequent itemsets")
        log(f"   [OK] Execution time: {exec_time:.4f} seconds")
        
        if len(frequent_itemsets) == 0:
            raise ValueError(f"No frequent itemsets found with support={args.support}. Try lowering the threshold.")
        
        # Generate rules
        log("\n[6/10] Generating association rules...")
        rules = generate_rules(frequent_itemsets, metric='confidence', min_threshold=0.1)
        log(f"   [OK] Generated {len(rules)} rules")
        
        # Filter rules
        filtered_rules = filter_rules(rules, min_confidence=args.confidence, min_lift=args.lift)
        log(f"   [OK] Filtered to {len(filtered_rules)} high-quality rules")
        
        if len(filtered_rules) == 0:
            log("   [WARN] No rules meet filtering criteria. Relaxing thresholds...")
            filtered_rules = filter_rules(rules, min_confidence=0.5, min_lift=1.0)
            log(f"   [OK] Found {len(filtered_rules)} rules with relaxed thresholds")
        
        # Export rules to CSV
        log("\n[7/10] Exporting rules to CSV...")
        csv_path = os.path.join(args.output_dir, 'association_rules.csv')
        export_rules_csv(filtered_rules, csv_path)
        log(f"   [OK] Exported to {csv_path}")
        
        # Create network visualization
        log("\n[8/10] Creating network visualizations...")
        item_frequencies = df['Item'].value_counts()
        top_rules = filtered_rules.head(args.top_rules)
        graph = create_product_network(top_rules, item_frequencies)
        
        png_path = os.path.join(args.output_dir, 'product_network.png')
        export_network_png(graph, png_path, dpi=300)
        log(f"   [OK] Exported PNG: {png_path}")
        
        html_path = os.path.join(args.output_dir, 'product_network.html')
        export_network_html(graph, html_path)
        log(f"   [OK] Exported HTML: {html_path}")
        
        # Generate business insights
        log("\n[9/10] Analyzing business insights...")
        top_rules_analysis = identify_top_rules(filtered_rules, n=10)
        rules_with_aov = calculate_aov_impact(filtered_rules, avg_item_price=args.avg_price)
        rules_categorized = categorize_rules_by_strength(rules_with_aov)
        recurring_products = identify_recurring_products(filtered_rules)
        
        insights = {
            'top_rules': top_rules_analysis,
            'rules_with_aov': rules_with_aov,
            'rules_categorized': rules_categorized,
            'recurring_products': recurring_products
        }
        
        log(f"   [OK] Identified {len(top_rules_analysis)} top rules")
        log(f"   [OK] Found {len(recurring_products)} recurring products")
        
        # Generate business report
        log("\n[10/10] Generating business strategy report...")
        recommendations = create_recommendations(filtered_rules, insights)
        report_text = generate_business_report(filtered_rules, insights)
        
        pdf_path = os.path.join(args.output_dir, 'business_strategy_report.pdf')
        export_report_pdf(report_text, pdf_path)
        log(f"   [OK] Generated PDF: {pdf_path}")
        
        # Create summary JSON
        summary = {
            'execution_date': datetime.now().isoformat(),
            'input_file': args.input,
            'filename': os.path.basename(args.input),
            'parameters': {
                'support': args.support,
                'confidence': args.confidence,
                'lift': args.lift,
                'avg_price': args.avg_price
            },
            'results': {
                'total_transactions': len(baskets),
                'unique_products': onehot_df.shape[1],
                'frequent_itemsets': len(frequent_itemsets),
                'total_rules': len(rules),
                'filtered_rules': len(filtered_rules),
                'execution_time_seconds': exec_time
            },
            'outputs': {
                'csv': csv_path,
                'png': png_path,
                'html': html_path,
                'pdf': pdf_path
            }
        }
        
        summary_path = os.path.join(args.output_dir, 'pipeline_summary.json')
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        log(f"   [OK] Summary saved to {summary_path}")
        
        # Success
        log("\n" + "=" * 80)
        log("PIPELINE EXECUTION COMPLETED SUCCESSFULLY")
        log("=" * 80)
        log(f"\nGenerated files:")
        log(f"  • {csv_path}")
        log(f"  • {png_path}")
        log(f"  • {html_path}")
        log(f"  • {pdf_path}")
        log(f"  • {summary_path}")
        log(f"\nLog file: {log_file}")
        log("=" * 80)
        
        return 0
        
    except Exception as e:
        log(f"\n[ERROR] ERROR: {str(e)}")
        log(f"Pipeline failed. Check log file: {log_file}")
        import traceback
        log("\nFull traceback:")
        log(traceback.format_exc())
        return 1

if __name__ == '__main__':
    sys.exit(main())
