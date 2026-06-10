# -*- coding: utf-8 -*-
import sqlite3
from app.models.db import get_connection


class RoleRepository:
    @staticmethod
    def create_role(name: str, code: str, description: str = "", is_system: int = 0) -> bool:
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO roles (name, code, description, is_system) VALUES (?, ?, ?, ?)",
                    (name, code, description, is_system),
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def get_all_roles() -> list:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM roles ORDER BY id").fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get_role_by_id(role_id: int):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM roles WHERE id = ?", (role_id,)).fetchone()
        return dict(row) if row else None

    @staticmethod
    def get_role_by_code(code: str):
        with get_connection() as conn:
            row = conn.execute("SELECT * FROM roles WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None

    @staticmethod
    def update_role(role_id: int, name: str = None, code: str = None, description: str = None) -> bool:
        updates = []
        params = []
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if code is not None:
            updates.append("code = ?")
            params.append(code)
        if description is not None:
            updates.append("description = ?")
            params.append(description)
        if not updates:
            return False
        updates.append("updated_at = datetime('now')")
        params.append(role_id)
        try:
            with get_connection() as conn:
                conn.execute(f"UPDATE roles SET {', '.join(updates)} WHERE id = ? AND is_system = 0", params)
                return conn.total_changes > 0
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def delete_role(role_id: int) -> bool:
        try:
            with get_connection() as conn:
                row = conn.execute("SELECT is_system FROM roles WHERE id = ?", (role_id,)).fetchone()
                if row and row["is_system"] == 1:
                    return False
                conn.execute("DELETE FROM role_permissions WHERE role_id = ?", (role_id,))
                conn.execute("DELETE FROM user_roles WHERE role_id = ?", (role_id,))
                conn.execute("DELETE FROM roles WHERE id = ?", (role_id,))
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def init_default_roles():
        if not RoleRepository.get_role_by_code("admin"):
            RoleRepository.create_role("超级管理员", "admin", "系统超级管理员", 1)
        if not RoleRepository.get_role_by_code("user"):
            RoleRepository.create_role("普通用户", "user", "普通系统用户", 0)
