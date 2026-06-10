const fs = require("fs");

// 1. Verify conversation.py changes
let conv = fs.readFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py", "utf-8");
console.log("=== conversation.py ===");
console.log("Regex fix:", conv.includes("@([\\u4e00-\\u9fa5\\w]+)") ? "OK" : "FAIL");
console.log("Fuzzy match:", conv.includes("mention.startswith(member_name)") ? "OK" : "FAIL");
console.log("AJAX support:", conv.includes("self.get_argument('ajax', None)") ? "OK" : "FAIL");
console.log("JSON messages:", conv.includes("'messages': messages") ? "OK" : "FAIL");

// 2. Verify chat.html changes
let chat = fs.readFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/templates/chat.html", "utf-8");
console.log("\n=== chat.html ===");
console.log("At selector UI:", chat.includes("atSelector") ? "OK" : "FAIL");
console.log("Weather card:", chat.includes("weather-card") ? "OK" : "FAIL");
console.log("Polling:", chat.includes("pollNewMessages") ? "OK" : "FAIL");
console.log("Client render:", chat.includes("initialMessages") ? "OK" : "FAIL");
console.log("No duplicate avatar:", chat.includes("var avatar = userName.substring") ? "FAIL" : "OK");
console.log("Uses userName:", chat.includes("userName") ? "OK" : "FAIL");
