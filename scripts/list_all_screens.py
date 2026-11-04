# -*- coding: utf-8 -*-
import re

with open('frontend/js/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Find the router switch statement
m = re.search(r'switch\s*\(\s*name\s*\)\s*\{(.*?)\n\s*default:', text, re.DOTALL)
if m:
    switch_body = m.group(1)
    cases = re.findall(r"case\s+'([^']+)':\s*(.*?)(?=(?:case\s+'|break;|\}))", switch_body, re.DOTALL)
    for c, code in cases:
        print(f"Screen: '{c}'")
else:
    print("Switch not found, searching all cases:")
    cases = re.findall(r"case\s+'([^']+)':", text)
    print(set(cases))

