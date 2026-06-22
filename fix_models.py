#!/usr/bin/env python3
"""Fix models.py relationship type hints"""

import re

with open(r'e:\4th sem\SE\Final\project\Implementation\backend\app\models.py', 'r') as f:
    content = f.read()

# Remove quotes from type hints in Relationship assignments
# Pattern 1: SomeType = Relationship(...)  where type has quotes like "SomeType"
content = re.sub(r':\s+"([A-Za-z_][A-Za-z0-9_]*)"\s+=\s+Relationship\(', r': \1 = Relationship(', content)

# Pattern 2: List["SomeType"] = Relationship(...)
content = re.sub(r':\s+List\["([A-Za-z_][A-Za-z0-9_]*)"\]\s+=\s+Relationship\(', r': List[\1] = Relationship(', content)

with open(r'e:\4th sem\SE\Final\project\Implementation\backend\app\models.py', 'w') as f:
    f.write(content)

print("[OK] Fixed all Relationship type hints in models.py")
