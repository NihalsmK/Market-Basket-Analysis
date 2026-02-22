"""
Diagnose upload issue - check what's happening
"""
import os
import sys

print("=" * 70)
print("UPLOAD ISSUE DIAGNOSIS")
print("=" * 70)

# Check 1: Is server running?
print("\n[1] Checking if server is running...")
import socket
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
result = sock.connect_ex(('localhost', 5000))
sock.close()

if result == 0:
    print("   [OK] Server is running on port 5000")
    
    # Try to connect to health endpoint
    try:
        import requests
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            print("   [OK] Server is responding")
            health = response.json()
            print(f"   Status: {health.get('status')}")
        else:
            print(f"   [WARN] Server returned status {response.status_code}")
    except Exception as e:
        print(f"   [WARN] Cannot connect to health endpoint: {e}")
else:
    print("   [X] Server is NOT running on port 5000")
    print("   Run: start_webapp.bat")
    sys.exit(1)

# Check 2: Check upload directory
print("\n[2] Checking upload directory...")
upload_dir = 'webapp/uploads'
if os.path.exists(upload_dir):
    print(f"   [OK] {upload_dir} exists")
    files = os.listdir(upload_dir)
    if files:
        print(f"   Files in upload directory: {len(files)}")
        for f in files[:5]:
            print(f"      - {f}")
    else:
        print(f"   Directory is empty (no uploads yet)")
else:
    print(f"   [X] {upload_dir} does NOT exist")

# Check 3: Check if sample data exists
print("\n[3] Checking sample data...")
sample_files = [
    'data/sample_transactions.csv',
    'synthetic_transactions.csv'
]

for sample in sample_files:
    if os.path.exists(sample):
        size = os.path.getsize(sample)
        print(f"   [OK] {sample} ({size} bytes)")
        
        # Check first line
        with open(sample, 'r') as f:
            header = f.readline().strip()
            print(f"      Header: {header[:80]}...")
        break

# Check 4: What happens when we try to upload?
print("\n[4] Testing actual upload...")
print("   Please describe what happens:")
print("   - Do you see the upload zone?")
print("   - Can you click it?")
print("   - Does file picker open?")
print("   - Can you select a file?")
print("   - Does filename appear?")
print("   - What happens when you click 'Run Analysis'?")
print("   - Any error message?")

print("\n[5] Check browser console...")
print("   1. Open browser (Chrome/Firefox/Edge)")
print("   2. Go to http://localhost:5000")
print("   3. Press F12 to open Developer Tools")
print("   4. Go to 'Console' tab")
print("   5. Try to upload a file")
print("   6. Look for any RED error messages")
print("   7. Copy and share those errors")

print("\n[6] Check server terminal...")
print("   Look at the terminal where you ran start_webapp.bat")
print("   When you try to upload, do you see any messages?")
print("   Copy and share any error messages")

print("\n" + "=" * 70)
print("NEXT STEPS:")
print("=" * 70)
print("\n1. Try the test page: http://localhost:5000/test-upload")
print("   This is simpler and might work better")
print("\n2. Check browser console (F12) for JavaScript errors")
print("\n3. Check server terminal for Python errors")
print("\n4. Try a different browser (Chrome, Firefox, Edge)")
print("\n5. Share the exact error message you see")
print("=" * 70)
