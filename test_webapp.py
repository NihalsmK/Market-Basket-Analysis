"""
Quick test to verify web application setup
"""
import os
import sys

def test_webapp_structure():
    """Test that all webapp files and directories exist"""
    print("Testing Web Application Structure...")
    print("=" * 60)
    
    checks = []
    
    # Check main app file
    if os.path.exists('webapp/app.py'):
        print("[OK] webapp/app.py exists")
        checks.append(True)
    else:
        print("[X] webapp/app.py missing")
        checks.append(False)
    
    # Check templates
    templates = ['base.html', 'index.html', 'analysis.html']
    for template in templates:
        path = f'webapp/templates/{template}'
        if os.path.exists(path):
            print(f"[OK] {path} exists")
            checks.append(True)
        else:
            print(f"[X] {path} missing")
            checks.append(False)
    
    # Check directories
    directories = ['webapp/uploads', 'webapp/results', 'webapp/static']
    for directory in directories:
        if os.path.exists(directory):
            print(f"[OK] {directory}/ exists")
            checks.append(True)
        else:
            print(f"[X] {directory}/ missing")
            checks.append(False)
    
    # Check startup scripts
    if os.path.exists('start_webapp.bat'):
        print("[OK] start_webapp.bat exists")
        checks.append(True)
    else:
        print("[X] start_webapp.bat missing")
        checks.append(False)
    
    if os.path.exists('start_webapp.sh'):
        print("[OK] start_webapp.sh exists")
        checks.append(True)
    else:
        print("[X] start_webapp.sh missing")
        checks.append(False)
    
    # Check Flask installation
    try:
        import flask
        try:
            from importlib.metadata import version
            flask_version = version('flask')
        except:
            flask_version = "installed"
        print(f"[OK] Flask {flask_version} installed")
        checks.append(True)
    except ImportError:
        print("[X] Flask not installed")
        checks.append(False)
    
    # Check werkzeug installation
    try:
        import werkzeug
        try:
            from importlib.metadata import version
            werkzeug_version = version('werkzeug')
        except:
            werkzeug_version = "installed"
        print(f"[OK] Werkzeug {werkzeug_version} installed")
        checks.append(True)
    except ImportError:
        print("[X] Werkzeug not installed")
        checks.append(False)
    
    print("=" * 60)
    
    if all(checks):
        print("\n[SUCCESS] All webapp components are ready!")
        print("\nTo start the web dashboard:")
        print("  Windows: start_webapp.bat")
        print("  Linux/Mac: ./start_webapp.sh")
        print("\nThen open: http://localhost:5000")
        return 0
    else:
        print(f"\n[WARNING] {checks.count(False)} checks failed")
        print("Some components may be missing")
        return 1

if __name__ == '__main__':
    sys.exit(test_webapp_structure())
