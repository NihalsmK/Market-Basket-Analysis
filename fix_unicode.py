"""Fix Unicode issues in Python files for Windows console"""

files_to_fix = ['rule_generation.py', 'network_visualization.py', 'business_insights.py', 'report_generation.py']

for filename in files_to_fix:
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace print with safe_print
        content = content.replace('    print(', '    safe_print(')
        content = content.replace('        print(', '        safe_print(')
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"Fixed {filename}")
    except Exception as e:
        print(f"Error fixing {filename}: {e}")
