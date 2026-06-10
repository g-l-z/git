const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let content = fs.readFileSync(path, "utf-8");

// Find and replace the _handle_mention_reply method
const oldMethod = `    def _handle_mention_reply(self, conversation_id, content):
        """处理 @提及 触发的数字员工回�?""
        # 查找消息�?@提及的成�?        import re
        mention_pattern = r'@([\\u4e00-\\u9fa5\\w]+)'
        mentions = re.findall(mention_pattern, content)
        
        if not mentions:
            return
        
        # 获取群成员列�?        members = ConversationRepository.get_conversation_members(conversation_id)
        
        # 找到被@的数字员�?        for mention in mentions:
            for member in members:
                if member.get('member_name') == mention and member.get('member_type') == 2:
                    # 触发数字员工回复
                    self._trigger_employee_reply(conversation_id, member.get('member_id'))
                    break`;

const newMethod = `    def _handle_mention_reply(self, conversation_id, content):
        """处理 @提及 触发的数字员工回�?""
        # 查找消息�?@提及的成�?        import re
        mention_pattern = r'@([\\u4e00-\\u9fa5\\w]+)'
        mentions = re.findall(mention_pattern, content)
        
        if not mentions:
            return
        
        # 获取群成员列�?        members = ConversationRepository.get_conversation_members(conversation_id)
        
        # 找到被@的数字员�?        for mention in mentions:
            for member in members:
                member_name = member.get('member_name', '')
                # 支持模糊匹配：提及的文字以员工名称开头即可触�?
                if member.get('member_type') == 2 and member_name and mention.startswith(member_name):
                    # 触发数字员工回复
                    self._trigger_employee_reply(conversation_id, member.get('member_id'))
                    break`;

if (content.includes(oldMethod)) {
    content = content.replace(oldMethod, newMethod);
    fs.writeFileSync(path, content, "utf-8");
    console.log("OK: Updated _handle_mention_reply with fuzzy matching");
} else {
    console.log("FAIL: Method pattern not found");
    const idx = content.indexOf("_handle_mention_reply");
    if (idx >= 0) {
        console.log("Found at:", idx);
        console.log(content.substring(idx, idx + 600));
    }
}
