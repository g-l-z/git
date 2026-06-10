const fs = require("fs");
const content = fs.readFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/models/conversation.py", "utf-8");
const idx = content.indexOf("def generate_employee_reply");
console.log("=== Method start ===");
console.log(content.substring(idx, idx + 400));
console.log("...");
console.log("Has AI call:", content.includes("OpenAI(") ? "YES" : "NO");
console.log("Has weather:", content.includes("weather") ? "YES" : "NO");
console.log("Has fallback:", content.includes("random.choice(templates)") ? "YES" : "NO");
