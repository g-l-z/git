# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection

class ConversationRepository:
    """会话管理数据模型"""

    @staticmethod
    def init_table():
        """初始化会话表"""
        try:
            with get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        description TEXT DEFAULT '',
                        avatar TEXT DEFAULT '',
                        type INTEGER DEFAULT 1,
                        status INTEGER DEFAULT 1,
                        created_by INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (created_by) REFERENCES users(id)
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS conversation_members (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        conversation_id INTEGER NOT NULL,
                        member_type INTEGER NOT NULL,
                        member_id INTEGER NOT NULL,
                        role INTEGER DEFAULT 2,
                        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (conversation_id) REFERENCES conversations(id),
                        UNIQUE(conversation_id, member_type, member_id)
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        conversation_id INTEGER NOT NULL,
                        sender_type INTEGER NOT NULL,
                        sender_id INTEGER NOT NULL,
                        content TEXT NOT NULL,
                        content_type INTEGER DEFAULT 1,
                        status INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (conversation_id) REFERENCES conversations(id)
                    )
                """)
                return True
        except sqlite3.Error as e:
            print(f"初始化会话表失败: {e}")
            return False

    @staticmethod
    def create_conversation(name, created_by, description="", avatar="", type=1):
        """创建群聊"""
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO conversations (name, description, avatar, type, created_by) VALUES (?, ?, ?, ?, ?)",
                    (name, description, avatar, type, created_by),
                )
                conversation_id = cursor.lastrowid
                conn.execute(
                    "INSERT INTO conversation_members (conversation_id, member_type, member_id, role) VALUES (?, ?, ?, ?)",
                    (conversation_id, 1, created_by, 1),
                )
                return conversation_id
        except sqlite3.IntegrityError:
            return None

    @staticmethod
    def get_all_conversations():
        """获取所有群聊"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT c.*, u.username as creator_name
                    FROM conversations c
                    LEFT JOIN users u ON c.created_by = u.id
                    ORDER BY c.updated_at DESC
                """).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取群聊失败: {e}")
            return []

    @staticmethod
    def get_conversation_by_id(conversation_id):
        """根据ID获取群聊"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT c.*, u.username as creator_name FROM conversations c LEFT JOIN users u ON c.created_by = u.id WHERE c.id = ?",
                    (conversation_id,),
                ).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"获取群聊失败: {e}")
            return None

    @staticmethod
    def update_conversation(conversation_id, name=None, description=None, avatar=None):
        """更新群聊"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                if name is not None:
                    updates.append("name = ?")
                    params.append(name)
                if description is not None:
                    updates.append("description = ?")
                    params.append(description)
                if avatar is not None:
                    updates.append("avatar = ?")
                    params.append(avatar)
                if updates:
                    params.append(conversation_id)
                    updates.append("updated_at = CURRENT_TIMESTAMP")
                    conn.execute(f"UPDATE conversations SET {', '.join(updates)} WHERE id = ?", params)
                return True
        except sqlite3.Error as e:
            print(f"更新群聊失败: {e}")
            return False

    @staticmethod
    def delete_conversation(conversation_id):
        """删除群聊"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
                conn.execute("DELETE FROM conversation_members WHERE conversation_id = ?", (conversation_id,))
                conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
                return True
        except sqlite3.Error as e:
            print(f"删除群聊失败: {e}")
            return False

    @staticmethod
    def get_member_count(conversation_id):
        """获取成员数量"""
        try:
            with get_connection() as conn:
                row = conn.execute(
                    "SELECT COUNT(*) FROM conversation_members WHERE conversation_id = ?",
                    (conversation_id,),
                ).fetchone()
                return row[0]
        except sqlite3.Error as e:
            print(f"获取成员数量失败: {e}")
            return 0

    @staticmethod
    def get_conversation_members(conversation_id):
        """获取群成员列表"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT cm.*,
                           CASE WHEN cm.member_type = 1 THEN u.username ELSE e.name END as member_name
                    FROM conversation_members cm
                    LEFT JOIN users u ON cm.member_type = 1 AND cm.member_id = u.id
                    LEFT JOIN digital_employees e ON cm.member_type = 2 AND cm.member_id = e.id
                    WHERE cm.conversation_id = ?
                    ORDER BY cm.role DESC, cm.joined_at ASC
                """, (conversation_id,)).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取群成员失败: {e}")
            return []

    @staticmethod
    def add_member(conversation_id, member_type, member_id, role=2):
        """添加成员"""
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO conversation_members (conversation_id, member_type, member_id, role) VALUES (?, ?, ?, ?)",
                    (conversation_id, member_type, member_id, role),
                )
                return True
        except sqlite3.Error as e:
            print(f"添加成员失败: {e}")
            return False

    @staticmethod
    def remove_member(conversation_id, member_type, member_id):
        """移除成员"""
        try:
            with get_connection() as conn:
                conn.execute(
                    "DELETE FROM conversation_members WHERE conversation_id = ? AND member_type = ? AND member_id = ?",
                    (conversation_id, member_type, member_id),
                )
                return True
        except sqlite3.Error as e:
            print(f"移除成员失败: {e}")
            return False

    @staticmethod
    def send_message(conversation_id, sender_type, sender_id, content, content_type=1):
        """发送消息"""
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO messages (conversation_id, sender_type, sender_id, content, content_type) VALUES (?, ?, ?, ?, ?)",
                    (conversation_id, sender_type, sender_id, content, content_type),
                )
                conn.execute(
                    "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (conversation_id,),
                )
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"发送消息失败: {e}")
            return None

    @staticmethod
    def get_messages(conversation_id, limit=50):
        """获取消息列表"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT m.*,
                           CASE WHEN m.sender_type = 1 THEN u.username ELSE e.name END as sender_name
                    FROM messages m
                    LEFT JOIN users u ON m.sender_type = 1 AND m.sender_id = u.id
                    LEFT JOIN digital_employees e ON m.sender_type = 2 AND m.sender_id = e.id
                    WHERE m.conversation_id = ?
                    ORDER BY m.created_at ASC
                    LIMIT ?
                """, (conversation_id, limit)).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取消息失败: {e}")
            return []

    @staticmethod
    def generate_employee_reply(conversation_id, employee_id):
        """生成数字员工回复 - 调用AI模型生成智能回复"""
        try:
            import json
            import random

            from app.models.digital_employee import DigitalEmployeeRepository
            from app.models.model_engine import ModelEngineRepository

            employee = DigitalEmployeeRepository.get_employee_by_id(employee_id)
            if not employee:
                return None

            skills = DigitalEmployeeRepository.get_employee_skills(employee_id)
            skill_names = [skill["name"] for skill in skills] if skills else []

            messages = ConversationRepository.get_messages(conversation_id, limit=10)

            last_user_msg = ""
            for msg in reversed(messages):
                if msg.get("sender_type") == 1:
                    last_user_msg = msg["content"]
                    break
            if not last_user_msg:
                last_user_msg = messages[-1]["content"] if messages else ""

            has_weather_skill = any("\u5929\u6c14" in skill["name"] for skill in skills)
            weather_keywords = ["\u5929\u6c14", "\u6e29\u5ea6", "\u6c14\u6e29", "\u4e0b\u96e8", "\u6674\u5929", "\u9884\u62a5", "\u964d\u96e8", "\u964d\u96ea", "\u98ce\u529b", "\u6e7f\u5ea6"]
            is_weather_query = has_weather_skill and any(kw in last_user_msg for kw in weather_keywords)

            if is_weather_query:
                city_names = ["\u5317\u4eac", "\u4e0a\u6d77", "\u5e7f\u5dde", "\u6df1\u5733", "\u6210\u90fd", "\u676d\u5dde", "\u5357\u4eac", "\u91cd\u5e86", "\u897f\u5b89", "\u6b66\u6c49", "\u5929\u6d25", "\u82cf\u5dde", "\u957f\u6c99", "\u90d1\u5dde", "\u9752\u5c9b", "\u6606\u660e"]
                city = "\u672c\u5730"
                for name in city_names:
                    if name in last_user_msg:
                        city = name
                        break

                ai_reply = None
                if employee.get("model_engine_id"):
                    engine = ModelEngineRepository.get_engine_by_id(employee["model_engine_id"])
                    if engine and engine.get("api_key") and engine.get("base_url"):
                        try:
                            from openai import OpenAI
                            client = OpenAI(api_key=engine["api_key"], base_url=engine["base_url"])
                            response = client.chat.completions.create(
                                model=engine["model_name"],
                                messages=[
                                    {"role": "system", "content": f"\u4f60\u662f\u5929\u6c14\u9884\u62a5\u52a9\u624b\u3002\u8bf7\u4ee5JSON\u683c\u5f0f\u56de\u590d\uff0c\u5305\u542b\uff1atype(\u56fa\u5b9a\u4e3aweather)\uff0ccity(\u57ce\u5e02)\uff0ctemperature(\u6e29\u5ea6\u5982 25-32\u00b0C)\uff0cdescription(\u5929\u6c14\u63cf\u8ff0)\uff0cicon(\u56fe\u6807\u5982 \u2600\ufe0f)\uff0chumidity(\u6e7f\u5ea6)\uff0cwind(\u98ce\u5411\u98ce\u529b)\uff0cvisibility(\u80fd\u89c1\u5ea6)\uff0ctips(\u5efa\u8bae)\u3002\u53ea\u8fd4\u56deJSON\u3002"},
                                    {"role": "user", "content": last_user_msg},
                                ],
                                max_tokens=300,
                                temperature=0.7,
                            )
                            ai_reply = response.choices[0].message.content.strip()
                        except Exception:
                            pass

                if ai_reply:
                    try:
                        parsed = json.loads(ai_reply)
                        if isinstance(parsed, dict) and parsed.get("type") == "weather":
                            return ai_reply
                    except Exception:
                        pass

                weather_data = {
                    "type": "weather",
                    "city": city,
                    "temperature": "22-30\u00b0C",
                    "description": "\u6674\u6717\u8f6c\u591a\u4e91",
                    "icon": "\u26c5",
                    "humidity": "45%-65%",
                    "wind": "\u4e1c\u5317\u98ce 2-3\u7ea7",
                    "visibility": "10km",
                    "tips": "\u9002\u5408\u51fa\u884c\uff0c\u5efa\u8bae\u968f\u8eab\u643a\u5e26\u9632\u6652\u7528\u54c1",
                }
                return json.dumps(weather_data)

            if employee.get("model_engine_id"):
                engine = ModelEngineRepository.get_engine_by_id(employee["model_engine_id"])
                if engine and engine.get("api_key") and engine.get("base_url"):
                    try:
                        from openai import OpenAI
                        client = OpenAI(api_key=engine["api_key"], base_url=engine["base_url"])

                        system_prompt = f"\u4f60\u662f{employee['name']}\uff0c\u4e00\u4e2a\u667a\u80fdAI\u52a9\u624b\u3002"
                        if skill_names:
                            system_prompt += f"\u4f60\u7684\u6280\u80fd\u5305\u62ec\uff1a{', '.join(skill_names)}\u3002"
                        for skill in skills:
                            if skill.get("prompt"):
                                system_prompt += f"\n{skill['prompt']}"

                        chat_messages = [{"role": "system", "content": system_prompt}]
                        for msg in messages[-6:]:
                            role = "user" if msg.get("sender_type") == 1 else "assistant"
                            chat_messages.append({"role": role, "content": msg["content"]})

                        response = client.chat.completions.create(
                            model=engine["model_name"],
                            messages=chat_messages,
                            max_tokens=500,
                            temperature=0.7,
                        )
                        reply = response.choices[0].message.content.strip()
                        if reply:
                            return reply
                    except Exception:
                        pass

            templates = [
                f"\u60a8\u597d\uff01\u6211\u662f{employee['name']}\uff0c\u5df2\u6536\u5230\u60a8\u7684\u6d88\u606f\u3002",
                f"\u6536\u5230\u60a8\u7684\u54a8\u8be2\uff0c\u6211\u6765\u4e3a\u60a8\u5206\u6790\u5904\u7406\u3002",
                f"\u597d\u7684\uff0c\u6211\u6b63\u5728\u5206\u6790\u60a8\u7684\u95ee\u9898\uff0c\u8bf7\u7a0d\u5019...",
                f"\u611f\u8c22\u60a8\u7684\u63d0\u95ee\uff01\u5df2\u8bb0\u5f55\u95ee\u9898\uff0c\u6b63\u5728\u67e5\u8be2\u76f8\u5173\u4fe1\u606f\u3002",
            ]
            return random.choice(templates)

        except Exception as e:
            print(f"\u751f\u6210\u6570\u5b57\u5458\u5de5\u56de\u590d\u5931\u8d25: {e}")
            return None
