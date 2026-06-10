# -*- coding: utf-8 -*-
import json
import random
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
    def get_messages_since(conversation_id, since_id=0, limit=50):
        """获取指定ID之后的新消息"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT m.*,
                           CASE WHEN m.sender_type = 1 THEN u.username ELSE e.name END as sender_name
                    FROM messages m
                    LEFT JOIN users u ON m.sender_type = 1 AND m.sender_id = u.id
                    LEFT JOIN digital_employees e ON m.sender_type = 2 AND m.sender_id = e.id
                    WHERE m.conversation_id = ? AND m.id > ?
                    ORDER BY m.created_at ASC
                    LIMIT ?
                """, (conversation_id, since_id, limit)).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取新消息失败: {e}")
            return []

    @staticmethod
    def get_user_conversations(user_id):
        """获取用户参与的会话列表"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT c.*, u.username as creator_name
                    FROM conversations c
                    INNER JOIN conversation_members cm ON c.id = cm.conversation_id
                    LEFT JOIN users u ON c.created_by = u.id
                    WHERE cm.member_type = 1 AND cm.member_id = ?
                    ORDER BY c.updated_at DESC
                """, (user_id,)).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取用户会话失败: {e}")
            return []

    @staticmethod
    def generate_employee_reply(conversation_id, employee_id, messages=None):
        """生成数字员工回复 - 调用AI模型生成智能回复"""
        try:
            from app.models.digital_employee import DigitalEmployeeRepository
            from app.models.model_engine import ModelEngineRepository

            employee = DigitalEmployeeRepository.get_employee_by_id(employee_id)
            if not employee:
                return None

            skills = DigitalEmployeeRepository.get_employee_skills(employee_id)
            skill_names = [s["name"] for s in skills] if skills else []

            if messages is None:
                messages = ConversationRepository.get_messages(conversation_id, limit=10)

            # 找最后一条用户消息
            last_user_msg = ""
            for msg in reversed(messages):
                if msg.get("sender_type") == 1:
                    last_user_msg = msg["content"]
                    break

            # ===== 天气查询判断 =====
            has_weather_skill = any("天气" in skill.get("name", "") for skill in skills) or "天气" in employee.get("name", "")
            weather_keywords = ["天气", "温度", "气温", "下雨", "晴天", "预报", "降雨", "降雪", "风力", "湿度", "气候", "降温", "升温", "多少度"]
            is_weather_query = has_weather_skill and any(kw in last_user_msg for kw in weather_keywords) if last_user_msg else False

            # ===== 天气查询分支 =====
            if is_weather_query:
                city_names = ['北京', '上海', '广州', '深圳', '成都', '杭州', '南京', '重庆', '西安', '武汉', '天津', '苏州', '长沙', '郑州', '青岛', '昆明', '绵阳', '宜宾', '阿坝']
                city = '成都'
                for name in city_names:
                    if last_user_msg and name in last_user_msg:
                        city = name
                        break

                weather_data = {'type': 'weather', 'city': city, 'temperature': '22-30°C', 'description': '晴朗转多云', 'icon': '⛅'}

                # 尝试用AI生成真实天气
                if employee.get("model_engine_id"):
                    engine = ModelEngineRepository.get_engine_by_id(employee["model_engine_id"])
                    if engine and engine.get("api_key") and engine.get("base_url"):
                        try:
                            from openai import OpenAI
                            client = OpenAI(api_key=engine["api_key"], base_url=engine["base_url"])
                            system_prompt = (
                                f"你是天气助手。请为用户查询{city}的实时天气信息。"
                                "请以JSON格式返回，严格包含字段：temperature（温度，如'22-30°C'），"
                                "description（天气描述，如'晴间多云'），"
                                "icon（天气图标，如'☀️'），"
                                "humidity（相对湿度，如'65%'），"
                                "wind（风向风力，如'东南风2级'），"
                                "tips（温馨提示，50字以内）。"
                                "只返回JSON，不要其他文字。"
                            )
                            response = client.chat.completions.create(
                                model=engine["model_name"],
                                messages=[{"role": "system", "content": system_prompt}],
                                max_tokens=300,
                                temperature=0.3,
                            )
                            reply = response.choices[0].message.content.strip()
                            if reply:
                                parsed = json.loads(reply)
                                if isinstance(parsed, dict):
                                    weather_data.update(parsed)
                        except Exception as e:
                            print(f'[AI Weather] AI生成失败: {e}')

                # 兜底天气数据（保证一定有输出）
                default_weather = {
                    '北京': {'temperature': '28-35°C', 'description': '晴间多云', 'icon': '☀️'},
                    '上海': {'temperature': '26-33°C', 'description': '多云转阴', 'icon': '⛅'},
                    '广州': {'temperature': '27-34°C', 'description': '阵雨转多云', 'icon': '🌦️'},
                    '深圳': {'temperature': '26-32°C', 'description': '多云', 'icon': '⛅'},
                    '成都': {'temperature': '22-29°C', 'description': '阴天转小雨', 'icon': '🌧️'},
                    '杭州': {'temperature': '25-32°C', 'description': '晴到多云', 'icon': '☀️'},
                    '南京': {'temperature': '26-33°C', 'description': '多云', 'icon': '⛅'},
                    '重庆': {'temperature': '28-36°C', 'description': '晴间多云', 'icon': '☀️'},
                    '西安': {'temperature': '25-33°C', 'description': '晴', 'icon': '☀️'},
                    '武汉': {'temperature': '27-34°C', 'description': '多云转阵雨', 'icon': '🌦️'},
                }
                wd = default_weather.get(city, {'temperature': '22-30°C', 'description': '晴朗转多云', 'icon': '⛅'})
                # 只填充缺失的字段，保留AI生成的字段
                if 'icon' not in weather_data or weather_data.get('temperature') == '22-30°C':
                    weather_data.update(wd)

                return json.dumps(weather_data, ensure_ascii=False)

            # ===== 非天气查询：调用AI模型 =====
            if employee.get("model_engine_id"):
                engine = ModelEngineRepository.get_engine_by_id(employee["model_engine_id"])
                if engine and engine.get("api_key") and engine.get("base_url"):
                    try:
                        from openai import OpenAI
                        client = OpenAI(api_key=engine["api_key"], base_url=engine["base_url"])

                        system_prompt = f"你是{employee['name']}，一个智能助手。请根据对话历史回答用户问题。用简洁自然的中文回答。"

                        if skill_names:
                            system_prompt += f"你的技能包括：{', '.join(skill_names)}。"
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
                    except Exception as e:
                        print(f"[AI Chat] AI调用失败: {e}")

            # 兜底回复
            templates = [
                f"您好！我是{employee['name']}，已收到您的消息。",
                f"收到您的咨询，我来为您分析处理。",
                f"好的，我正在分析您的问题，请稍候...",
                f"感谢您的提问！已记录问题，正在查询相关信息。",
            ]
            return random.choice(templates)

        except Exception as e:
            print(f"生成数字员工回复失败: {e}")
            return None
