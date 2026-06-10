const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Replace ChatHandler completely - use threading instead of spawn_callback
const startIdx = c.indexOf("class ChatHandler(BaseHandler):");
const endIdx = c.indexOf("\n\n\n\nclass ", startIdx + 1);
const actualEnd = endIdx >= startIdx ? endIdx : c.length;

const newHandler = `class ChatHandler(BaseHandler):
    """聊天页面控制器"""

    @tornado.web.authenticated
    def get(self, conversation_id):
        """显示聊天页面"""
        if not conversation_id.isdigit():
            self.redirect("/admin/conversation/list")
            return

        if self.get_argument("ajax", None):
            messages = ConversationRepository.get_messages(int(conversation_id))
            self.write(json.dumps({"status": "success", "messages": messages}, ensure_ascii=False))
            return

        conversation = ConversationRepository.get_conversation_by_id(int(conversation_id))
        if not conversation:
            self.redirect("/admin/conversation/list")
            return

        members = ConversationRepository.get_conversation_members(int(conversation_id))
        messages = ConversationRepository.get_messages(int(conversation_id))

        users = UserRepository.get_users(page=1, page_size=100)
        employees = DigitalEmployeeRepository.get_all_employees()

        self.render("chat.html",
            title=conversation["name"],
            username=self.current_user,
            conversation=conversation,
            members=members,
            messages=messages,
            users=users,
            employees=employees,
            messages_json=json.dumps(messages),
            members_json=json.dumps(members))

    @tornado.web.authenticated
    def post(self, conversation_id):
        """处理聊天操作"""
        action = self.get_body_argument("action", "")

        if action == "send":
            self._send_message(conversation_id)
        else:
            self.write(json.dumps({"status": "error", "message": "\u672a\u77e5\u64cd\u4f5c"}))

    def _send_message(self, conversation_id):
        """发送消息 - 使用线程异步处理AI回复，不阻塞前端"""
        import threading

        content = self.get_body_argument("content", "").strip()

        if not content:
            self.write(json.dumps({"status": "error", "message": "\u6d88\u606f\u5185\u5bb9\u4e0d\u80fd\u4e3a\u7a7a"}))
            return

        if not conversation_id.isdigit():
            self.write(json.dumps({"status": "error", "message": "\u65e0\u6548\u7684\u4f1a\u8bddID"}))
            return

        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({"status": "error", "message": "\u7528\u6237\u4e0d\u5b58\u5728"}))
            return

        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user["id"],
            content=content,
        )

        if message_id:
            self.write(json.dumps({"status": "success", "message": "\u6d88\u606f\u53d1\u9001\u6210\u529f"}))
            self.flush()

            # 在线程中执行AI回复，不阻塞当前请求
            t = threading.Thread(
                target=self._handle_mention_reply,
                args=(int(conversation_id), content),
                daemon=True,
            )
            t.start()
        else:
            self.write(json.dumps({"status": "error", "message": "\u6d88\u606f\u53d1\u9001\u5931\u8d25"}))

    def _handle_mention_reply(self, conversation_id, content):
        """处理 @提及 触发的数字员工回复"""
        import re

        mention_pattern = r"@([\u4e00-\u9fa5\\w]+)"
        mentions = re.findall(mention_pattern, content)

        if not mentions:
            return

        members = ConversationRepository.get_conversation_members(conversation_id)

        for mention in mentions:
            for member in members:
                member_name = member.get("member_name", "")
                if member.get("member_type") == 2 and member_name and mention.startswith(member_name):
                    self._trigger_employee_reply(conversation_id, member.get("member_id"))
                    break

    def _trigger_employee_reply(self, conversation_id, employee_id):
        """触发数字员工自动回复"""
        reply_content = ConversationRepository.generate_employee_reply(conversation_id, employee_id)

        if reply_content:
            ConversationRepository.send_message(
                conversation_id=conversation_id,
                sender_type=2,
                sender_id=employee_id,
                content=reply_content,
            )
`;

c = c.substring(0, startIdx) + newHandler + c.substring(actualEnd);
fs.writeFileSync(path, c, "utf-8");
console.log("OK: ChatHandler rewritten with threading approach");
