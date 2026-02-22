"""
Quick verification that webapp is ready to use
"""
import os
import sys
import time

def verify_webapp():
    """Verify webapp setup"""
    print("=" * 70)
    print("WEB DASHBOARD VERIFICATION")
    print("=" * 70)
    
    all_ok = True
    
    # Check 1: Files exist
    print("\n[1/6] Checking files...")
    required_files = [
        'webapp/app.py',
        'webapp/templates/base.html',
        'webapp/templates/index.html',
        'webapp/templates/analysis.html',
        'start_webapp.bat',
        'deploy_pipeline.py'
    ]
    
    for filepath in required_files:
        if os.path.exists(filepath):
            print(f"   [OK] {filepath}")
        else:
            print(f"   [X] {filepath} MISSING")
            all_ok = False
    
    # Check 2: Directories exist
    print("\n[2/6] Checking directories...")
    required_dirs = [
        'webapp/uploads',
        'webapp/results',
        'webapp/templates'
    ]
    
    for dirpath in required_dirs:
        if os.path.exists(dirpath):
            print(f"   [OK] {dirpath}/")
        else:
            print(f"   [WARN] {dirpath}/ missing - creating...")
            os.makedirs(dirpath, exist_ok=True)
            print(f"   [OK] Created {dirpath}/")
    
    # Check 3: Dependencies
    print("\n[3/6] Checking dependencies...")
    deps = {
        'flask': 'Flask',
        'werkzeug': 'Werkzeug',
        'pandas': 'Pandas',
        'mlxtend': 'MLxtend'
    }
    
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"   [OK] {name} installed")
        except ImportError:
            print(f"   [X] {name} NOT installed")
            print(f"       Run: pip install {name}")
            all_ok = False
    
    # Check 4: Sample data
    print("\n[4/6] Checking sample data...")
    sample_files = [
        'data/sample_transactions.csv',
        'synthetic_transactions.csv'
    ]
    
    found_sample = False
    for sample in sample_files:
        if os.path.exists(sample):
            print(f"   [OK] {sample}")
            found_sample = True
    
    if not found_sample:
        print(f"   [WARN] No sample data found")
        print(f"   You'll need to provide your own CSV file")
    
    # Check 5: Port availability
    print("\n[5/6] Checking port 5000...")
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', 5000))
    sock.close()
    
    if result == 0:
        print(f"   [WARN] Port 5000 is already in use")
        print(f"   Server may already be running, or another app is using the port")
        print(f"   If server isn't running, change port in webapp/app.py")
    else:
        print(f"   [OK] Port 5000 is available")
    
    # Check 6: Write permissions
    print("\n[6/6] Checking write permissions...")
    test_file = 'webapp/uploads/.test_write'
    try:
        with open(test_file, 'w') as f:
            f.write('test')
        os.remove(test_file)
        print(f"   [OK] Can write to webapp/uploads/")
    except Exception as e:
        print(f"   [X] Cannot write to webapp/uploads/")
        print(f"       Error: {e}")
        all_ok = False
    
    # Summary
    print("\n" + "=" * 70)
    if all_ok:
        print("[SUCCESS] Web dashboard is ready!")
        print("=" * 70)
        print("\nTo start:")
        print("  1. Run: start_webapp.bat (Windows) or ./start_webapp.sh (Linux/Mac)")
        print("  2. Open: http://localhost:5000")
        print("  3. Upload a CSV file and analyze!")
        print("\nTo test upload:")
        print("  Run: python test_full_upload.py")
    else:
        print("[WARNING] Some issues found")
        print("=" * 70)
        print("\nFix the issues marked with [X] above")
        print("Then run this script again to verify")
    
    print("=" * 70)
    
    return all_ok

if __name__ == '__main__':
    success = verify_webapp()
    sys.exit(0 if success else 1)
