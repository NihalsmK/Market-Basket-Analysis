"""
Comprehensive upload test - simulates actual file upload
"""
import os
import sys
import requests
import json

def test_full_upload():
    """Test complete upload workflow"""
    print("=" * 70)
    print("COMPREHENSIVE UPLOAD TEST")
    print("=" * 70)
    
    base_url = "http://localhost:5000"
    
    # Test 1: Health check
    print("\n[1/5] Testing server health...")
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health = response.json()
            print(f"   [OK] Server is healthy")
            print(f"   Upload folder: {health['upload_folder']}")
            print(f"   Results folder: {health['results_folder']}")
            print(f"   Max file size: {health['max_file_size_mb']}MB")
        else:
            print(f"   [X] Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"   [X] Cannot connect to server at {base_url}")
        print(f"   Make sure server is running: start_webapp.bat")
        return False
    except Exception as e:
        print(f"   [X] Health check error: {e}")
        return False
    
    # Test 2: Check for sample data
    print("\n[2/5] Looking for sample data...")
    sample_files = [
        'data/sample_transactions.csv',
        'synthetic_transactions.csv'
    ]
    
    test_file = None
    for sample in sample_files:
        if os.path.exists(sample):
            test_file = sample
            print(f"   [OK] Found: {sample}")
            break
    
    if not test_file:
        print(f"   [X] No sample data found")
        print(f"   Create a test CSV with these columns:")
        print(f"   TransactionID,Item,Quantity,InvoiceDate,CancelledFlag")
        return False
    
    # Test 3: Check file format
    print("\n[3/5] Validating CSV format...")
    try:
        with open(test_file, 'r') as f:
            header = f.readline().strip()
            required_cols = ['TransactionID', 'Item', 'Quantity', 'InvoiceDate', 'CancelledFlag']
            
            for col in required_cols:
                if col not in header:
                    print(f"   [X] Missing column: {col}")
                    print(f"   Header: {header}")
                    return False
            
            print(f"   [OK] All required columns present")
            print(f"   Header: {header}")
    except Exception as e:
        print(f"   [X] Error reading file: {e}")
        return False
    
    # Test 4: Upload file
    print("\n[4/5] Uploading file...")
    try:
        with open(test_file, 'rb') as f:
            files = {'file': (os.path.basename(test_file), f, 'text/csv')}
            data = {
                'support': '0.01',
                'confidence': '0.6',
                'lift': '1.2',
                'avg_price': '15.0'
            }
            
            print(f"   Uploading: {test_file}")
            print(f"   Parameters: support=0.01, confidence=0.6, lift=1.2")
            print(f"   This may take 10-60 seconds...")
            
            response = requests.post(
                f"{base_url}/upload",
                files=files,
                data=data,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"   [OK] Upload successful!")
                print(f"   Analysis ID: {result.get('analysis_id')}")
                print(f"   Transactions: {result.get('results', {}).get('total_transactions')}")
                print(f"   Rules found: {result.get('results', {}).get('filtered_rules')}")
                analysis_id = result.get('analysis_id')
            else:
                print(f"   [X] Upload failed: {response.status_code}")
                try:
                    error = response.json()
                    print(f"   Error: {error.get('error', 'Unknown error')}")
                except:
                    print(f"   Response: {response.text[:200]}")
                return False
                
    except requests.exceptions.Timeout:
        print(f"   [X] Upload timed out")
        print(f"   File may be too large or analysis is taking too long")
        return False
    except Exception as e:
        print(f"   [X] Upload error: {e}")
        return False
    
    # Test 5: Verify results
    print("\n[5/5] Verifying results...")
    try:
        # Check if results directory was created
        result_dir = f"webapp/results/{analysis_id}"
        if os.path.exists(result_dir):
            print(f"   [OK] Results directory created: {result_dir}")
            
            # Check for expected files
            expected_files = [
                'association_rules.csv',
                'product_network.png',
                'product_network.html',
                'business_strategy_report.pdf',
                'pipeline_summary.json',
                'metadata.json'
            ]
            
            for filename in expected_files:
                filepath = os.path.join(result_dir, filename)
                if os.path.exists(filepath):
                    size = os.path.getsize(filepath)
                    print(f"   [OK] {filename} ({size} bytes)")
                else:
                    print(f"   [WARN] {filename} not found")
        else:
            print(f"   [X] Results directory not created")
            return False
            
    except Exception as e:
        print(f"   [X] Verification error: {e}")
        return False
    
    # Success!
    print("\n" + "=" * 70)
    print("[SUCCESS] All tests passed!")
    print("=" * 70)
    print(f"\nView results at: {base_url}/analysis/{analysis_id}")
    print(f"Results saved to: {result_dir}")
    print("\nUpload is working correctly!")
    print("=" * 70)
    
    return True

if __name__ == '__main__':
    try:
        success = test_full_upload()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
