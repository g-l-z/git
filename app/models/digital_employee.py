# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection


class DigitalEmployeeRepository:
    """数字员工数据模型"""

    @staticmethod
    def init_table():
        """初始化数字员工表"""
        try:
            with get_connection() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS skills (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        description TEXT DEFAULT '',
                        prompt TEXT DEFAULT '',
                        context_length INTEGER DEFAULT 4096,
                        token_limit INTEGER DEFAULT 2048,
                        data_table TEXT DEFAULT '',
                        status INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS digital_employees (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE,
                        avatar TEXT DEFAULT '',
                        model_engine_id INTEGER NOT NULL,
                        description TEXT DEFAULT '',
                        welcome_message TEXT DEFAULT '',
                        status INTEGER DEFAULT 1,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (model_engine_id) REFERENCES model_engines(id)
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS employee_skill_bindings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        employee_id INTEGER NOT NULL,
                        skill_id INTEGER NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (employee_id) REFERENCES digital_employees(id),
                        FOREIGN KEY (skill_id) REFERENCES skills(id),
                        UNIQUE(employee_id, skill_id)
                    )
                """)
                return True
        except sqlite3.Error as e:
            print(f"初始化数字员工表失败: {e}")
            return False

    # 员工管理
    @staticmethod
    def create_employee(name, model_engine_id, description="", welcome_message="", skill_ids=None):
        """创建数字员工"""
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO digital_employees (name, model_engine_id, description, welcome_message) VALUES (?, ?, ?, ?)",
                    (name, model_engine_id, description, welcome_message),
                )
                employee_id = cursor.lastrowid
                if skill_ids and isinstance(skill_ids, list):
                    for skill_id in skill_ids:
                        try:
                            conn.execute("INSERT INTO employee_skill_bindings (employee_id, skill_id) VALUES (?, ?)", (employee_id, skill_id))
                        except sqlite3.IntegrityError:
                            pass
                return employee_id
        except sqlite3.IntegrityError:
            return None

    @staticmethod
    def get_all_employees():
        """获取所有数字员工"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT e.*, m.name as model_name
                    FROM digital_employees e
                    LEFT JOIN model_engines m ON e.model_engine_id = m.id
                    ORDER BY e.created_at DESC
                """).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取数字员工失败: {e}")
            return []

    @staticmethod
    def get_employee_by_id(employee_id):
        """根据ID获取数字员工"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("""
                    SELECT e.*, m.name as model_name
                    FROM digital_employees e
                    LEFT JOIN model_engines m ON e.model_engine_id = m.id
                    WHERE e.id = ?
                """, (employee_id,)).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"获取数字员工失败: {e}")
            return None

    @staticmethod
    def update_employee(employee_id, name=None, model_engine_id=None, description=None, welcome_message=None, status=None, skill_ids=None):
        """更新数字员工"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                if name is not None:
                    updates.append("name = ?")
                    params.append(name)
                if model_engine_id is not None:
                    updates.append("model_engine_id = ?")
                    params.append(model_engine_id)
                if description is not None:
                    updates.append("description = ?")
                    params.append(description)
                if welcome_message is not None:
                    updates.append("welcome_message = ?")
                    params.append(welcome_message)
                if status is not None:
                    updates.append("status = ?")
                    params.append(status)
                if updates:
                    params.append(employee_id)
                    updates.append("updated_at = CURRENT_TIMESTAMP")
                    conn.execute(f"UPDATE digital_employees SET {', '.join(updates)} WHERE id = ?", params)
                if skill_ids is not None:
                    conn.execute("DELETE FROM employee_skill_bindings WHERE employee_id = ?", (employee_id,))
                    for skill_id in skill_ids:
                        try:
                            conn.execute("INSERT INTO employee_skill_bindings (employee_id, skill_id) VALUES (?, ?)", (employee_id, skill_id))
                        except sqlite3.IntegrityError:
                            pass
                return True
        except sqlite3.Error as e:
            print(f"更新数字员工失败: {e}")
            return False

    @staticmethod
    def delete_employee(employee_id):
        """删除数字员工"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM employee_skill_bindings WHERE employee_id = ?", (employee_id,))
                conn.execute("DELETE FROM digital_employees WHERE id = ?", (employee_id,))
                return True
        except sqlite3.Error as e:
            print(f"删除数字员工失败: {e}")
            return False

    # 技能管理
    @staticmethod
    def create_skill(name, description="", prompt="", context_length=4096, token_limit=2048, data_table=""):
        """创建技能"""
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO skills (name, description, prompt, context_length, token_limit, data_table) VALUES (?, ?, ?, ?, ?, ?)",
                    (name, description, prompt, context_length, token_limit, data_table),
                )
                return conn.execute("SELECT id FROM skills WHERE name = ?", (name,)).fetchone()[0]
        except sqlite3.IntegrityError:
            return None

    @staticmethod
    def get_all_skills():
        """获取所有技能"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("SELECT * FROM skills ORDER BY created_at DESC").fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取技能失败: {e}")
            return []

    @staticmethod
    def get_skill_by_id(skill_id):
        """根据ID获取技能"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM skills WHERE id = ?", (skill_id,)).fetchone()
                return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"获取技能失败: {e}")
            return None

    @staticmethod
    def update_skill(skill_id, name=None, description=None, prompt=None, context_length=None, token_limit=None, data_table=None, status=None):
        """更新技能"""
        try:
            with get_connection() as conn:
                updates = []
                params = []
                for k, v in [("name", name), ("description", description), ("prompt", prompt), ("context_length", context_length), ("token_limit", token_limit), ("data_table", data_table), ("status", status)]:
                    if v is not None:
                        updates.append(f"{k} = ?")
                        params.append(v)
                if updates:
                    params.append(skill_id)
                    conn.execute(f"UPDATE skills SET {', '.join(updates)} WHERE id = ?", params)
                    return True
                return False
        except sqlite3.Error as e:
            print(f"更新技能失败: {e}")
            return False

    @staticmethod
    def delete_skill(skill_id):
        """删除技能（同时解除所有员工的绑定）"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM employee_skill_bindings WHERE skill_id = ?", (skill_id,))
                conn.execute("DELETE FROM skills WHERE id = ?", (skill_id,))
                return True
        except sqlite3.Error as e:
            print(f"删除技能失败: {e}")
            return False

    # 员工技能绑定管理
    @staticmethod
    def get_employee_skills(employee_id):
        """获取员工绑定的技能"""
        try:
            with get_connection() as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT s.* FROM skills s
                    INNER JOIN employee_skill_bindings b ON s.id = b.skill_id
                    WHERE b.employee_id = ? AND s.status = 1
                    ORDER BY b.created_at DESC
                """, (employee_id,)).fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"获取员工技能失败: {e}")
            return []

    @staticmethod
    def get_employee_skill_ids(employee_id):
        """获取员工绑定的技能ID列表"""
        try:
            with get_connection() as conn:
                rows = conn.execute("SELECT skill_id FROM employee_skill_bindings WHERE employee_id = ?", (employee_id,)).fetchall()
                return [row[0] for row in rows]
        except sqlite3.Error as e:
            print(f"获取员工技能ID失败: {e}")
            return []

    @staticmethod
    def bind_skill_to_employee(employee_id, skill_id):
        """绑定技能到员工"""
        try:
            with get_connection() as conn:
                conn.execute("INSERT INTO employee_skill_bindings (employee_id, skill_id) VALUES (?, ?)", (employee_id, skill_id))
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def unbind_skill_from_employee(employee_id, skill_id):
        """解除员工的技能绑定"""
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM employee_skill_bindings WHERE employee_id = ? AND skill_id = ?", (employee_id, skill_id))
                return True
        except sqlite3.Error as e:
            print(f"解除技能绑定失败: {e}")
            return False
