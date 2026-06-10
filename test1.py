import hashlib
import secrets

def _hash_password(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode('utf-8'), salt, 100_000)
    return dk.hex()

class UserRepository:
    @staticmethod
    def create_user(username: str, password: str, role_id: int = 2) -> bool:
        salt = secrets.token_bytes(16)
        password_hash = _hash_password(password, salt)
        try:
            with get_connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO users (username,password_hash,salt,role_id) values (?,?,?,?)",
                    (username, password_hash, salt.hex(), role_id)
                )
                user_id = cursor.lastrowid
                conn.execute(
                    "INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)",
                    (user_id, role_id)
                )
                return True
        except sqlite3.IntegrityError:
            return False

    @staticmethod
    def get_user_by_username(username: str):
        with get_connection() as conn:
            row = conn.execute(
                "select id,username,password_hash,salt from users where username = ?",
                (username,)
            ).fetchone()
        return row

    @staticmethod
    def verify_user(username: str, password: str) -> bool:
        row = UserRepository.get_user_by_username(username)
        if not row:
            return False
        salt = bytes.fromhex(row['salt'])
        return _hash_password(password, salt) == row["password_hash"]

    @staticmethod
    def get_users(page: int = 1, page_size: int = 20, keyword: str = "") -> tuple:
        offset = (page - 1) * page_size
        params = []
        sql = "SELECT u.id, u.username, u.created_at, ur.role_id, r.name as role_name FROM users u LEFT JOIN user_roles ur ON u.id = ur.user_id LEFT JOIN roles r ON ur.role_id = r.id"
        
        if keyword:
            sql += " WHERE u.username LIKE ?"
            params.append(f"%{keyword}%")
        
        sql += " ORDER BY u.created_at DESC LIMIT ? OFFSET ?"
        params.extend([page_size, offset])
        
        with get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()
        
        users = []
        for row in rows:
            users.append({
                'id': row['id'],
                'username': row['username'],
                'created_at': row['created_at'],
                'role_id': row['role_id'] or 2,
                'role_name': row['role_name'] or '普通用户'
            })
        
        return users

    @staticmethod
    def get_total_count(keyword: str = "") -> int:
        params = []
        sql = "SELECT COUNT(*) FROM users"
        
        if keyword:
            sql += " WHERE username LIKE ?"
            params.append(f"%{keyword}%")
        
        with get_connection() as conn:
            count = conn.execute(sql, params).fetchone()[0]
        
        return count

    @staticmethod
    def delete_user(user_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def update_user(user_id: int, new_password: str = None) -> bool:
        if not new_password:
            return False
        
        salt = secrets.token_bytes(16)
        password_hash = _hash_password(new_password, salt)
        
        try:
            with get_connection() as conn:
                conn.execute(
                    "UPDATE users SET password_hash = ?, salt = ? WHERE id = ?",
                    (password_hash, salt.hex(), user_id)
                )
                return conn.total_changes > 0
        except Exception:
            return False

    @staticmethod
    def get_user_by_id(user_id: int):
        with get_connection() as conn:
            row = conn.execute(
                "SELECT u.id, u.username, u.created_at, ur.role_id, r.name as role_name FROM users u LEFT JOIN user_roles ur ON u.id = ur.user_id LEFT JOIN roles r ON ur.role_id = r.id WHERE u.id = ?",
                (user_id,)
            ).fetchone()
        
        if row:
            return {
                'id': row['id'],
                'username': row['username'],
                'created_at': row['created_at'],
                'role_id': row['role_id'] or 2,
                'role_name': row['role_name'] or '普通用户'
            }
        return None
    
    @staticmethod
    def set_user_role(user_id: int, role_id: int) -> bool:
        try:
            with get_connection() as conn:
                conn.execute("DELETE FROM user_roles WHERE user_id = ?", (user_id,))
                conn.execute("INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)", (user_id, role_id))
                conn.execute("UPDATE users SET role_id = ? WHERE id = ?", (role_id, user_id))
                return True
        except Exception:
            return False
    
    @staticmethod
    def get_user_roles(user_id: int) -> list:
        with get_connection() as conn:
            rows = conn.execute(
                "SELECT r.id, r.name, r.code, r.description, r.is_system FROM user_roles ur JOIN roles r ON ur.role_id = r.id WHERE ur.user_id = ?",
                (user_id,)
            ).fetchall()
        return [dict(row) for row in rows]
