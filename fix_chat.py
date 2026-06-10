import re

file_path = r'D:\ClassWkSpace\20260601Xhclass01\day3\XHAgentOs\app\templates\chat.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

old_pattern = "var avatar = userName.substring(0,1);\n    box.insertAdjacentHTML('beforeend', '<div class=\"msg-row me\"><div class=\"msg-avatar\" style=\"background:var(--primary);color:#fff;\">' + avatar + '</div><div><div class=\"msg-bubble\">' + safe + '</div><div class=\"msg-time\">刚刚 · ' + name + '</div></div></div>');"

new_replacement = "box.insertAdjacentHTML('beforeend', '<div class=\"msg-row me\"><div class=\"msg-avatar\" style=\"background:var(--primary);color:#fff;\">' + avatar + '</div><div><div class=\"msg-bubble\">' + safe + '</div><div class=\"msg-time\">刚刚 · ' + userName + '</div></div></div>');"

if old_pattern in content:
    content = content.replace(old_pattern, new_replacement)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('OK: chat.html fixed')
else:
    print('FAIL: Pattern not found')
    idx = content.find('function sendMsg()')
    if idx >= 0:
        print(repr(content[idx:idx+500]))
