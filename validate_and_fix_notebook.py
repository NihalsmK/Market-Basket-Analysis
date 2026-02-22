"""
Validate and fix the notebook JSON by escaping problematic characters.
"""

import json
import re

# Read the file
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    content = f.read()

# Try to find the problematic area around character 24863
problem_start = max(0, 24863 - 100)
problem_end = min(len(content), 24863 + 100)
problem_area = content[problem_start:problem_end]

print("Problem area:")
print(repr(problem_area))
print("\n" + "="*80 + "\n")

# Try to parse as JSON to get exact error
try:
    data = json.loads(content)
    print("✓ JSON is valid!")
except json.JSONDecodeError as e:
    print(f"JSON Error: {e}")
    print(f"Position: {e.pos}")
    print(f"Line: {e.lineno}, Column: {e.colno}")
    
    # Show context around error
    error_start = max(0, e.pos - 50)
    error_end = min(len(content), e.pos + 50)
    print(f"\nContext around error:")
    print(repr(content[error_start:error_end]))
