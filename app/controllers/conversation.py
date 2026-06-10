# -*- coding: utf-8 -*-
import json
import tornado.web
import tornado.gen
from app.controllers.base import BaseHandler
from app.models.conversation import ConversationRepository
from app.models.user import UserRepository
from app.models.digital_employee import DigitalEmployeeRepository


class ConversationHandler(BaseHandler):
    """会话管理控制器"""

    @tornado.web.authenticated
    def get(self):
        """显示会话列表页面"""
        conversations = ConversationRepository.get_all_conversations()
        for conv in conversations:
            conv["member_count"] = ConversationRepository.get_member_count(conv["id"])
        self.render("conversation_list.html",
                     title="会话管理",
                     username=self.current_user,
                     conversations=conversations,
                     conversations_json=json.dumps(conversations))

    @tornado.web.authenticated
    def post(self):
        """处理会话操作"""
        action = self.get_body_argument("action", "")
        if action == "add":
            self._add_conversation()
        elif action == "edit":
            self._edit_conversation()
        elif action == "delete":
            self._delete_conversation()
        elif action == "add_member":
            self._add_member()
        elif action == "remove_member":
            self._remove_member()
        else:
            self.write(json.dumps({"status": "error", "message": "未知操作"}))

    def _add_conversation(self):
        name = self.get_body_argument("name", "").strip()
        description = self.get_body_argument("description", "")
        if not name:
            self.write(json.dumps({"status": "error", "message": "请输入群聊名称"}))
            return
        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({"status": "error", "message": "用户不存在"}))
            return
        cid = ConversationRepository.create_conversation(name=name, description=description, created_by=user["id"])
        if cid:
            self.write(json.dumps({"status": "success", "message": "群聊创建成功", "conversation_id": cid}))
        else:
            self.write(json.dumps({"status": "error", "message": "群聊创建失败"}))

    def _edit_conversation(self):
        cid = self.get_body_argument("id", "")
        name = self.get_body_argument("name", "").strip()
        description = self.get_body_argument("description", "")
        if not cid.isdigit() or not name:
            self.write(json.dumps({"status": "error", "message": "参数无效"}))
            return
        ok = ConversationRepository.update_conversation(int(cid), name=name, description=description)
        self.write(json.dumps({"status": "success" if ok else "error", "message": "群聊修改成功" if ok else "群聊修改失败"}))

    def _delete_conversation(self):
        cid = self.get_body_argument("id", "")
        if not cid.isdigit():
            self.write(json.dumps({"status": "error", "message": "无效的群聊ID"}))
            return
        ok = ConversationRepository.delete_conversation(int(cid))
        self.write(json.dumps({"status": "success" if ok else "error", "message": "群聊删除成功" if ok else "群聊删除失败"}))

    def _add_member(self):
        cid = self.get_body_argument("conversation_id", "")
        mt = self.get_body_argument("member_type", "")
        mid = self.get_body_argument("member_id", "")
        if not (cid.isdigit() and mt.isdigit() and mid.isdigit()):
            self.write(json.dumps({"status": "error", "message": "参数无效"}))
            return
        ok = ConversationRepository.add_member(int(cid), int(mt), int(mid))
        self.write(json.dumps({"status": "success" if ok else "error", "message": "成员添加成功" if ok else "成员添加失败，可能已存在"}))

    def _remove_member(self):
        cid = self.get_body_argument("conversation_id", "")
        mt = self.get_body_argument("member_type", "")
        mid = self.get_body_argument("member_id", "")
        if not (cid.isdigit() and mt.isdigit() and mid.isdigit()):
            self.write(json.dumps({"status": "error", "message": "参数无效"}))
            return
        ConversationRepository.remove_member(int(cid), int(mt), int(mid))
        self.write(json.dumps({"status": "success", "message": "成员移除成功"}))


class ChatHandler(BaseHandler):
    """聊天控制器 - 显示聊天页面 + 发送消息AJAX"""

    @tornado.web.authenticated
    def get(self, conversation_id):
        """显示聊天页面"""
        member_type = self.get_argument("member_type", "1")
        member_id = self.get_argument("member_id", None)
        if member_id:
            ConversationRepository.add_member(int(conversation_id), int(member_type), int(member_id))

        conversation = ConversationRepository.get_conversation_by_id(int(conversation_id))
        if not conversation:
            self.set_status(404)
            self.write("会话不存在")
            return

        # AJAX 请求 - 返回消息列表JSON
        if self.get_argument("ajax", None):
            messages = ConversationRepository.get_messages(int(conversation_id), limit=50)
            self.write(json.dumps({"status": "success", "messages": messages}, ensure_ascii=False))
            return

        members = ConversationRepository.get_conversation_members(int(conversation_id))
        messages = ConversationRepository.get_messages(int(conversation_id), limit=50)
        users = UserRepository.get_all_users()
        employees = DigitalEmployeeRepository.get_all_employees()

        self.render("chat.html",
                     title=conversation["name"],
                     username=self.current_user,
                     conversation=conversation,
                     members=members,
                     messages=messages,
                     users=users,
                     employees=employees,
                     messages_json=json.dumps(messages, ensure_ascii=False),
                     members_json=json.dumps(members, ensure_ascii=False))

    @tornado.web.authenticated
    def post(self, conversation_id):
        """发送消息（AJAX）"""
        import re

        if not conversation_id.isdigit():
            self.write(json.dumps({"status": "error", "message": "无效的会话ID"}))
            return

        content = self.get_body_argument("content", "").strip()
        action = self.get_body_argument("action", "send")

        if action == "send" and not content:
            self.write(json.dumps({"status": "error", "message": "消息内容不能为空"}))
            return

        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({"status": "error", "message": "用户不存在"}))
            return

        # 保存用户消息
        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user["id"],
            content=content,
        )
        if not message_id:
            self.write(json.dumps({"status": "error", "message": "消息发送失败"}))
            return

        # 检测@提及并触发回复
        mention_pattern = r"@([\u4e00-\u9fa5\w]+)"
        mentions = re.findall(mention_pattern, content)
        if mentions:
            members = ConversationRepository.get_conversation_members(int(conversation_id))
            for mention in mentions:
                for member in members:
                    member_name = member.get("member_name", "") or ""
                    if member.get("member_type") == 2 and member_name:
                        if mention.startswith(member_name) or member_name.startswith(mention):
                            employee_id = member.get("member_id")
                            reply = ConversationRepository.generate_employee_reply(
                                conversation_id=int(conversation_id),
                                employee_id=employee_id,
                            )
                            if reply:
                                ConversationRepository.send_message(
                                    conversation_id=int(conversation_id),
                                    sender_type=2,
                                    sender_id=employee_id,
                                    content=reply,
                                )
                            break

        self.write(json.dumps({"status": "success", "message": "消息已发送"}))


class ChatStreamHandler(BaseHandler):
    """SSE流式推送新消息"""

    @tornado.web.authenticated
    async def get(self, conversation_id):
        if not conversation_id.isdigit():
            self.set_status(400)
            self.write("Invalid ID")
            return

        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        last_count = len(ConversationRepository.get_messages(int(conversation_id)))
        start_time = tornado.ioloop.IOLoop.current().time()

        while tornado.ioloop.IOLoop.current().time() - start_time < 60:
            try:
                current_messages = ConversationRepository.get_messages(int(conversation_id))
                if len(current_messages) > last_count:
                    new_msgs = current_messages[last_count:]
                    for msg in new_msgs:
                        data = json.dumps({"type": "new_msg", "msg": msg}, ensure_ascii=False)
                        self.write(f"data: {data}\n\n")
                        await self.flush()
                    last_count = len(current_messages)
                await tornado.gen.sleep(1)
            except Exception as e:
                print(f"[SSE] 错误: {e}")
                break

        self.finish()
