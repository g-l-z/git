import os

content = '''# -*- coding: utf-8 -*-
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
            conv['member_count'] = ConversationRepository.get_member_count(conv['id'])

        self.render("conversation_list.html",
                   title="会话管理",
                   username=self.current_user,
                   conversations=conversations,
                   conversations_json=json.dumps(conversations))

    @tornado.web.authenticated
    def post(self):
        """处理会话操作"""
        action = self.get_body_argument('action', '')

        if action == 'add':
            self._add_conversation()
        elif action == 'edit':
            self._edit_conversation()
        elif action == 'delete':
            self._delete_conversation()
        elif action == 'add_member':
            self._add_member()
        elif action == 'remove_member':
            self._remove_member()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))

    def _add_conversation(self):
        """创建群聊"""
        name = self.get_body_argument('name', '').strip()
        description = self.get_body_argument('description', '')

        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入群聊名称'}))
            return

        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({'status': 'error', 'message': '用户不存在'}))
            return

        conversation_id = ConversationRepository.create_conversation(
            name=name,
            description=description,
            created_by=user['id']
        )

        if conversation_id:
            self.write(json.dumps({'status': 'success', 'message': '群聊创建成功', 'conversation_id': conversation_id}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '群聊创建失败'}))

    def _edit_conversation(self):
        """编辑群聊"""
        conversation_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        description = self.get_body_argument('description', '')

        if not conversation_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的群聊ID'}))
            return

        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入群聊名称'}))
            return

        success = ConversationRepository.update_conversation(
            int(conversation_id),
            name=name,
            description=description
        )

        if success:
            self.write(json.dumps({'status': 'success', 'message': '群聊修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '群聊修改失败'}))

    def _delete_conversation(self):
        """删除群聊"""
        conversation_id = self.get_body_argument('id', '')

        if not conversation_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的群聊ID'}))
            return

        if ConversationRepository.delete_conversation(int(conversation_id)):
            self.write(json.dumps({'status': 'success', 'message': '群聊删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '群聊删除失败'}))

    def _add_member(self):
        """添加群成员"""
        conversation_id = self.get_body_argument('conversation_id', '')
        member_type = self.get_body_argument('member_type', '')
        member_id = self.get_body_argument('member_id', '')

        if not conversation_id.isdigit() or not member_type.isdigit() or not member_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '参数无效'}))
            return

        success = ConversationRepository.add_member(
            int(conversation_id),
            int(member_type),
            int(member_id)
        )

        if success:
            self.write(json.dumps({'status': 'success', 'message': '成员添加成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '成员添加失败，可能已存在'}))

    def _remove_member(self):
        """移除群成员"""
        conversation_id = self.get_body_argument('conversation_id', '')
        member_type = self.get_body_argument('member_type', '')
        member_id = self.get_body_argument('member_id', '')

        if not conversation_id.isdigit() or not member_type.isdigit() or not member_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '参数无效'}))
            return

        success = ConversationRepository.remove_member(
            int(conversation_id),
            int(member_type),
            int(member_id)
        )

        if success:
            self.write(json.dumps({'status': 'success', 'message': '成员移除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '成员移除失败'}))


class ChatHandler(BaseHandler):
    """聊天页面控制器"""

    @tornado.web.authenticated
    def get(self, conversation_id):
        """显示聊天页面"""
        if not conversation_id.isdigit():
            self.redirect("/admin/conversation/list")
            return

        conversation = ConversationRepository.get_conversation_by_id(int(conversation_id))
        if not conversation:
            self.redirect("/admin/conversation/list")
            return

        # AJAX 请求 - 返回消息JSON
        if self.get_argument("ajax", None):
            messages = ConversationRepository.get_messages(int(conversation_id))
            self.write(json.dumps({"status": "success", "messages": messages}, ensure_ascii=False))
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
                   messages_json=json.dumps(messages, ensure_ascii=False),
                   members_json=json.dumps(members, ensure_ascii=False))

    @tornado.web.authenticated
    def post(self, conversation_id):
        """处理聊天操作"""
        action = self.get_body_argument("action", "")

        if action == "send":
            self._send_message(conversation_id)
        else:
            self.write(json.dumps({"status": "error", "message": "未知操作"}))

    def _send_message(self, conversation_id):
        """发送消息并触发AI回复"""
        content = self.get_body_argument("content", "").strip()
        print(f"[Chat] 收到消息: {content[:50]}...")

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

        # 保存用户消息
        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user["id"],
            content=content
        )

        if message_id:
            print(f"[Chat] 消息已保存, ID: {message_id}")
            # 触发@提及回复
            self._handle_mention_reply(int(conversation_id), content)
            self.write(json.dumps({"status": "success", "message": "消息发送成功"}))
        else:
            print(f"[Chat] 消息保存失败")
            self.write(json.dumps({"status": "error", "message": "消息发送失败"}))

    def _handle_mention_reply(self, conversation_id, content):
        """处理@提及回复"""
        import re
        # 匹配@后跟中文或英文单词
        mention_pattern = r"@([\\u4e00-\\u9fa5\\w]+)"
        mentions = re.findall(mention_pattern, content)

        if not mentions:
            print(f"[Chat] 未检测到@提及")
            return

        print(f"[Chat] 检测到@提及: {mentions}")

        members = ConversationRepository.get_conversation_members(conversation_id)
        print(f"[Chat] 会话成员数: {len(members)}")

        for mention in mentions:
            for member in members:
                member_name = member.get("member_name", "") or ""
                if member.get("member_type") == 2 and member_name:
                    # 检查提及是否匹配员工名称
                    if mention.startswith(member_name) or member_name.startswith(mention):
                        print(f"[Chat] 触发员工回复: {member_name} (ID: {member.get('member_id')})")
                        self._trigger_employee_reply(conversation_id, member.get("member_id"))
                        break

    def _trigger_employee_reply(self, conversation_id, employee_id):
        """触发数字员工回复"""
        print(f"[Chat] 开始生成员工回复, conversation_id={conversation_id}, employee_id={employee_id}")

        try:
            reply_content = ConversationRepository.generate_employee_reply(
                conversation_id=conversation_id,
                employee_id=employee_id
            )

            if reply_content:
                print(f"[Chat] 员工回复内容: {reply_content[:100]}...")
                msg_id = ConversationRepository.send_message(
                    conversation_id=conversation_id,
                    sender_type=2,
                    sender_id=employee_id,
                    content=reply_content
                )
                if msg_id:
                    print(f"[Chat] 员工回复已保存, 消息ID: {msg_id}")
                else:
                    print(f"[Chat] 员工回复保存失败")
            else:
                print(f"[Chat] 员工回复内容为空")
        except Exception as e:
            print(f"[Chat] 生成员工回复异常: {e}")
            import traceback
            traceback.print_exc()


class ChatStreamHandler(BaseHandler):
    """聊天SSE流式输出处理器"""

    @tornado.web.authenticated
    async def get(self, conversation_id):
        """SSE流式获取新消息"""
        import time

        if not conversation_id.isdigit():
            self.set_status(404)
            self.finish()
            return

        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        # 获取当前消息数量，用于增量检测
        messages = ConversationRepository.get_messages(int(conversation_id))
        last_count = len(messages)

        # 发送初始连接确认
        self.write(f"data: {json.dumps({'type': 'connected'})}\\n\\n")
        await self.flush()

        # 持续轮询新消息
        timeout = 60  # 60秒超时
        start_time = time.time()

        while time.time() - start_time < timeout:
            try:
                current_messages = ConversationRepository.get_messages(int(conversation_id))

                if len(current_messages) > last_count:
                    new_msgs = current_messages[last_count:]
                    for msg in new_msgs:
                        data = json.dumps({"type": "new_msg", "msg": msg}, ensure_ascii=False)
                        self.write(f"data: {data}\\n\\n")
                        await self.flush()
                    last_count = len(current_messages)

                # 发送心跳
                self.write(f"data: {json.dumps({'type': 'heartbeat'})}\\n\\n")
                await self.flush()

                await tornado.gen.sleep(1)
            except Exception as e:
                print(f"[SSE] 错误: {e}")
                break

        # 发送超时信号
        self.write(f"data: {json.dumps({'type': 'timeout'})}\\n\\n")
        await self.flush()
        self.finish()


class ChatSendStreamHandler(BaseHandler):
    """发送消息并通过SSE流式返回AI回复"""

    @tornado.web.authenticated
    async def post(self, conversation_id):
        """发送消息并流式返回AI回复"""
        if not conversation_id.isdigit():
            self.write(json.dumps({"status": "error", "message": "无效的会话ID"}))
            return

        content = self.get_body_argument("content", "").strip()
        if not content:
            self.write(json.dumps({"status": "error", "message": "消息内容不能为空"}))
            return

        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({"status": "error", "message": "用户不存在"}))
            return

        # 设置SSE响应头
        self.set_header("Content-Type", "text/event-stream")
        self.set_header("Cache-Control", "no-cache")
        self.set_header("Connection", "keep-alive")
        self.set_header("X-Accel-Buffering", "no")

        # 1. 保存用户消息
        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user["id"],
            content=content
        )

        # 发送用户消息确认
        if message_id:
            ack_data = json.dumps({"type": "msg_sent", "message_id": message_id}, ensure_ascii=False)
            self.write(f"data: {ack_data}\\n\\n")
            await self.flush()
        else:
            self.write(f"data: {json.dumps({'type': 'error', 'content': '消息发送失败'})}\\n\\n")
            await self.flush()
            self.finish()
            return

        # 2. 检测@提及并流式回复
        import re
        mention_pattern = r"@([\\u4e00-\\u9fa5\\w]+)"
        mentions = re.findall(mention_pattern, content)

        if mentions:
            members = ConversationRepository.get_conversation_members(int(conversation_id))

            for mention in mentions:
                for member in members:
                    member_name = member.get("member_name", "") or ""
                    if member.get("member_type") == 2 and member_name:
                        if mention.startswith(member_name) or member_name.startswith(mention):
                            employee_id = member.get("member_id")
                            print(f"[SSE Chat] 流式回复员工: {member_name} (ID: {employee_id})")

                            # 使用流式生成回复
                            reply_content = ""
                            try:
                                gen = ConversationRepository.generate_employee_reply(
                                    conversation_id=int(conversation_id),
                                    employee_id=employee_id,
                                    stream=True
                                )
                                if gen:
                                    for chunk in gen:
                                        reply_content += chunk
                                        self.write(f"data: {chunk}\\n\\n")
                                        await self.flush()
                            except Exception as e:
                                print(f"[SSE Chat] 流式回复异常: {e}")
                                # 如果流式失败，尝试非流式
                                try:
                                    reply = ConversationRepository.generate_employee_reply(
                                        conversation_id=int(conversation_id),
                                        employee_id=employee_id
                                    )
                                    if reply:
                                        data = json.dumps({"type": "text", "content": reply})
                                        self.write(f"data: {data}\\n\\n")
                                        await self.flush()
                                        reply_content = reply
                                except Exception as e2:
                                    print(f"[SSE Chat] 非流式回复也失败: {e2}")

                            # 保存完整回复到数据库
                            if reply_content:
                                try:
                                    import json as json_mod
                                    parsed = json_mod.loads(reply_content)
                                    actual_content = parsed.get("content", reply_content) if isinstance(parsed, dict) else reply_content
                                except Exception:
                                    actual_content = reply_content

                                ConversationRepository.send_message(
                                    conversation_id=int(conversation_id),
                                    sender_type=2,
                                    sender_id=employee_id,
                                    content=actual_content
                                )
                            break

        # 发送完成信号
        self.write(f"data: {json.dumps({'type': 'stream_end'})}\\n\\n")
        await self.flush()
        self.finish()
'''

path = r"D:\ClassWkSpace\20260601Xhclass01\day3\XHAgentOs\app\controllers\conversation.py"
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print("Controller written successfully")
