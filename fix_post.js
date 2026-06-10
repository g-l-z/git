const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Fix: make post async and await _send_message
// Find the post method
const idx = c.indexOf("    def post(self, conversation_id):\n        \"\"\"\u5904\u7406\u804a\u5929\u64cd\u4f5c\"\"\"");
if (idx >= 0) {
    c = c.substring(0, idx) + "    async def post(self, conversation_id):\n        \"\"\"\u5904\u7406\u804a\u5929\u64cd\u4f5c\"\"\"" + c.substring(idx + 56);
    console.log("OK: post is now async");
}

// Fix: await _send_message
c = c.replace("if action == 'send':\n            self._send_message(conversation_id)",
              "if action == 'send':\n            await self._send_message(conversation_id)");

fs.writeFileSync(path, c, "utf-8");
console.log("OK: _send_message now awaited");
