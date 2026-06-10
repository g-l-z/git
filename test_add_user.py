# -*- coding: utf-8 -*-
import httpx

def test_add_user():
    url = "http://localhost:10088/admin/user/list"
    
    session = httpx.Client()
    
    # 登录
    login_data = {
        'username': 'admin',
        'password': '123456'
    }
    
    login_response = session.post('http://localhost:10088/auth/login', data=login_data)
    print("登录状态码:", login_response.status_code)
    print("登录后的cookie:", dict(session.cookies))
    
    # 检查登录是否成功
    if 'username' in session.cookies:
        print("登录成功！")
    else:
        print("登录失败！")
        return
    
    # 添加用户
    add_user_data = {
        'action': 'add',
        'id': '',
        'username': 'testuser_new',
        'password': '123456',
        'role_id': '3'  # 使用普通用户角色ID
    }
    
    response = session.post(url, data=add_user_data)
    print("\n添加用户状态码:", response.status_code)
    print("添加用户响应:", response.text)

if __name__ == "__main__":
    test_add_user()