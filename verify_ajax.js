const fs = require("fs");
const content = fs.readFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py", "utf-8");

console.log("Has ajax=1 support:", content.includes("self.get_argument('ajax', None)") ? "YES" : "NO");
console.log("Has fuzzy mention match:", content.includes("mention.startswith") ? "YES" : "NO");

const idx = content.indexOf("def get(self, conversation_id)");
const endIdx = content.indexOf("def post", idx);
console.log("\n=== GET method (relevant parts) ===");
const section = content.substring(idx, endIdx);
// Show only AJAX and render parts
const lines = section.split("\n");
lines.forEach(function(l) {
    if (l.includes("ajax") || l.includes("render") || l.includes("messages") || l.includes("write")) {
        console.log(l.trim());
    }
});
