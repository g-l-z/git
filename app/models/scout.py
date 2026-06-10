# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection


class ScoutRepository:
    """瞭望数据模型"""

    @staticmethod
    def init_table():
        """初始化瞭望源表"""
        try:
            with get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS scout_sources (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        code TEXT NOT NULL UNIQUE,
                        base_url TEXT NOT NULL,
                        page_url TEXT NOT NULL,
                        page_step INTEGER DEFAULT 10,
                        request_headers TEXT,
                        enabled INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS scout_tasks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        source_id INTEGER NOT NULL,
                        keyword TEXT NOT NULL,
                        page_count INTEGER DEFAULT 1,
                        status INTEGER DEFAULT 0,
                        result_count INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        completed_at TIMESTAMP,
                        FOREIGN KEY (source_id) REFERENCES scout_sources(id)
                    )
                """)
                return True
        except sqlite3.Error as e:
            print(f"初始化瞭望表失败: {e}")
            return False

    @staticmethod
    def get_all_sources():
        """获取所有数据源"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("SELECT * FROM scout_sources ORDER BY id ASC").fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取数据源失败: {e}")
            return []

    @staticmethod
    def get_source_by_id(source_id):
        """根据ID获取数据源"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM scout_sources WHERE id = ?", (source_id,)).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"获取数据源失败: {e}")
            return None

    @staticmethod
    def create_source(name, code, base_url, page_url, page_step=10, request_headers=None):
        """创建数据源"""
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO scout_sources (name, code, base_url, page_url, page_step, request_headers) VALUES (?, ?, ?, ?, ?, ?)",
                    (name, code, base_url, page_url, page_step, request_headers),
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def update_source(source_id, name=None, base_url=None, page_url=None, page_step=None, enabled=None):
        """更新数据源"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                for k, v in [("name", name), ("base_url", base_url), ("page_url", page_url), ("page_step", page_step), ("enabled", enabled)]:
                    if v is not None:
                        updates.append(f"{k} = ?")
                        params.append(v)
                if updates:
                    params.append(source_id)
                    conn.execute(f"UPDATE scout_sources SET {', '.join(updates)} WHERE id = ?", params)
                return True
        except sqlite3.Error as e:
            print(f"更新数据源失败: {e}")
            return False

    @staticmethod
    def delete_source(source_id):
        """删除数据源"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM scout_sources WHERE id = ?", (source_id,))
                return True
        except sqlite3.Error as e:
            print(f"删除数据源失败: {e}")
            return False

    @staticmethod
    def create_task(source_id, keyword, page_count=1):
        """创建采集任务"""
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO scout_tasks (source_id, keyword, page_count) VALUES (?, ?, ?)",
                    (source_id, keyword, page_count),
                )
                return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"创建采集任务失败: {e}")
            return None

    @staticmethod
    def get_tasks(page=1, page_size=20):
        """获取任务列表"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                offset = (page - 1) * page_size
                rows = conn.execute(
                    "SELECT t.*, s.name as source_name FROM scout_tasks t LEFT JOIN scout_sources s ON t.source_id = s.id ORDER BY t.created_at DESC LIMIT ? OFFSET ?",
                    (page_size, offset),
                ).fetchall()
                total = conn.execute("SELECT COUNT(*) FROM scout_tasks").fetchone()[0]
                return {"data": [dict(row) for row in rows], "total": total, "page": page, "page_size": page_size}
        except sqlite3.Error as e:
            print(f"获取任务列表失败: {e}")
            return {"data": [], "total": 0, "page": page, "page_size": page_size}

    @staticmethod
    def update_task(task_id, status=None, result_count=None):
        """更新任务状态"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                if status is not None:
                    updates.append("status = ?")
                    params.append(status)
                if result_count is not None:
                    updates.append("result_count = ?")
                    params.append(result_count)
                if status == 1:
                    updates.append("completed_at = CURRENT_TIMESTAMP")
                if updates:
                    params.append(task_id)
                    conn.execute(f"UPDATE scout_tasks SET {', '.join(updates)} WHERE id = ?", params)
                return True
        except sqlite3.Error as e:
            print(f"更新任务状态失败: {e}")
            return False
