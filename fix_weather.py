path = r"D:\ClassWkSpace\20260601Xhclass01\day3\XHAgentOs\app\templates\chat.html"
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the weather rendering - make it parse JSON for ALL messages (not just !me)
old = """    var bhtml = '';
    if(!me) {
      try {
        var p = JSON.parse(m.content);
        if(p.type==='weather') {
          bhtml = '<div class=\"msg-bubble weather-bubble\"><div class=\"weather-card\"><div class=\"wc-city\">'+esc(p.city||'')+'</div><div class=\"wc-temp\">'+esc(p.icon||'')+' '+esc(p.temperature||'')+'</div><div class=\"wc-desc\">'+esc(p.description||'')+'</div><div class=\"wc-details\"><span>'+esc(p.humidity||'')+'</span><span>'+esc(p.wind||'')+'</span><span>'+esc(p.visibility||'')+'</span></div><div class=\"wc-tips\">'+esc(p.tips||'')+'</div></div></div>';
        }
      } catch(e){}
    }
    if(!bhtml) bhtml = '<div class=\"msg-bubble\">'+esc(m.content||'')+'</div>';"""

new = """    var bhtml = '';
    // Try weather card for any message (employee replies are JSON)
    try {
      var p = JSON.parse(m.content);
      if(p && p.type==='weather') {
        bhtml = '<div class=\"msg-bubble weather-bubble\"><div class=\"weather-card\"><div class=\"wc-city\">\U0001f4cd '+esc(p.city||'')+'</div><div class=\"wc-temp\">'+esc(p.icon||'')+' '+esc(p.temperature||'')+'</div><div class=\"wc-desc\">'+esc(p.description||'')+'</div><div class=\"wc-details\"><span>\U0001f4a7 '+esc(p.humidity||'')+'</span><span>\U0001f32c\ufe0f '+esc(p.wind||'')+'</span><span>\U0001f441\ufe0f '+esc(p.visibility||'')+'</span></div><div class=\"wc-tips\">\U0001f4a1 '+esc(p.tips||'')+'</div></div></div>';
      }
    } catch(e){}
    if(!bhtml) bhtml = '<div class=\"msg-bubble\">'+esc(m.content||'')+'</div>';"""

if old in content:
    content = content.replace(old, new)
    print("Weather rendering fixed!")
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
else:
    print("Could not find old pattern")
    print("First 80 chars of search target:", repr(old[:80]))
    # Try to find it with different whitespace
    idx = content.find("var bhtml = ''")
    if idx >= 0:
        print("Found 'var bhtml' at", idx)
        print("Context:", repr(content[idx:idx+400]))
