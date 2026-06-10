# -*- coding: utf-8 -*-
from app.models.db import get_connection

# 检查并修复users表结构
def fix_users_table():
    with get_connection() as conn:
        # 检查users表的列
        cursor = conn.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in cursor.fetchall()]
        print("当前users表列:", columns)
        
        # 如果没有role_id列，添加它
        if 'role_id' not in columns:
            print("正在添加role_id列...")
            conn.execute("ALTER TABLE users ADD COLUMN role_id INTEGER DEFAULT 2")
            print("已添加role_id列")
        else:
            print("role_id列已存在")

if __name__ == "__main__":
    fix_users_table()