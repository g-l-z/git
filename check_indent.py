path = r'D:\ClassWkSpace\20260601Xhclass01\day3\XHAgentOs\app\models\conversation.py'
content = open(path, 'r', encoding='utf-8').read()

# Show where the indentation issue is
lines = content.split('\n')
for i, line in enumerate(lines):
    if '\u975e\u5929\u6c14' in line or i >= 320 and i <= 325:
        print(f'Line {i+1}: [{len(line) - len(line.lstrip())} spaces] {line.strip()[:60]}')
