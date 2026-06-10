const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let content = fs.readFileSync(path, "utf-8");

// Find the get method in ChatHandler
const idx = content.indexOf("class ChatHandler(BaseHandler):");
const getIdx = content.indexOf("    @tornado.web.authenticated\n    def get(self, conversation_id):", idx);
const getEndIdx = content.indexOf("\n    @tornado.web.authenticated\n    def post", getIdx);

if (getIdx >= 0 && getEndIdx > getIdx) {
    const oldGet = content.substring(getIdx, getEndIdx);
    
    const newGet = `    @tornado.web.authenticated
    def get(self, conversation_id):
        """显示聊天页面"""
        if not conversation_id.isdigit():
            self.redirect('/admin/conversation/list')
            return
        
        # AJAX请求：返回消息列表JSON
        if self.get_argument('ajax', None):
            messages = ConversationRepository.get_messages(int(conversation_id))
            self.write(json.dumps({
                'status': 'success',
                'messages': messages
            }, ensure_ascii=False))
            return
        
        conversation = ConversationRepository.get_conversation_by_id(int(conversation_id))
        if not conversation:
            self.redirect('/admin/conversation/list')
            return
        
        members = ConversationRepository.get_conversation_members(int(conversation_id))
        messages = ConversationRepository.get_messages(int(conversation_id))
        
        # 获取所有可用的用户和数字员工（用于邀请）
        users = UserRepository.get_users(page=1, page_size=100)
        employees = DigitalEmployeeRepository.get_all_employees()
        
        self.render("chat.html",
                   title=conversation['name'],
                   username=self.current_user,
                   conversation=conversation,
                   members=members,
                   messages=messages,
                   users=users,
                   employees=employees,
                   messages_json=json.dumps(messages),
                   members_json=json.dumps(members))`;
    
    content = content.substring(0, getIdx) + newGet + content.substring(getEndIdx);
    fs.writeFileSync(path, content, "utf-8");
    console.log("OK: Added AJAX support to ChatHandler");
} else {
    console.log("FAIL: ChatHandler get method not found");
}
