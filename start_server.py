# -*- coding: utf-8 -*-
import sys
import os

# 确保当前目录在 path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.models.db import init_db
    from app.models.role import RoleRepository
    from app.models.func import FunctionRepository
    from app.models.model_engine import ModelEngineRepository
    
    print("正在初始化数据库...")
    init_db()
    
    print("正在初始化默认数据...")
    RoleRepository.init_default_roles()
    ModelEngineRepository.init_table()
    
    default_funcs = [
        {'name': '控制台', 'code': 'dashboard', 'parent_id': 0, 'url': '/admin', 'icon': 'layui-icon-home', 'sort_order': 1},
        {'name': '用户管理', 'code': 'user_manage', 'parent_id': 0, 'url': '/admin/user/list', 'icon': 'layui-icon-user', 'sort_order': 2},
        {'name': '功能管理', 'code': 'func_manage', 'parent_id': 0, 'url': '/admin/func/list', 'icon': 'layui-icon-set', 'sort_order': 3},
        {'name': '角色管理', 'code': 'role_manage', 'parent_id': 0, 'url': '/admin/role/list', 'icon': 'layui-icon-shield', 'sort_order': 4},
        {'name': '模型引擎', 'code': 'model_manage', 'parent_id': 0, 'url': '/admin/model/list', 'icon': 'layui-icon-carousel', 'sort_order': 5},
    ]
    
    for func in default_funcs:
        if not FunctionRepository.get_function_by_code(func['code']):
            try:
                FunctionRepository.create_function(func['name'], func['code'], func['parent_id'], 
                                                  func['url'], func['icon'], func['sort_order'])
            except Exception as e:
                print(f"创建功能失败: {e}")
    
    print("正在创建应用...")
    # 直接导入 app.py 而不是 app 目录
    import importlib.util
    spec = importlib.util.spec_from_file_location("app_module", "app.py")
    app_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(app_module)
    app = app_module.make_app()
    
    print("正在启动服务器...")
    from tornado.httpserver import HTTPServer
    from tornado.ioloop import IOLoop
    
    server = HTTPServer(app)
    server.listen(10086)
    print("=" * 50)
    print("服务器已启动在 http://localhost:10086")
    print("=" * 50)
    IOLoop.current().start()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    input("按 Enter 键退出...")
