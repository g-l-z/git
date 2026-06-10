# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 测试数据库连接
print("测试数据库连接...")
from app.models.model_engine import ModelEngineRepository

engines = ModelEngineRepository.get_all_engines(1, 10)
print(f"找到 {engines['total']} 个模型引擎")
for engine in engines['data']:
    print(f"  - {engine['name']} (ID: {engine['id']})")

# 测试导入 ChatSSEHandler
print("\n测试导入 ChatSSEHandler...")
from app.controllers.model_engine import ChatSSEHandler
print(f"ChatSSEHandler 类: {ChatSSEHandler}")
print(f"xsrf_exempt = {ChatSSEHandler.xsrf_exempt}")

# 测试应用配置
print("\n测试应用配置...")
from app import make_app
app = make_app()
print(f"应用路由数量: {len(app.handlers)}")

print("\n所有测试通过!")
