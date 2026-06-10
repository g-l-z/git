import re

path = r"D:\ClassWkSpace\20260601Xhclass01\day3\XHAgentOs\app\models\conversation.py"
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Find the problematic indentation
# The issue is the comment "非天气查询" at wrong indent level
# Let's fix it by replacing the exact wrong-indented section

# Method 1: Fix the indentation of the comment
old = '                        # 非天气查询：调用AI模型（不注入天气相关技能prompt）\n            if employee.get("model_engine_id"):'
new = '            # 非天气查询：调用AI模型（不注入天气相关技能prompt）\n            if employee.get("model_engine_id"):'
content = content.replace(old, new)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Indentation fixed!")
# Verify
lines = content.split('\n')
for i, line in enumerate(lines):
    if '非天气查询' in line or ('model_engine_id' in line and line.strip().startswith('if')):
        indent = len(line) - len(line.lstrip())
        print(f"Line {i+1}: indent={indent} content={line.strip()[:60]}")
