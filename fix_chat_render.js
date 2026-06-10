const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/templates/chat.html";
let content = fs.readFileSync(path, "utf-8");

// Replace the server-side message rendering loop to add weather card detection
const oldLoopStart = '<div class="chat-msgs" id="msgBox">';
const oldLoopEnd = '</div>\n<div class="chat-bottom">';

const oldLoop = content.substring(
    content.indexOf(oldLoopStart),
    content.indexOf(oldLoopEnd) + oldLoopEnd.length
);

const newLoop = `<div class="chat-msgs" id="msgBox">
<script>
// Render messages client-side for weather card support
var initialMessages = {% raw messages_json %};
(function(msgs) {
    var box = document.getElementById("msgBox");
    if (!box || !msgs) return;
    // Clear any pre-rendered content inside the script
    box.innerHTML = "";
    
    function renderWeatherCard(data) {
        if (!data || data.type !== "weather") return null;
        return "<div class=\"weather-card\"><div class=\"wc-city\">?? " + (data.city || "δ֪") + "</div><div class=\"wc-temp\">" + (data.icon || "") + " " + (data.temperature || "") + "</div><div class=\"wc-desc\">" + (data.description || "") + "</div><div class=\"wc-details\"><span>?? " + (data.humidity || "") + "</span><span>??? " + (data.wind || "") + "</span><span>??? " + (data.visibility || "") + "</span></div><div class=\"wc-tips\">?? " + (data.tips || "") + "</div></div>";
    }
    
    for (var i = 0; i < msgs.length; i++) {
        var msg = msgs[i];
        var isMe = msg.sender_type === 1;
        var avatarChar = msg.sender_name ? msg.sender_name.substring(0,1) : "?";
        var avatarBg = isMe ? "background:var(--primary);color:#fff" : "background:#e8f5e9;color:#2e7d32";
        var rowClass = isMe ? "me" : "other";
        
        var bubbleHtml = "";
        try {
            var parsed = JSON.parse(msg.content);
            if (parsed.type === "weather") {
                bubbleHtml = renderWeatherCard(parsed);
            }
        } catch(e) {}
        
        if (!bubbleHtml) {
            var safe = (msg.content || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
            bubbleHtml = "<div class=\"msg-bubble\">" + safe + "</div>";
        } else {
            bubbleHtml = "<div class=\"msg-bubble weather-bubble\">" + bubbleHtml + "</div>";
        }
        
        var time = msg.created_at || "";
        var name = msg.sender_name || "δ֪";
        box.insertAdjacentHTML("beforeend", "<div class=\"msg-row " + rowClass + "\"><div class=\"msg-avatar\" style=\"" + avatarBg + ";\">" + avatarChar + "</div><div>" + bubbleHtml + "<div class=\"msg-time\">" + time + " �� " + name + "</div></div></div>");
    }
    box.scrollTop = box.scrollHeight;
})(initialMessages);
</script></div>
<div class="chat-bottom">`;

content = content.replace(oldLoop, newLoop);

fs.writeFileSync(path, content, "utf-8");
console.log("OK: Updated chat.html message rendering for weather cards");
