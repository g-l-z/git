# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect('app.db')
cursor = conn.cursor()

# 查询所有表
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

print('数据库中的表:')
for table in tables:
    print(f'  - {table[0]}')

# 如果有功能相关的表，查询数据
for table in tables:
    table_name = table[0]
    if 'func' in table_name.lower() or 'menu' in table_name.lower():
        print(f'\n{table_name} 表结构:')
        cursor.execute(f'PRAGMA table_info({table_name})')
        columns = cursor.fetchall()
        print(f'{"序号":<4} {"名称":<20} {"类型":<15} {"是否主键":<8}')
        print('-' * 60)
        for col in columns:
            print(f'{col[0]:<4} {col[1]:<20} {col[2]:<15} {("是" if col[5]==1 else "否"):<8}')
        
        cursor.execute(f'SELECT * FROM {table_name} LIMIT 10')
        rows = cursor.fetchall()
        if rows:
            print(f'\n{table_name} 表数据:')
            col_names = [col[1] for col in cursor.description]
            print('-' * 80)
            print(' '.join(f'{name:<12}' for name in col_names))
            print('-' * 80)
            for row in rows:
                print(' '.join(f'{str(val)[:12]:<12}' for val in row))

conn.close()