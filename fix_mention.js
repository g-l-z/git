const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let content = fs.readFileSync(path, "utf-8");

// Fix 1: Update regex to stop at Chinese punct and spaces
const oldRegex = "mention_pattern = r'@(\\S+)'";
const newRegex = "mention_pattern = r'@([\\u4e00-\\u9fa5\\w]+)'";

if (content.includes(oldRegex)) {
    content = content.replace(oldRegex, newRegex);
    console.log("OK: Fixed mention regex");
} else {
    console.log("FAIL: Old regex not found, finding alternative...");
    const idx = content.indexOf("mention_pattern");
    if (idx >= 0) {
        console.log("Found at:", idx, "text:", content.substring(idx, idx + 40));
    } else {
        console.log("mention_pattern not found!");
    }
}

fs.writeFileSync(path, content, "utf-8");
