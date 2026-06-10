import sqlite3
from app.models.db import get_connection


class ModelEngineRepository:
    @staticmethod
    def init_table():
        with get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS model_engines (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    code TEXT NOT NULL UNIQUE,
                    api_key TEXT NOT NULL,
                    base_url TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    description TEXT,
                    is_default INTEGER DEFAULT 0,
                    token_used INTEGER DEFAULT 0,
                    token_limit INTEGER DEFAULT 1000000,
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

    @staticmethod
    def create_engine(name: str, code: str, api_key: str, base_url: str, model_name: str, description: str = "", is_default: int = 0, token_limit: int = 1000000) -> bool:
        try:
            with get_connection() as conn:
                if is_default == 1:
                    conn.execute("UPDATE model_engines SET is_default = 0")
                
                conn.execute(
                    "INSERT INTO model_engines (name, code, api_key, base_url, model_name, description, is_default, token_limit) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (name, code, api_key, base_url, model_name, description, is_default, token_limit)
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def get_all_engines(page: int = 1, page_size: int = 6) -> dict:
        offset = (page - 1) * page_size
        
        with get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM model_engines").fetchone()[0]
            rows = conn.execute(
                "SELECT * FROM model_engines ORDER BY is_default DESC, created_at DESC LIMIT ? OFFSET ?",
                (page_size, offset)
            ).fetchall()
        
        return {
            'data': [dict(row) for row in rows],
            'total': total,
            'page': page,
            'page_size': page_size
        }

    @staticmethod
    def get_engine_by_id(engine_id: int):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM model_engines WHERE id = ?",
                (engine_id,)
            ).fetchone()
        
        return dict(row) if row else None

    @staticmethod
    def get_engine_by_code(code: str):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM model_engines WHERE code = ?",
                (code,)
            ).fetchone()
        
        return dict(row) if row else None

    @staticmethod
    def get_default_engine():
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM model_engines WHERE is_default = 1 AND is_active = 1"
            ).fetchone()
        
        return dict(row) if row else None

    @staticmethod
    def update_engine(engine_id: int, **kwargs) -> bool:
        updates = []
        params = []
        
        if 'name' in kwargs:
            updates.append("name = ?")
            params.append(kwargs['name'])
        if 'code' in kwargs:
            updates.append("code = ?")
            params.append(kwargs['code'])
        if 'api_key' in kwargs:
            updates.append("api_key = ?")
            params.append(kwargs['api_key'])
        if 'base_url' in kwargs:
            updates.append("base_url = ?")
            params.append(kwargs['base_url'])
        if 'model_name' in kwargs:
            updates.append("model_name = ?")
            params.append(kwargs['model_name'])
        if 'description' in kwargs:
            updates.append("description = ?")
            params.append(kwargs['description'])
        if 'is_default' in kwargs:
            updates.append("is_default = ?")
            params.append(kwargs['is_default'])
        if 'token_limit' in kwargs:
            updates.append("token_limit = ?")
            params.append(kwargs['token_limit'])
        if 'is_active' in kwargs:
            updates.append("is_active = ?")
            params.append(kwargs['is_active'])
        
        if not updates:
            return False
        
        updates.append("updated_at = datetime('now')")
        params.append(engine_id)
        
        try:
            with get_connection() as conn:
                if 'is_default' in kwargs and kwargs['is_default'] == 1:
                    conn.execute("UPDATE model_engines SET is_default = 0")
                
                conn.execute(
                    f"UPDATE model_engines SET {', '.join(updates)} WHERE id = ?",
                    params
                )
                return conn.total_changes > 0
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def delete_engine(engine_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM model_engines WHERE id = ?", (engine_id,))
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def add_token_usage(engine_id: int, tokens: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE model_engines SET token_used = token_used + ? WHERE id = ?",
                    (tokens, engine_id)
                )
                return conn.total_changes > 0
        except Exception:
            return False
