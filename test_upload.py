"""
Test script to diagnose upload issues
"""
import os
import sys

def test_upload_setup():
    """Test that upload directories and permissions are correct"""
    print("Testing Upload Configuration...")
    print("=" * 60)
    
    # Check if directories exist
    upload_dir = 'webapp/uploads'
    results_dir = 'webapp/results'
    
    print(f"\n1. Checking directories...")
    if os.path.exists(upload_dir):
        print(f"   [OK] {upload_dir} exists")
    else:
        print(f"   [X] {upload_dir} missing - creating...")
        os.makedirs(upload_dir, exist_ok=True)
        print(f"   [OK] Created {upload_dir}")
    
    if os.path.exists(results_dir):
        print(f"   [OK] {results_dir} exists")
    else:
        print(f"   [X] {results_dir} missing - creating...")
        os.makedirs(results_dir, exist_ok=True)
        print(f"   [OK] Created {results_dir}")
    
    # Check write permissions
    print(f"\n2. Checking write permissions...")
    test_file = os.path.join(upload_dir, 'test_write.txt')
    try:
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        print(f"   [OK] Can write to {upload_dir}")
    except Exception as e:
        print(f"   [X] Cannot write to {upload_dir}: {e}")
        return False
    
    # Check if Flask is installed
    print(f"\n3. Checking Flask installation...")
    try:
        import flask
        print(f"   [OK] Flask is installed")
    except ImportError:
        print(f"   [X] Flask not installed")
        print(f"   Run: pip install Flask")
        return False
    
    # Check if werkzeug is installed
    print(f"\n4. Checking Werkzeug installation...")
    try:
        import werkzeug
        print(f"   [OK] Werkzeug is installed")
    except ImportError:
        print(f"   [X] Werkzeug not installed")
        print(f"   Run: pip install Werkzeug")
        return False
    
    # Check if sample data exists
    print(f"\n5. Checking for sample data...")
    sample_files = [
        'data/sample_transactions.csv',
        'synthetic_transactions.csv'
    ]
    found_sample = False
    for sample in sample_files:
        if os.path.exists(sample):
            print(f"   [OK] Found: {sample}")
            found_sample = True
    
    if not found_sample:
        print(f"   [WARN] No sample data found")
        print(f"   You'll need to provide your own CSV file")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Upload configuration is correct!")
    print("\nTo start the web dashboard:")
    print("  Windows: start_webapp.bat")
    print("  Linux/Mac: ./start_webapp.sh")
    print("\nThen open: http://localhost:5000")
    print("=" * 60)
    
    return True

if __name__ == '__main__':
    success = test_upload_setup()
    sys.exit(0 if success else 1)
