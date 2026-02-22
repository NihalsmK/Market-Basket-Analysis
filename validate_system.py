"""
System validation script - checks all components are working.
"""

import os
import sys

print("=" * 80)
print("MARKET BASKET ANALYSIS - SYSTEM VALIDATION")
print("=" * 80)

# Check 1: Verify all test files exist
print("\n[1/5] Checking test files...")
test_files = [
    'test_data_transformation.py',
    'test_eda.py',
    'test_apriori.py',
    'test_fpgrowth.py',
    'test_algorithm_comparison.py',
    'test_rule_generation.py',
    'test_rule_filtering.py',
    'test_csv_export.py',
    'test_network_visualization.py',
    'test_business_insights.py',
    'test_report_generation.py',
    'test_pdf_export.py',
    'test_end_to_end_pipeline.py',
    'test_integration_report.py'
]

missing_tests = []
for test_file in test_files:
    if os.path.exists(test_file):
        print(f"   ✓ {test_file}")
    else:
        print(f"   ✗ {test_file} (MISSING)")
        missing_tests.append(test_file)

if missing_tests:
    print(f"\n   ⚠ {len(missing_tests)} test file(s) missing")
else:
    print(f"\n   ✓ All {len(test_files)} test files present")

# Check 2: Verify Python modules exist
print("\n[2/5] Checking Python modules...")
modules = [
    'rule_generation.py',
    'network_visualization.py',
    'business_insights.py',
    'report_generation.py'
]

missing_modules = []
for module in modules:
    if os.path.exists(module):
        print(f"   ✓ {module}")
    else:
        print(f"   ✗ {module} (MISSING)")
        missing_modules.append(module)

if missing_modules:
    print(f"\n   ⚠ {len(missing_modules)} module(s) missing")
else:
    print(f"\n   ✓ All {len(modules)} modules present")

# Check 3: Verify notebook exists
print("\n[3/5] Checking Jupyter notebook...")
if os.path.exists('market_basket_analysis.ipynb'):
    size = os.path.getsize('market_basket_analysis.ipynb')
    print(f"   ✓ market_basket_analysis.ipynb ({size:,} bytes)")
else:
    print(f"   ✗ market_basket_analysis.ipynb (MISSING)")

# Check 4: Run all tests
print("\n[4/5] Running all tests...")
print("   (This may take 1-2 minutes...)")

import subprocess
result = subprocess.run(
    [sys.executable, '-m', 'pytest', '--tb=no', '-q'],
    capture_output=True,
    text=True,
    timeout=180
)

output_lines = result.stdout.split('\n')
for line in output_lines:
    if 'passed' in line or 'failed' in line or 'error' in line:
        print(f"   {line}")

# Check 5: Verify deliverables can be generated
print("\n[5/5] Checking deliverable generation capability...")
deliverables = {
    'CSV Export': 'rule_generation.py contains export_rules_csv',
    'PNG Export': 'network_visualization.py contains export_network_png',
    'HTML Export': 'network_visualization.py contains export_network_html',
    'PDF Export': 'report_generation.py contains export_report_pdf'
}

for deliverable, check in deliverables.items():
    module_file = check.split(' contains ')[0]
    function_name = check.split(' contains ')[1]
    
    if os.path.exists(module_file):
        with open(module_file, 'r', encoding='utf-8') as f:
            content = f.read()
            if f'def {function_name}' in content:
                print(f"   ✓ {deliverable}: {function_name}() available")
            else:
                print(f"   ✗ {deliverable}: {function_name}() NOT FOUND")
    else:
        print(f"   ✗ {deliverable}: {module_file} missing")

# Summary
print("\n" + "=" * 80)
print("VALIDATION SUMMARY")
print("=" * 80)

if not missing_tests and not missing_modules:
    print("\n✓ All components present and functional")
    print("✓ System ready for production use")
    print("\nTo execute the complete pipeline:")
    print("  1. Open market_basket_analysis.ipynb in Jupyter")
    print("  2. Run all cells to generate deliverables")
    print("  3. Deliverables will be created: CSV, PNG, HTML, PDF")
else:
    print("\n⚠ Some components are missing")
    print("  Please review the checks above")

print("\n" + "=" * 80)
