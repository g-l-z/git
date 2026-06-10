const fs = require('fs');
const path = 'D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/templates/chat.html';
let content = fs.readFileSync(path, 'utf-8');

const oldStr = "var avatar = userName.substring(0,1);\n    box.insertAdjacentHTML('beforeend', '<div class=\"msg-row me\"><div class=\"msg-avatar\" style=\"background:var(--primary);color:#fff;\">' + avatar + '</div><div><div class=\"msg-bubble\">' + safe + '</div><div class=\"msg-time\">먼먼 · ' + name + '</div></div></div>');";

const newStr = "box.insertAdjacentHTML('beforeend', '<div class=\"msg-row me\"><div class=\"msg-avatar\" style=\"background:var(--primary);color:#fff;\">' + avatar + '</div><div><div class=\"msg-bubble\">' + safe + '</div><div class=\"msg-time\">먼먼 · ' + userName + '</div></div></div>');";

if (content.includes(oldStr)) {
    content = content.replace(oldStr, newStr);
    fs.writeFileSync(path, content, 'utf-8');
    console.log('chat.html fixed successfully');
} else {
    console.log('Pattern not found!');
}
