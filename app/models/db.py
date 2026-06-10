# -*- coding: utf-8 -*-
"""Database connection and schema bootstrap helpers."""
import json
import os
import re
import sqlite3


def _project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))


DB_PATH = os.path.join(_project_root(), "database", "app.db")
DB_CONFIG_PATH = os.path.join(_project_root(), "database", "db_config.json")

DEFAULT_DB_CONFIG = {
    "type": "sqlite",
    "sqlite_path": DB_PATH,
    "mysql_host": "127.0.0.1",
    "mysql_port": 3306,
    "mysql_user": "root",
    "mysql_password": "",
    "mysql_database": "xhagentos",
    "mysql_charset": "utf8mb4",
}


def get_db_config():
    os.makedirs(os.path.dirname(DB_CONFIG_PATH), exist_ok=True)
    if not os.path.exists(DB_CONFIG_PATH):
        return save_db_config(DEFAULT_DB_CONFIG)
    try:
        with open(DB_CONFIG_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        config = dict(DEFAULT_DB_CONFIG)
        config.update(data)
        return config
    except Exception:
        return dict(DEFAULT_DB_CONFIG)


def save_db_config(config):
    safe_config = dict(DEFAULT_DB_CONFIG)
    safe_config.update(config or {})
    safe_config["type"] = "mysql" if safe_config.get("type") == "mysql" else "sqlite"
    try:
        safe_config["mysql_port"] = int(safe_config.get("mysql_port") or 3306)
    except (TypeError, ValueError):
        safe_config["mysql_port"] = 3306
    os.makedirs(os.path.dirname(DB_CONFIG_PATH), exist_ok=True)
    with open(DB_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(safe_config, f, ensure_ascii=False, indent=2)
    return safe_config


def get_db_status():
    config = get_db_config()
    if config.get("type") != "mysql":
        return {"type": "sqlite", "active": True, "message": "当前使用 SQLite 本地数据库"}
    try:
        import pymysql  # noqa: F401
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return {"type": "mysql", "active": True, "message": "当前使用 MySQL 数据库"}
    except Exception as exc:
        return {"type": "sqlite", "active": False, "message": f"MySQL 不可用，已回退 SQLite：{exc}"}


class MySQLRow:
    def __init__(self, columns, values):
        self._data = dict(zip(columns, values))
        self._values = list(values)

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return self._data[key]

    def __iter__(self):
        return iter(self._data.items())

    def keys(self):
        return self._data.keys()


class MySQLCursorAdapter:
    def __init__(self, cursor):
        self.cursor = cursor
        self.description = None
        self.lastrowid = None

    def _translate(self, sql):
        sql = re.sub(r"INTEGER\s+PRIMARY\s+KEY\s+AUTOINCREMENT", "INT AUTO_INCREMENT PRIMARY KEY", sql, flags=re.I)
        sql = sql.replace("datetime('now')", "NOW()")
        sql = sql.replace("?", "%s")
        return sql

    def execute(self, sql, params=None):
        self.cursor.execute(self._translate(sql), params or ())
        self.description = self.cursor.description
        self.lastrowid = getattr(self.cursor, "lastrowid", None)
        return self

    def executemany(self, sql, params):
        result = self.cursor.executemany(self._translate(sql), params)
        self.description = self.cursor.description
        self.lastrowid = getattr(self.cursor, "lastrowid", None)
        return result

    def _wrap(self, row):
        if row is None:
            return None
        columns = [desc[0] for desc in self.description or []]
        return MySQLRow(columns, row)

    def fetchone(self):
        return self._wrap(self.cursor.fetchone())

    def fetchall(self):
        return [self._wrap(row) for row in self.cursor.fetchall()]


class MySQLConnectionAdapter:
    row_factory = None

    def __init__(self, conn):
        self.conn = conn
        self.total_changes = 0

    def execute(self, sql, params=None):
        cursor = MySQLCursorAdapter(self.conn.cursor())
        cursor.execute(sql, params)
        self.total_changes = getattr(cursor.cursor, "rowcount", 0)
        return cursor

    def executemany(self, sql, params):
        cursor = MySQLCursorAdapter(self.conn.cursor())
        result = cursor.executemany(sql, params)
        self.total_changes = getattr(cursor.cursor, "rowcount", 0)
        return result

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()
        self.conn.close()


def get_connection():
    config = get_db_config()
    if config.get("type") == "mysql":
        try:
            import pymysql
            conn = pymysql.connect(
                host=config.get("mysql_host") or "127.0.0.1",
                port=int(config.get("mysql_port") or 3306),
                user=config.get("mysql_user") or "root",
                password=config.get("mysql_password") or "",
                database=config.get("mysql_database") or "xhagentos",
                charset=config.get("mysql_charset") or "utf8mb4",
                autocommit=False,
            )
            return MySQLConnectionAdapter(conn)
        except Exception:
            pass

    db_path = config.get("sqlite_path") or DB_PATH
    if not os.path.isabs(db_path):
        db_path = os.path.join(_project_root(), db_path)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role_id INTEGER DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
)
            """
        )
        conn.execute(
            """
CREATE TABLE IF NOT EXISTS functions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    parent_id INTEGER DEFAULT 0,
    url TEXT,
    icon TEXT,
    sort_order INTEGER DEFAULT 0,
    is_active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)
            """
        )
        conn.execute(
            """
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    code TEXT NOT NULL UNIQUE,
    description TEXT,
    is_system INTEGER DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
)
            """
        )
        conn.execute(
            """
CREATE TABLE IF NOT EXISTS role_permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id INTEGER NOT NULL,
    func_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(role_id, func_id)
)
            """
        )
        conn.execute(
            """
CREATE TABLE IF NOT EXISTS user_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    role_id INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(user_id, role_id)
)
            """
        )

