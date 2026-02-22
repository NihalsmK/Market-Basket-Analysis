"""
Market Basket Analysis - Ultimate Web Dashboard
Flask-based web application with complete functionality
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from werkzeug.utils import secure_filename
import os
import json
import pandas as pd
from datetime import datetime
import subprocess
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rule_generation import generate_rules, filter_rules
from network_visualization import create_product_network
from business_insights import identify_top_rules, calculate_aov_impact, categorize_rules_by_strength
from report_generation import create_recommendations, generate_business_report

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'webapp/uploads'
app.config['RESULTS_FOLDER'] = 'webapp/results'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SECRET_KEY'] = 'market-basket-analysis-secret-key-change-in-production'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['RESULTS_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main dashboard page"""
    # Get list of previous analyses
    analyses = get_analysis_history()
    return render_template('index.html', analyses=analyses)

@app.route('/test-upload')
def test_upload():
    """Test upload page for debugging"""
    return render_template('test_upload.html')

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'upload_folder': app.config['UPLOAD_FOLDER'],
        'results_folder': app.config['RESULTS_FOLDER'],
        'upload_folder_exists': os.path.exists(app.config['UPLOAD_FOLDER']),
        'results_folder_exists': os.path.exists(app.config['RESULTS_FOLDER']),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    })

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and trigger analysis"""
    try:
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided. Please select a CSV file.'}), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '' or file.filename is None:
            return jsonify({'error': 'No file selected. Please choose a CSV file.'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({'error': f'Invalid file type. Only CSV files are allowed. Your file: {file.filename}'}), 400
        
        # Check file size (read first byte to ensure file has content)
        file.seek(0, 2)  # Seek to end
        file_size = file.tell()
        file.seek(0)  # Seek back to start
        
        if file_size == 0:
            return jsonify({'error': 'File is empty. Please provide a valid CSV file with data.'}), 400
        
        if file_size > app.config['MAX_CONTENT_LENGTH']:
            max_mb = app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
            return jsonify({'error': f'File too large. Maximum size is {max_mb}MB.'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        saved_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
        
        # Ensure upload directory exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Save file
        file.save(filepath)
        
        # Verify file was saved
        if not os.path.exists(filepath):
            return jsonify({'error': 'Failed to save uploaded file. Check server permissions.'}), 500
        
        # Get parameters with validation
        try:
            support = float(request.form.get('support', 0.01))
            confidence = float(request.form.get('confidence', 0.6))
            lift = float(request.form.get('lift', 1.2))
            avg_price = float(request.form.get('avg_price', 15.0))
            
            # Validate parameter ranges
            if not (0 < support <= 1):
                return jsonify({'error': 'Support must be between 0 and 1'}), 400
            if not (0 <= confidence <= 1):
                return jsonify({'error': 'Confidence must be between 0 and 1'}), 400
            if lift < 0:
                return jsonify({'error': 'Lift must be positive'}), 400
            if avg_price < 0:
                return jsonify({'error': 'Average price must be positive'}), 400
                
        except ValueError as e:
            return jsonify({'error': f'Invalid parameter value: {str(e)}'}), 400
        
        # Create results directory for this analysis
        result_dir = os.path.join(app.config['RESULTS_FOLDER'], timestamp)
        os.makedirs(result_dir, exist_ok=True)
        
        # Run analysis
        result = run_analysis(filepath, result_dir, support, confidence, lift, avg_price)
        result['analysis_id'] = timestamp
        result['filename'] = filename
        
        # Save metadata
        metadata_path = os.path.join(result_dir, 'metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        return jsonify(result)
        
    except Exception as e:
        # Log the full error
        import traceback
        error_details = traceback.format_exc()
        print(f"Upload error: {error_details}")
        
        # Return user-friendly error
        error_msg = str(e)
        if 'Missing required columns' in error_msg:
            return jsonify({'error': f'CSV format error: {error_msg}. Required columns: TransactionID, Item, Quantity, InvoiceDate, CancelledFlag'}), 400
        elif 'No frequent itemsets found' in error_msg:
            return jsonify({'error': 'No patterns found. Try lowering the support threshold (e.g., 0.005).'}), 400
        else:
            return jsonify({'error': f'Analysis failed: {error_msg}'}), 500

@app.route('/analysis/<analysis_id>')
def view_analysis(analysis_id):
    """View specific analysis results"""
    result_dir = os.path.join(app.config['RESULTS_FOLDER'], analysis_id)
    metadata_path = os.path.join(result_dir, 'metadata.json')
    
    if not os.path.exists(metadata_path):
        return "Analysis not found", 404
    
    with open(metadata_path, 'r') as f:
        metadata = json.load(f)
    
    return render_template('analysis.html', analysis=metadata, analysis_id=analysis_id)

@app.route('/api/analysis/<analysis_id>/rules')
def get_rules(analysis_id):
    """Get association rules for an analysis"""
    csv_path = os.path.join(app.config['RESULTS_FOLDER'], analysis_id, 'association_rules.csv')
    
    if not os.path.exists(csv_path):
        return jsonify({'error': 'Rules not found'}), 404
    
    df = pd.read_csv(csv_path)
    rules = df.to_dict('records')
    return jsonify(rules)

@app.route('/api/analysis/<analysis_id>/network')
def get_network_data(analysis_id):
    """Get network visualization data"""
    html_path = os.path.join(app.config['RESULTS_FOLDER'], analysis_id, 'product_network.html')
    
    if not os.path.exists(html_path):
        return jsonify({'error': 'Network not found'}), 404
    
    with open(html_path, 'r', encoding='utf-8') as f:
        html_content = f.read()
    
    return html_content

@app.route('/download/<analysis_id>/<file_type>')
def download_file(analysis_id, file_type):
    """Download analysis files"""
    file_map = {
        'csv': 'association_rules.csv',
        'pdf': 'business_strategy_report.pdf',
        'png': 'product_network.png',
        'html': 'product_network.html',
        'json': 'pipeline_summary.json'
    }
    
    if file_type not in file_map:
        return "Invalid file type", 400
    
    file_path = os.path.join(app.config['RESULTS_FOLDER'], analysis_id, file_map[file_type])
    
    if not os.path.exists(file_path):
        return "File not found", 404
    
    return send_file(file_path, as_attachment=True)

@app.route('/api/stats')
def get_stats():
    """Get overall statistics"""
    analyses = get_analysis_history()
    
    total_analyses = len(analyses)
    total_rules = 0
    total_transactions = 0
    
    for a in analyses:
        # Handle nested results structure
        if 'results' in a:
            total_rules += a['results'].get('filtered_rules', 0)
            total_transactions += a['results'].get('total_transactions', 0)
    
    return jsonify({
        'total_analyses': total_analyses,
        'total_rules': total_rules,
        'total_transactions': total_transactions,
        'recent_analyses': analyses[:5]
    })

def get_analysis_history():
    """Get list of all previous analyses"""
    analyses = []
    results_dir = app.config['RESULTS_FOLDER']
    
    if not os.path.exists(results_dir):
        return analyses
    
    for analysis_id in sorted(os.listdir(results_dir), reverse=True):
        metadata_path = os.path.join(results_dir, analysis_id, 'metadata.json')
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
                metadata['analysis_id'] = analysis_id
                analyses.append(metadata)
    
    return analyses

def run_analysis(input_file, output_dir, support, confidence, lift, avg_price):
    """Run the market basket analysis pipeline"""
    # Verify input file exists
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"Input file not found: {input_file}")
    
    # Use the existing deploy_pipeline.py
    cmd = [
        sys.executable,
        'deploy_pipeline.py',
        '--input', input_file,
        '--output-dir', output_dir,
        '--support', str(support),
        '--confidence', str(confidence),
        '--lift', str(lift),
        '--avg-price', str(avg_price)
    ]
    
    # Run with timeout to prevent hanging
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True,
            timeout=300  # 5 minute timeout
        )
    except subprocess.TimeoutExpired:
        raise Exception("Analysis timed out after 5 minutes. Try using a smaller dataset or higher support threshold.")
    
    # Check for errors
    if result.returncode != 0:
        error_msg = result.stderr if result.stderr else result.stdout
        # Extract meaningful error from output
        if 'Missing required columns' in error_msg:
            raise Exception("CSV is missing required columns. Need: TransactionID, Item, Quantity, InvoiceDate, CancelledFlag")
        elif 'No frequent itemsets found' in error_msg:
            raise Exception(f"No patterns found with support={support}. Try lowering to 0.005 or 0.001")
        elif 'No valid records after cleaning' in error_msg:
            raise Exception("No valid data found. Check that CancelledFlag=False and Quantity>0")
        else:
            raise Exception(f"Analysis failed: {error_msg[:500]}")  # Limit error message length
    
    # Read summary
    summary_path = os.path.join(output_dir, 'pipeline_summary.json')
    if not os.path.exists(summary_path):
        raise Exception("Analysis completed but summary file not found. Check server logs.")
    
    try:
        with open(summary_path, 'r') as f:
            summary = json.load(f)
    except json.JSONDecodeError:
        raise Exception("Analysis completed but summary file is corrupted.")
    
    return summary

if __name__ == '__main__':
    print("=" * 80)
    print("MARKET BASKET ANALYSIS - WEB DASHBOARD")
    print("=" * 80)
    print("\nStarting web server...")
    print("Dashboard will be available at: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 80)
    app.run(debug=True, host='0.0.0.0', port=5000)
