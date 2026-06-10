# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection

class ConversationRepository:
    \"\"\"会话管理数据模型\"\"\"

    @staticmethod
    def init_table():
        \"\"\"初始化会话表\"\"\"
        try:
            with get_connection() as conn:
                conn.execute(\"\"\"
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
                \"\"\")
                conn.execute(\"\"\"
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
                \"\"\")
                conn.execute(\"\"\"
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
                \"\"\")
                return True
        except sqlite3.Error as e:
            print(f\"初始化会话表失败: {e}\")
            return False
