import sqlite3
import os

# 确保 database 目录存在
os.makedirs('database', exist_ok=True)

conn = sqlite3.connect('database/app.db')
cursor = conn.cursor()

# 检查所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("数据库中的表:", tables)

# 如果model_engines表不存在，创建它
if not any(table[0] == 'model_engines' for table in tables):
    print("创建 model_engines 表...")
    cursor.execute("""
        CREATE TABLE model_engines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            code TEXT NOT NULL UNIQUE,
            api_key TEXT NOT NULL,
            base_url TEXT NOT NULL,
            model_name TEXT NOT NULL,
            description TEXT DEFAULT '',
            is_default INTEGER DEFAULT 0,
            token_limit INTEGER DEFAULT 1000000,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    print("表已创建")

# 检查是否已有数据
cursor.execute("SELECT COUNT(*) FROM model_engines")
count = cursor.fetchone()[0]

# 更新为正确的 DeepSeek V3 配置
cursor.execute("""
    INSERT OR REPLACE INTO model_engines (id, name, code, api_key, base_url, model_name, description, is_default, token_limit)
    VALUES (1, 'DeepSeek V3', 'deepseek-v3', 'sk-aigc-cbbc3e91219cf6f169312c44eefd7bb2ff62266f', 
            'https://aigc-api.aitoolcore.com/api/v1', 'deepseek-v3', 'DeepSeek V3 模型', 1, 1000000)
""")
conn.commit()
print('已创建/更新 DeepSeek V3 模型配置')

# 显示所有模型
cursor.execute("SELECT id, name, code, model_name, is_default FROM model_engines")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, 名称: {row[1]}, 编码: {row[2]}, 模型: {row[3]}, 默认: {'是' if row[4] == 1 else '否'}")

conn.close()
