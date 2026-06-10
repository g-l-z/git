# -*- coding: utf-8 -*-
import hashlib
import secrets
from app.models.db import get_connection

# 重置admin用户密码为123456
def reset_admin_password():
    username = 'admin'
    password = '123456'
    
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode('utf-8'), salt, 100_000)
    password_hash = dk.hex()
    
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
            (password_hash, salt.hex(), username)
        )
        print(f"已重置 {username} 用户的密码为 {password}")

if __name__ == "__main__":
    reset_admin_password()