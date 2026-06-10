const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Replace _handle_mention_reply to be async
const oldHandle = c.indexOf("    def _handle_mention_reply(self, conversation_id, content):");
const endHandle = c.indexOf("    def _trigger_employee_reply", oldHandle);

if (oldHandle >= 0 && endHandle > oldHandle) {
    const oldText = c.substring(oldHandle, endHandle);
    const newText = oldText.replace(
        "    def _handle_mention_reply(self, conversation_id, content):",
        "    async def _handle_mention_reply(self, conversation_id, content):"
    );
    c = c.substring(0, oldHandle) + newText + c.substring(endHandle);
    console.log("OK: _handle_mention_reply async");
} else {
    console.log("FAIL: _handle_mention_reply not found");
}

// Replace _trigger_employee_reply to be async
const oldTrig = c.indexOf("    def _trigger_employee_reply(self, conversation_id, employee_id):");
const endTrig = c.indexOf("\n    \nclass", oldTrig);  // Find next class
// Find next def or end of class
const nextDef = c.indexOf("\n    def ", oldTrig + 5);
const classEnd = c.indexOf("\n\nclass", oldTrig + 5);
const endIdx = Math.min(
    nextDef > oldTrig ? nextDef : Infinity,
    classEnd > oldTrig ? classEnd : Infinity,
    c.length
);

if (oldTrig >= 0 && endIdx > oldTrig && endIdx < Infinity) {
    const oldText = c.substring(oldTrig, endIdx);
    const newText = oldText.replace(
        "    def _trigger_employee_reply(self, conversation_id, employee_id):",
        "    async def _trigger_employee_reply(self, conversation_id, employee_id):"
    );
    c = c.substring(0, oldTrig) + newText + c.substring(endIdx);
    console.log("OK: _trigger_employee_reply async");
} else {
    console.log("FAIL: _trigger_employee_reply not found, oldTrig:", oldTrig, "endIdx:", endIdx);
}

fs.writeFileSync(path, c, "utf-8");
console.log("File saved");
