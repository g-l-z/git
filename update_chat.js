const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/templates/chat.html";
let content = fs.readFileSync(path, "utf-8");

// 1. Replace the inline <style> to add @selector and weather card styles
const oldStyleEnd = "</style>";
const newStyles = `<style>
.chat-layout{display:flex;height:calc(100vh - 60px);}
.chat-sidebar{width:280px;background:var(--bg-card);border-right:1px solid var(--border-light);display:flex;flex-direction:column;flex-shrink:0;}
.chat-sidebar .ch-header{padding:16px;border-bottom:1px solid var(--border-light);font-weight:600;}
.member-list{padding:8px;flex:1;overflow-y:auto;}
.member-item{display:flex;align-items:center;gap:10px;padding:8px 12px;border-radius:6px;font-size:14px;}
.member-item:hover{background:var(--primary-bg);}
.member-avatar{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600;flex-shrink:0;}
.chat-main{flex:1;display:flex;flex-direction:column;}
.chat-msgs{flex:1;overflow-y:auto;padding:20px;background:#f8faff;}
.chat-bottom{padding:16px 20px;background:var(--bg-card);border-top:1px solid var(--border-light);position:relative;}
.msg-row{display:flex;gap:12px;margin-bottom:16px;}.msg-row.me{flex-direction:row-reverse;}
.msg-avatar{width:36px;height:36px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600;flex-shrink:0;}
.msg-row.me .msg-avatar{background:var(--primary);color:#fff;}
.msg-row.other .msg-avatar{background:var(--primary-bg);color:var(--primary);}
.msg-bubble{max-width:70%;padding:12px 16px;border-radius:12px;font-size:14px;line-height:1.6;}
.msg-row.me .msg-bubble{background:var(--primary);color:#fff;border-bottom-right-radius:4px;}
.msg-row.other .msg-bubble{background:var(--bg-card);border:1px solid var(--border-light);border-bottom-left-radius:4px;}
.msg-time{font-size:11px;color:var(--text-muted);margin-top:4px;}
.chat-input-wrap{display:flex;gap:10px;position:relative;}
.chat-input-wrap input{flex:1;padding:10px 16px;border:1px solid var(--border-input);border-radius:24px;font-size:14px;outline:none;transition:all .2s;}
.chat-input-wrap input:focus{border-color:var(--primary);box-shadow:0 0 0 3px rgba(26,115,232,0.12);}

/* @selector dropdown */
.at-selector{position:absolute;bottom:100%;left:0;background:#fff;border:1px solid var(--border-light);border-radius:var(--radius-md);box-shadow:var(--shadow-lg);max-height:200px;overflow-y:auto;width:240px;display:none;z-index:200;}
.at-selector .at-item{display:flex;align-items:center;gap:10px;padding:10px 14px;cursor:pointer;font-size:14px;transition:background .1s;}
.at-selector .at-item:hover,.at-selector .at-item.active{background:var(--primary-bg);color:var(--primary);}
.at-selector .at-item .at-badge{width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;background:#e8f5e9;color:#2e7d32;flex-shrink:0;}

/* Weather card */
.weather-card{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);border-radius:16px;padding:20px;color:#fff;min-width:260px;box-shadow:0 8px 32px rgba(102,126,234,0.3);}
.weather-card .wc-city{font-size:16px;opacity:0.9;margin-bottom:4px;}
.weather-card .wc-temp{font-size:36px;font-weight:700;margin:4px 0;}
.weather-card .wc-desc{font-size:14px;opacity:0.85;margin-bottom:12px;}
.weather-card .wc-details{display:flex;gap:16px;font-size:13px;opacity:0.8;}
.weather-card .wc-details span{display:flex;align-items:center;gap:4px;}
.weather-card .wc-tips{margin-top:12px;padding-top:12px;border-top:1px solid rgba(255,255,255,0.2);font-size:13px;opacity:0.9;}
.msg-row.other .msg-bubble.weather-bubble{background:transparent;border:none;max-width:80%;padding:0;}
</style>`;

content = content.replace(oldStyleEnd, newStyles);

// 2. Update the input to handle @ keyup
const oldInput = '<input id="chatInput" placeholder="输入消息... (@提及数字员工可触发自动回复)" onkeydown="if(event.key===\'Enter\')sendMsg()">';
const newInput = '<div class="chat-input-wrap" style="position:relative;"><div class="at-selector" id="atSelector"></div><input id="chatInput" placeholder="输入消息... (@提及数字员工可触发自动回复)" onkeydown="if(event.key===\'Enter\'){event.preventDefault();sendMsg();}" onkeyup="onAtKeyUp(event)">';

content = content.replace(oldInput, newInput);

// 3. Replace the <script> section to add new features
// Find the script section
const scriptStart = content.indexOf("var conversationId");
const scriptEnd = content.lastIndexOf("</script>");

if (scriptStart >= 0 && scriptEnd > scriptStart) {
    const oldScript = content.substring(scriptStart, scriptEnd);
    
    const newScript = `var conversationId = {{ conversation['id'] }};
var employees = {% raw members_json %};
// Filter only digital employee members
var empMembers = (employees || []).filter(function(m) { return m.member_type === 2; });

function toggleInviteList() {
    var t = document.getElementById('inviteType').value;
    document.querySelectorAll('.user-opt').forEach(function(o) { o.style.display = (t === '1') ? '' : 'none'; });
    document.querySelectorAll('.emp-opt').forEach(function(o) { o.style.display = (t === '2') ? '' : 'none'; });
    document.getElementById('inviteMember').value = '';
}

function inviteMember() {
    var type = document.getElementById('inviteType').value;
    var mid = document.getElementById('inviteMember').value;
    if (!mid) { toast('请选择成员', 'warning'); return; }
    api.post('/admin/conversation/list', {action:'add_member', conversation_id:conversationId, member_type:type, member_id:mid})
    .then(function(r) {
        if (r.status === 'success') { toast(r.message, 'success'); closeModal('inviteModal'); setTimeout(function(){location.reload();}, 800); }
        else { toast(r.message, 'error'); }
    });
}

// @mention selector
var atSelectorVisible = false;
var atSelectedIndex = -1;

function onAtKeyUp(e) {
    var input = document.getElementById('chatInput');
    var val = input.value;
    var cursorPos = input.selectionStart;
    var textBefore = val.substring(0, cursorPos);
    var atIdx = textBefore.lastIndexOf('@');
    
    if (atIdx >= 0) {
        var searchText = textBefore.substring(atIdx + 1);
        // If there's a space or punctuation after @, hide selector
        if (/[\\s，。！？、；：]/.test(searchText) || searchText.length > 10) {
            hideAtSelector();
            return;
        }
        // Filter employees
        var matched = empMembers.filter(function(m) {
            var name = m.member_name || '';
            return name.indexOf(searchText) === 0;
        });
        if (matched.length > 0) {
            showAtSelector(matched, searchText);
        } else {
            hideAtSelector();
        }
    } else {
        hideAtSelector();
    }
}

function showAtSelector(list, searchText) {
    var sel = document.getElementById('atSelector');
    sel.innerHTML = '';
    list.forEach(function(m, i) {
        var div = document.createElement('div');
        div.className = 'at-item' + (i === 0 ? ' active' : '');
        div.innerHTML = '<div class="at-badge">' + (m.member_name ? m.member_name.substring(0,1) : '?') + '</div><span>' + m.member_name + '</span>';
        div.onclick = function() { selectAt(m.member_name); };
        div.onmouseover = function() {
            document.querySelectorAll('.at-item').forEach(function(d) { d.classList.remove('active'); });
            div.classList.add('active');
        };
        sel.appendChild(div);
    });
    sel.style.display = 'block';
    atSelectorVisible = true;
    atSelectedIndex = 0;
}

function hideAtSelector() {
    var sel = document.getElementById('atSelector');
    sel.style.display = 'none';
    atSelectorVisible = false;
    atSelectedIndex = -1;
}

function selectAt(name) {
    var input = document.getElementById('chatInput');
    var val = input.value;
    var cursorPos = input.selectionStart;
    var textBefore = val.substring(0, cursorPos);
    var atIdx = textBefore.lastIndexOf('@');
    var newVal = val.substring(0, atIdx) + '@' + name + ' ' + val.substring(cursorPos);
    input.value = newVal;
    input.focus();
    var newPos = atIdx + name.length + 2;
    input.setSelectionRange(newPos, newPos);
    hideAtSelector();
}

// Close @selector on click outside
document.addEventListener('click', function(e) {
    if (atSelectorVisible && !e.target.closest('.chat-input-wrap') && !e.target.closest('.at-selector')) {
        hideAtSelector();
    }
});

function renderWeatherCard(data) {
    if (!data || data.type !== 'weather') return null;
    return '<div class="weather-card"><div class="wc-city">?? ' + (data.city || '未知') + '</div><div class="wc-temp">' + (data.icon || '') + ' ' + (data.temperature || '') + '</div><div class="wc-desc">' + (data.description || '') + '</div><div class="wc-details"><span>?? ' + (data.humidity || '') + '</span><span>??? ' + (data.wind || '') + '</span><span>??? ' + (data.visibility || '') + '</span></div><div class="wc-tips">?? ' + (data.tips || '') + '</div></div>';
}

function sendMsg() {
    var input = document.getElementById('chatInput');
    var raw = input.value.trim();
    if (!raw) return;
    hideAtSelector();
    input.value = '';
    var safe = raw.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/'/g,'&#39;').replace(/"/g,'&quot;');
    var avatar = '{{ username[:1] }}';
    var userName = '{{ username }}';
    box.insertAdjacentHTML('beforeend', '<div class="msg-row me"><div class="msg-avatar" style="background:var(--primary);color:#fff;">' + avatar + '</div><div><div class="msg-bubble">' + safe + '</div><div class="msg-time">刚刚 · ' + userName + '</div></div></div>');
    box.scrollTop = box.scrollHeight;
    var formData = new URLSearchParams();
    formData.append('action', 'send');
    formData.append('content', raw);
    fetch('/admin/conversation/chat/' + conversationId, {
        method: 'POST',
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        credentials: 'same-origin',
        body: formData.toString()
    })
    .then(function(r) { return r.json(); })
    .then(function(r) {
        if (r.status === 'success') {
            // Poll for new messages (employee reply)
            setTimeout(pollNewMessages, 1500);
        } else {
            toast(r.message, 'error');
        }
    })
    .catch(function(e) { toast('发送失败', 'error'); });
}

// Poll for new messages (to get employee replies)
var lastMsgCount = 0;
function pollNewMessages() {
    fetch('/admin/conversation/chat/' + conversationId + '?ajax=1', {
        credentials: 'same-origin'
    })
    .then(function(r) { return r.json(); })
    .then(function(r) {
        if (r.status === 'success' && r.messages) {
            // Only render new messages
            var currentMsgs = box.querySelectorAll('.msg-row').length;
            var msgCount = r.messages.length;
            if (msgCount > currentMsgs) {
                // Clear existing messages and re-render all
                // Actually, just append new ones
                var newMsgs = r.messages.slice(currentMsgs - 1);  // skip the first (our own message was already added)
                // More accurately: render from currentMsgs (which includes the one we added client-side)
                renderMessages(r.messages, currentMsgs);
            }
        }
    })
    .catch(function(e) {});
}

function renderMessages(messages, startIdx) {
    startIdx = startIdx || 0;
    for (var i = startIdx; i < messages.length; i++) {
        var msg = messages[i];
        if (msg.sender_type === 2) {
            // Employee message - check if it's a weather card
            var bubbleHtml = '';
            try {
                var data = JSON.parse(msg.content);
                if (data.type === 'weather') {
                    bubbleHtml = renderWeatherCard(data);
                }
            } catch(e) {}
            
            if (!bubbleHtml) {
                var safeContent = (msg.content || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
                bubbleHtml = '<div class="msg-bubble">' + safeContent + '</div>';
            } else {
                bubbleHtml = '<div class="msg-bubble weather-bubble">' + bubbleHtml + '</div>';
            }
            
            var avatarChar = msg.sender_name ? msg.sender_name.substring(0,1) : '?';
            box.insertAdjacentHTML('beforeend', '<div class="msg-row other"><div class="msg-avatar" style="background:#e8f5e9;color:#2e7d32;">' + avatarChar + '</div><div>' + bubbleHtml + '<div class="msg-time">' + (msg.created_at || '刚刚') + ' · ' + (msg.sender_name || '数字员工') + '</div></div></div>');
        }
    }
    box.scrollTop = box.scrollHeight;
}

var box = document.getElementById('msgBox');
if (box) box.scrollTop = box.scrollHeight;`;

    content = content.substring(0, scriptStart) + newScript + content.substring(scriptEnd);
    fs.writeFileSync(path, content, "utf-8");
    console.log("OK: chat.html updated with @selector, weather card, and message polling");
} else {
    console.log("FAIL: Script section not found");
}
