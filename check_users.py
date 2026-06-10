# -*- coding: utf-8 -*-
import sqlite3

# 使用正确的数据库路径
conn = sqlite3.connect('database/app.db')
conn.row_factory = sqlite3.Row

# 检查users表
cursor = conn.execute("SELECT * FROM users")
rows = cursor.fetchall()

print('users表数据:')
if rows:
    for row in rows:
        print(f"ID: {row['id']}, 用户名: {row['username']}")
else:
    print('users表为空')

# 检查roles表
cursor = conn.execute("SELECT * FROM roles")
rows = cursor.fetchall()

print('\nroles表数据:')
if rows:
    for row in rows:
        print(f"ID: {row['id']}, 角色名: {row['name']}, 角色代码: {row['code']}")
else:
    print('roles表为空')

conn.close()