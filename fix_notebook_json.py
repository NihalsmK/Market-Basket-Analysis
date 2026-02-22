"""
Fix invalid control characters in the notebook JSON.
"""

import re

# Read the notebook file
with open('market_basket_analysis.ipynb', 'r', encoding='utf-8', errors='replace') as f:
    content = f.read()

# Remove or replace invalid control characters (except newline, tab, carriage return)
# Valid JSON control characters are: \n (0x0A), \r (0x0D), \t (0x09)
# Remove other control characters (0x00-0x1F except the valid ones)
def remove_invalid_control_chars(text):
    # Keep only valid control characters
    return ''.join(char for char in text if ord(char) >= 32 or char in '\n\r\t')

cleaned_content = remove_invalid_control_chars(content)

# Write the cleaned notebook
with open('market_basket_analysis.ipynb', 'w', encoding='utf-8') as f:
    f.write(cleaned_content)

print("✓ Fixed invalid control characters in notebook")
print(f"  Original size: {len(content)} characters")
print(f"  Cleaned size: {len(cleaned_content)} characters")
print(f"  Removed: {len(content) - len(cleaned_content)} invalid characters")
