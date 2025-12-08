import re

# Read the original file
with open('routes/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Read the new geocode function
with open('new_geocode.py', 'r', encoding='utf-8') as f:
    new_geocode = f.read()

# Find and replace the geocode function
# Pattern to match the entire geocode function
pattern = r'def geocode\(query\):.*?(?=\ndef )'

replacement = new_geocode + '\n'

# Replace
new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Write back
with open('routes/views.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Geocode function replaced successfully!")
