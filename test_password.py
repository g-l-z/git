# -*- coding: utf-8 -*-
from app.models.user import UserRepository

# 测试密码验证
print("测试admin用户密码验证:")
result = UserRepository.verify_user('admin', '123456')
print(f"admin/123456: {result}")

result = UserRepository.verify_user('admin', 'admin')
print(f"admin/admin: {result}")

result = UserRepository.verify_user('rexyang', '123456')
print(f"rexyang/123456: {result}")

# 获取用户信息
user = UserRepository.get_user_by_username('admin')
print(f"\nadmin用户信息: {user}")