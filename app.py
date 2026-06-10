# -*- coding: utf-8 -*-
import os

import tornado.ioloop
import tornado.web
from tornado.httpserver import HTTPServer

from app.controllers.auth import LoginHandler, LogoutHandler, RegisterHandler
from app.controllers.conversation import ChatHandler, ChatStreamHandler, ConversationHandler
from app.controllers.digital_employee import DigitalEmployeeHandler, DigitalEmployeeSkillsHandler
from app.controllers.func import FunctionHandler
from app.controllers.home import HomeHandler
from app.controllers.model_engine import ChatSSEHandler, ModelEngineHandler
from app.controllers.product import (
    AskDataHandler,
    BigScreenHandler,
    DashboardDataHandler,
    ExportConversationPdfHandler,
    InterfaceHandler,
    OpinionHandler,
    SettingsHandler,
    UserWorkspaceHandler,
)
from app.controllers.role import RoleHandler
from app.controllers.scout import DataWarehouseHandler, ScoutHandler, ScoutSourceHandler
from app.controllers.user import UserHandler
from app.models.conversation import ConversationRepository
from app.models.data_warehouse import DataWarehouseRepository
from app.models.db import init_db
from app.models.digital_employee import DigitalEmployeeRepository
from app.models.func import FunctionRepository
from app.models.model_engine import ModelEngineRepository
from app.models.product import ProductRepository
from app.models.role import RoleRepository
from app.models.scout import ScoutRepository


class TestSSEHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("test_sse.html")


class WatchRedirectHandler(tornado.web.RequestHandler):
    def get(self):
        self.redirect("/admin/scout/crawl")


class SimpleChatHandler(tornado.web.RequestHandler):
    def get(self):
        self.render("simple_chat.html")


class TestConnectionHandler(tornado.web.RequestHandler):
    def get(self):
        import time
        self.render("test.html", time=time)


def init_default_data():
    RoleRepository.init_default_roles()
    ModelEngineRepository.init_table()
    ScoutRepository.init_table()
    DataWarehouseRepository.init_table()
    DigitalEmployeeRepository.init_table()
    ConversationRepository.init_table()
    ProductRepository.init_table()

    default_funcs = [
        {"name": "控制台", "code": "dashboard", "parent_id": 0, "url": "/admin", "icon": "layui-icon-home", "sort_order": 1},
        {"name": "用户管理", "code": "user_manage", "parent_id": 0, "url": "/admin/user/list", "icon": "layui-icon-user", "sort_order": 2},
        {"name": "功能管理", "code": "func_manage", "parent_id": 0, "url": "/admin/func/list", "icon": "layui-icon-set", "sort_order": 3},
        {"name": "权限管理", "code": "role_manage", "parent_id": 0, "url": "/admin/role/list", "icon": "layui-icon-shield", "sort_order": 4},
        {"name": "模型引擎", "code": "model_manage", "parent_id": 0, "url": "/admin/model/list", "icon": "layui-icon-carousel", "sort_order": 5},
        {"name": "瞭望管理", "code": "scout_crawl", "parent_id": 0, "url": "/admin/scout/crawl", "icon": "layui-icon-search", "sort_order": 6},
        {"name": "数据仓库", "code": "data_warehouse", "parent_id": 0, "url": "/admin/datawarehouse/list", "icon": "layui-icon-file", "sort_order": 7},
        {"name": "深度采集", "code": "deep_collect", "parent_id": 0, "url": "/admin/scout/source/list", "icon": "layui-icon-engine", "sort_order": 8},
        {"name": "数字员工", "code": "digital_employee", "parent_id": 0, "url": "/admin/digital_employee/list", "icon": "layui-icon-username", "sort_order": 9},
        {"name": "技能管理", "code": "skill_manage", "parent_id": 0, "url": "/admin/digital_employee/skills", "icon": "layui-icon-template-1", "sort_order": 10},
        {"name": "会话管理", "code": "conversation", "parent_id": 0, "url": "/admin/conversation/list", "icon": "layui-icon-chat", "sort_order": 11},
        {"name": "聊天对话", "code": "dialog_manage", "parent_id": 0, "url": "/admin/conversation/chat/1", "icon": "layui-icon-dialogue", "sort_order": 12},
        {"name": "智能问数", "code": "ask_data", "parent_id": 0, "url": "/admin/ask-data", "icon": "layui-icon-form", "sort_order": 13},
        {"name": "智慧舆情", "code": "opinion", "parent_id": 0, "url": "/admin/opinion", "icon": "layui-icon-chart-screen", "sort_order": 14},
        {"name": "数智大屏", "code": "big_screen", "parent_id": 0, "url": "/admin/screen", "icon": "layui-icon-chart", "sort_order": 15},
        {"name": "接口管理", "code": "interface_manage", "parent_id": 0, "url": "/admin/interface/list", "icon": "layui-icon-link", "sort_order": 16},
        {"name": "系统设置", "code": "system_settings", "parent_id": 0, "url": "/admin/settings", "icon": "layui-icon-set-fill", "sort_order": 17},
    ]

    for func in default_funcs:
        if not FunctionRepository.get_function_by_code(func["code"]):
            try:
                FunctionRepository.create_function(
                    func["name"],
                    func["code"],
                    func["parent_id"],
                    func["url"],
                    func["icon"],
                    func["sort_order"],
                )
            except Exception:
                pass


def make_app():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    settings = dict(
        template_path=os.path.join(base_dir, "app", "templates"),
        static_path=os.path.join(base_dir, "app", "static"),
        cookie_secret=os.environ.get("XHAGENTOS_COOKIE_SECRET", "xhagentos-demo-cookie-secret"),
        login_url="/",
        xsrf_cookies=False,
        debug=False,
        auto_reload=False,
    )
    return tornado.web.Application(
        [
            (r"/", LoginHandler),
            (r"/auth/login", LoginHandler),
            (r"/auth/logout", LogoutHandler),
            (r"/auth/register", RegisterHandler),
            (r"/workspace", UserWorkspaceHandler),
            (r"/admin", HomeHandler),
            (r"/admin/", HomeHandler),
            (r"/admin/dashboard/data", DashboardDataHandler),
            (r"/admin/ask-data", AskDataHandler),
            (r"/admin/user/list", UserHandler),
            (r"/admin/func/list", FunctionHandler),
            (r"/admin/role/list", RoleHandler),
            (r"/admin/model/list", ModelEngineHandler),
            (r"/admin/model/chat", ChatSSEHandler),
            (r"/admin/scout/crawl", ScoutHandler),
            (r"/admin/scout/source/list", ScoutSourceHandler),
            (r"/admin/datawarehouse/list", DataWarehouseHandler),
            (r"/admin/datawarehouse/delete", DataWarehouseHandler),
            (r"/admin/digital_employee/list", DigitalEmployeeHandler),
            (r"/admin/digital_employee/skills", DigitalEmployeeSkillsHandler),
            (r"/admin/conversation/list", ConversationHandler),
            (r"/admin/conversation/chat/sse/(\d+)", ChatStreamHandler),
            (r"/admin/conversation/chat/(\d+)", ChatHandler),
            (r"/admin/conversation/export/(\d+).pdf", ExportConversationPdfHandler),
            (r"/admin/opinion", OpinionHandler),
            (r"/admin/opinion/api", OpinionHandler),
            (r"/admin/screen", BigScreenHandler),
            (r"/admin/interface/list", InterfaceHandler),
            (r"/admin/settings", SettingsHandler),
            (r"/admin/watch/list", WatchRedirectHandler),
            (r"/test/sse", TestSSEHandler),
            (r"/test/chat", SimpleChatHandler),
            (r"/test/connection", TestConnectionHandler),
        ],
        **settings,
    )


if __name__ == "__main__":
    init_db()
    init_default_data()
    app = make_app()
    server = HTTPServer(app)

    for port in range(10086, 10100):
        try:
            server.listen(port, address="0.0.0.0")
            print(f"Server started on http://localhost:{port}")
            tornado.ioloop.IOLoop.current().start()
            break
        except OSError:
            continue
    else:
        print("Failed to find an available port")
