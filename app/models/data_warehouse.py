# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection


class DataWarehouseRepository:
    """数据仓库数据模型"""

    @staticmethod
    def init_table():
        """初始化数据仓库表"""
        try:
            with get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS data_warehouse (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        source_id INTEGER NOT NULL,
                        source_name TEXT NOT NULL,
                        title TEXT NOT NULL,
                        url TEXT NOT NULL,
                        summary TEXT,
                        author TEXT,
                        publish_time TEXT,
                        content TEXT,
                        keywords TEXT,
                        crawled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (source_id) REFERENCES scout_sources(id)
                    )
                """)
                return True
        except sqlite3.Error as e:
            print(f"初始化数据仓库表失败: {e}")
            return False

    @staticmethod
    def get_all_items(page=1, page_size=20):
        """分页获取数据仓库条目"""
        try:
            with get_connection() as conn:
                offset = (page - 1) * page_size
                cursor = conn.execute(
                    "SELECT * FROM data_warehouse ORDER BY crawled_at DESC LIMIT ? OFFSET ?",
                    (page_size, offset),
                )
                columns = [desc[0] for desc in cursor.description]
                data = [dict(zip(columns, row)) for row in cursor.fetchall()]
                total = conn.execute("SELECT COUNT(*) FROM data_warehouse").fetchone()[0]
                return {"data": data, "total": total, "page": page, "page_size": page_size}
        except sqlite3.Error as e:
            print(f"获取数据仓库条目失败: {e}")
            return {"data": [], "total": 0, "page": page, "page_size": page_size}

    @staticmethod
    def get_items_by_keyword(keyword, page=1, page_size=20):
        """根据关键词搜索数据仓库条目"""
        try:
            with get_connection() as conn:
                offset = (page - 1) * page_size
                like = f"%{keyword}%"
                cursor = conn.execute(
                    "SELECT * FROM data_warehouse WHERE title LIKE ? OR summary LIKE ? OR keywords LIKE ? ORDER BY crawled_at DESC LIMIT ? OFFSET ?",
                    (like, like, like, page_size, offset),
                )
                columns = [desc[0] for desc in cursor.description]
                data = [dict(zip(columns, row)) for row in cursor.fetchall()]
                total = conn.execute(
                    "SELECT COUNT(*) FROM data_warehouse WHERE title LIKE ? OR summary LIKE ? OR keywords LIKE ?",
                    (like, like, like),
                ).fetchone()[0]
                return {"data": data, "total": total, "page": page, "page_size": page_size}
        except sqlite3.Error as e:
            print(f"搜索数据仓库失败: {e}")
            return {"data": [], "total": 0, "page": page, "page_size": page_size}

    @staticmethod
    def get_item_by_id(item_id):
        """根据ID获取数据仓库条目"""
        try:
            with get_connection() as conn:
                cursor = conn.execute("SELECT * FROM data_warehouse WHERE id = ?", (item_id,))
                columns = [desc[0] for desc in cursor.description]
                row = cursor.fetchone()
                return dict(zip(columns, row)) if row else None
        except sqlite3.Error as e:
            print(f"获取数据仓库条目失败: {e}")
            return None

    @staticmethod
    def create_item(source_id, source_name, title, url, summary=None, author=None, publish_time=None, content=None, keywords=None):
        """创建数据仓库条目"""
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO data_warehouse (source_id, source_name, title, url, summary, author, publish_time, content, keywords) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (source_id, source_name, title, url, summary, author, publish_time, content, keywords),
                )
                return True
        except sqlite3.Error as e:
            print(f"创建数据仓库条目失败: {e}")
            return False

    @staticmethod
    def update_item(item_id, **kwargs):
        """更新数据仓库条目"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                for key, value in kwargs.items():
                    if value is not None:
                        updates.append(f"{key} = ?")
                        params.append(value)
                if updates:
                    params.append(item_id)
                    conn.execute(f"UPDATE data_warehouse SET {', '.join(updates)} WHERE id = ?", params)
                return True
        except sqlite3.Error as e:
            print(f"更新数据仓库条目失败: {e}")
            return False

    @staticmethod
    def delete_item(item_id):
        """删除数据仓库条目"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM data_warehouse WHERE id = ?", (item_id,))
                return True
        except sqlite3.Error as e:
            print(f"删除数据仓库条目失败: {e}")
            return False

    @staticmethod
    def batch_delete(item_ids):
        """批量删除数据仓库条目"""
        try:
            with get_connection() as conn:
                placeholders = ",".join("?" * len(item_ids))
                conn.execute(f"DELETE FROM data_warehouse WHERE id IN ({placeholders})", item_ids)
                return True
        except sqlite3.Error as e:
            print(f"批量删除数据仓库条目失败: {e}")
            return False

    @staticmethod
    def exists_url(url):
        """检查URL是否已存在"""
        try:
            with get_connection() as conn:
                return conn.execute("SELECT id FROM data_warehouse WHERE url = ?", (url,)).fetchone() is not None
        except sqlite3.Error as e:
            print(f"检查URL失败: {e}")
            return False
