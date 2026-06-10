import sqlite3
from app.models.db import get_connection


class FunctionRepository:
    @staticmethod
    def create_function(name: str, code: str, parent_id: int = 0, url: str = "", 
                       icon: str = "", sort_order: int = 0, is_active: int = 1) -> bool:
        try:
            with get_connection() as conn:
                conn.execute(
                    "INSERT INTO functions (name, code, parent_id, url, icon, sort_order, is_active) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (name, code, parent_id, url, icon, sort_order, is_active)
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def get_all_functions() -> list:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM functions ORDER BY sort_order, id"
            ).fetchall()
        
        return [dict(row) for row in rows]

    @staticmethod
    def get_function_by_id(func_id: int):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM functions WHERE id = ?",
                (func_id,)
            ).fetchone()
        
        return dict(row) if row else None

    @staticmethod
    def get_function_by_code(code: str):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM functions WHERE code = ?",
                (code,)
            ).fetchone()
        
        return dict(row) if row else None

    @staticmethod
    def get_functions_by_parent(parent_id: int = 0) -> list:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM functions WHERE parent_id = ? ORDER BY sort_order, id",
                (parent_id,)
            ).fetchall()
        
        return [dict(row) for row in rows]

    @staticmethod
    def update_function(func_id: int, name: str = None, code: str = None, parent_id: int = None,
                       url: str = None, icon: str = None, sort_order: int = None, is_active: int = None) -> bool:
        updates = []
        params = []
        
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if code is not None:
            updates.append("code = ?")
            params.append(code)
        if parent_id is not None:
            updates.append("parent_id = ?")
            params.append(parent_id)
        if url is not None:
            updates.append("url = ?")
            params.append(url)
        if icon is not None:
            updates.append("icon = ?")
            params.append(icon)
        if sort_order is not None:
            updates.append("sort_order = ?")
            params.append(sort_order)
        if is_active is not None:
            updates.append("is_active = ?")
            params.append(is_active)
        
        if not updates:
            return False
        
        updates.append("updated_at = datetime('now')")
        params.append(func_id)
        
        try:
            with get_connection() as conn:
                conn.execute(
                    f"UPDATE functions SET {', '.join(updates)} WHERE id = ?",
                    params
                )
                return conn.total_changes > 0
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def delete_function(func_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM role_permissions WHERE func_id = ?", (func_id,))
                conn.execute("DELETE FROM functions WHERE id = ?", (func_id,))
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def get_function_tree() -> list:
        all_funcs = FunctionRepository.get_all_functions()
        func_map = {func['id']: func for func in all_funcs}
        tree = []
        
        for func in all_funcs:
            if func['parent_id'] == 0:
                func['children'] = []
                tree.append(func)
            else:
                parent = func_map.get(func['parent_id'])
                if parent:
                    if 'children' not in parent:
                        parent['children'] = []
                    parent['children'].append(func)
        
        return tree