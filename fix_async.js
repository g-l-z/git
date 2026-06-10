const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Replace _send_message to make AI reply async
const oldSend = `    def _send_message(self, conversation_id):
        """发送消息"""
        content = self.get_body_argument('content', '').strip()
        
        if not content:
            self.write(json.dumps({'status': 'error', 'message': '消息内容不能为空'}))
            return
        
        if not conversation_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的会话ID'}))
            return
        
        # 获取当前用户ID
        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({'status': 'error', 'message': '用户不存在'}))
            return
        
        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user['id'],
            content=content
        )
        
        if message_id:
            # 检查是否有 @提及，触发数字员工自动回复
            self._handle_mention_reply(int(conversation_id), content)
            self.write(json.dumps({'status': 'success', 'message': '消息发送成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '消息发送失败'}))`;

const newSend = `    async def _send_message(self, conversation_id):
        """发送消息 - 异步处理，AI回复不阻塞前端"""
        import tornado.ioloop
        
        content = self.get_body_argument('content', '').strip()
        
        if not content:
            self.write(json.dumps({'status': 'error', 'message': '消息内容不能为空'}))
            return
        
        if not conversation_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的会话ID'}))
            return
        
        # 获取当前用户ID
        user = UserRepository.get_user_by_username(self.current_user)
        if not user:
            self.write(json.dumps({'status': 'error', 'message': '用户不存在'}))
            return
        
        message_id = ConversationRepository.send_message(
            conversation_id=int(conversation_id),
            sender_type=1,
            sender_id=user['id'],
            content=content
        )
        
        if message_id:
            # 先回复前端，再异步触发AI回复
            self.write(json.dumps({'status': 'success', 'message': '消息发送成功'}))
            await self.flush()
            # 异步执行AI回复，不阻塞当前请求
            tornado.ioloop.IOLoop.current().spawn_callback(
                self._handle_mention_reply, int(conversation_id), content
            )
        else:
            self.write(json.dumps({'status': 'error', 'message': '消息发送失败'}))`;

if (c.includes(oldSend)) {
    c = c.replace(oldSend, newSend);
    fs.writeFileSync(path, c, "utf-8");
    console.log("OK: _send_message now async");
} else {
    console.log("FAIL: oldSend pattern not found");
    
    // Try fuzzier match
    const idx = c.indexOf("def _send_message");
    const endIdx = c.indexOf("def _handle_mention_reply", idx);
    if (idx >= 0 && endIdx > idx) {
        const actual = c.substring(idx, endIdx);
        console.log("Actual method found, length:", actual.length);
        console.log("First 200:", actual.substring(0, 200));
    }
}
