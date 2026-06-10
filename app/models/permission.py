import sqlite3
from app.models.db import get_connection


class PermissionRepository:
    @staticmethod
    def grant_permission(role_id: int, func_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO role_permissions (role_id, func_id) VALUES (?, ?)",
                    (role_id, func_id)
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def revoke_permission(role_id: int, func_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute(
                    "DELETE FROM role_permissions WHERE role_id = ? AND func_id = ?",
                    (role_id, func_id)
                )
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def get_permissions_by_role(role_id: int) -> list:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT func_id FROM role_permissions WHERE role_id = ?",
                (role_id,)
            ).fetchall()
        
        return [row['func_id'] for row in rows]

    @staticmethod
    def set_permissions(role_id: int, func_ids: list) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM role_permissions WHERE role_id = ?", (role_id,))
                
                for func_id in func_ids:
                    conn.execute(
                        "INSERT INTO role_permissions (role_id, func_id) VALUES (?, ?)",
                        (role_id, func_id)
                    )
                
                return True
        except Exception:
            return False

    @staticmethod
    def get_role_permission_details(role_id: int) -> list:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT f.id, f.name, f.code, f.parent_id, f.url, f.icon
                FROM functions f
                JOIN role_permissions rp ON f.id = rp.func_id
                WHERE rp.role_id = ?
                ORDER BY f.sort_order, f.id
                """,
                (role_id,)
            ).fetchall()
        
        return [dict(row) for row in rows]

    @staticmethod
    def get_all_permissions() -> list:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT rp.role_id, rp.func_id, r.name as role_name, f.name as func_name
                FROM role_permissions rp
                JOIN roles r ON rp.role_id = r.id
                JOIN functions f ON rp.func_id = f.id
                ORDER BY r.id, f.sort_order
                """
            ).fetchall()
        
        return [dict(row) for row in rows]