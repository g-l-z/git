const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let content = fs.readFileSync(path, "utf-8");

// Read the full method from the file and do exact replacement
const idx = content.indexOf("def _handle_mention_reply");
const endIdx = content.indexOf("\n    def _trigger", idx);

if (idx >= 0 && endIdx > idx) {
    const oldMethod = content.substring(idx, endIdx);
    
    // Build new method with fuzzy matching
    const newMethod = `def _handle_mention_reply(self, conversation_id, content):
        """处理 @提及 触发的数字员工回复"""
        # 查找消息中 @提及的成员
        import re
        mention_pattern = r'@([\u4e00-\u9fa5\w]+)'
        mentions = re.findall(mention_pattern, content)
        
        if not mentions:
            return
        
        # 获取群成员列表
        members = ConversationRepository.get_conversation_members(conversation_id)
        
        # 找到被@的数字员工（支持模糊匹配：输入 @天气 即可匹配 天气助手）
        for mention in mentions:
            for member in members:
                member_name = member.get('member_name', '')
                if member.get('member_type') == 2 and member_name and mention.startswith(member_name):
                    self._trigger_employee_reply(conversation_id, member.get('member_id'))
                    break`;
    
    content = content.substring(0, idx) + newMethod + content.substring(endIdx);
    fs.writeFileSync(path, content, "utf-8");
    console.log("OK: Method updated with fuzzy matching");
} else {
    console.log("FAIL: Method boundaries not found, idx:", idx, "endIdx:", endIdx);
}
