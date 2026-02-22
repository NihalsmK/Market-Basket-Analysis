"""
Fix unescaped newlines in the notebook JSON.
"""

import re

# Read the file
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and fix the problematic line (around line 635)
# The issue is that there's a literal newline in a JSON string value
# We need to find strings that have unescaped newlines

fixed_lines = []
in_string = False
string_start_quote = None

for i, line in enumerate(lines):
    # Check line 630-640 specifically
    if 630 <= i+1 <= 640:
        # This is the problematic area - check if it has unescaped newlines in strings
        # The pattern is:    "    Parameters:
        # Should be:         "    Parameters:\\n",
        
        # If line starts with spaces and quote and ends without proper escaping
        if line.strip().startswith('"') and not line.strip().endswith('",\n') and not line.strip().endswith('"\n'):
            # This line might have an unescaped newline
            # Add \\n", at the end
            line = line.rstrip() + '\\n",\n'
            print(f"Fixed line {i+1}: {repr(line[:60])}")
    
    fixed_lines.append(line)

# Write back
with open('market_basket_analysis_fixed.ipynb', 'w', encoding='utf-8') as f:
    f.writelines(fixed_lines)

print("\n✓ Created fixed notebook: market_basket_analysis_fixed.ipynb")

# Try to parse it
import json
try:
    with open('market_basket_analysis_fixed.ipynb', 'r', encoding='utf-8') as f:
        data = json.load(f)
    print("✓ Fixed notebook is valid JSON!")
    
    # Replace original
    import shutil
    shutil.copy('market_basket_analysis_fixed.ipynb', 'market_basket_analysis.ipynb')
    print("✓ Replaced original notebook with fixed version")
    
except json.JSONDecodeError as e:
    print(f"✗ Still has JSON error: {e}")
