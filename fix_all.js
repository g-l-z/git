const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Find the ChatHandler class and replace everything after it
const startIdx = c.indexOf("class ChatHandler(BaseHandler):");
const endIdx = c.indexOf("\n\n\nclass ", startIdx + 1);
const actualEnd = endIdx >= startIdx ? endIdx : c.length;

const newChatHandler = `class ChatHandler(BaseHandler):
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
    async def post(self, conversation_id):
        """处理聊天操作"""
        action = self.get_body_argument("action", "")

        if action == "send":
            await self._send_message(conversation_id)
        else:
            self.write(json.dumps({"status": "error", "message": "未知操作"}))

    async def _send_message(self, conversation_id):
        """发送消息 - 异步处理，AI回复不阻塞前端"""
        import tornado.ioloop

        content = self.get_body_argument("content", "").strip()

        if not content:
            self.write(json.dumps({"status": "error", "message": "消息内容不能为空"}))
            return

        if not conversation_id.isdigit():
            self.write(json.dumps({"status": "error", "message": "无效的会话ID"}))
            return

        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({"status": "error", "message": "用户不存在"}))
            return

        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user["id"],
            content=content,
        )

        if message_id:
            self.write(json.dumps({"status": "success", "message": "消息发送成功"}))
            await self.flush()
            tornado.ioloop.IOLoop.current().spawn_callback(
                self._handle_mention_reply, int(conversation_id), content
            )
        else:
            self.write(json.dumps({"status": "error", "message": "消息发送失败"}))

    async def _handle_mention_reply(self, conversation_id, content):
        """处理 @提及 触发的数字员工回复"""
        import re

        mention_pattern = r"@([\u4e00-\u9fa5\w]+)"
        mentions = re.findall(mention_pattern, content)

        if not mentions:
            return

        members = ConversationRepository.get_conversation_members(conversation_id)

        for mention in mentions:
            for member in members:
                member_name = member.get("member_name", "")
                if member.get("member_type") == 2 and member_name and mention.startswith(member_name):
                    await self._trigger_employee_reply(conversation_id, member.get("member_id"))
                    break

    async def _trigger_employee_reply(self, conversation_id, employee_id):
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

c = c.substring(0, startIdx) + newChatHandler + c.substring(actualEnd);
fs.writeFileSync(path, c, "utf-8");
console.log("OK: ChatHandler fully rewritten with proper async/await");
