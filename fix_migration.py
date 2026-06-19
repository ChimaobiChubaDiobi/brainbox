import re

with open('logistics/migrations/0002_alter_deliveryzone_options_and_more.py', 'r') as f:
    content = f.read()

# Fix defaults
content = content.replace('default=django.utils.timezone.now, max_length=100', "default='', max_length=100")
content = content.replace('default=django.utils.timezone.now, max_length=20', "default='', max_length=20")
content = content.replace('default=django.utils.timezone.now', "default=''")

# Move AlterUniqueTogether to the end
match = re.search(r"        migrations\.AlterUniqueTogether\(\s+name='deliveryzone',\s+unique_together=\{\('state', 'city', 'zone'\)\},\s+\),\n", content)
if match:
    block = match.group(0)
    content = content.replace(block, "")
    # Insert before the last bracket of operations list
    content = content.replace("    ]\n", block + "    ]\n")

with open('logistics/migrations/0002_alter_deliveryzone_options_and_more.py', 'w') as f:
    f.write(content)

print("Migration fixed!")
