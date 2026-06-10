# -*- coding: utf-8 -*-
import html
import json
import textwrap
import tornado.web
from app.controllers.base import BaseHandler
from app.models.db import get_db_config, get_db_status, save_db_config
from app.models.product import ProductRepository


class DashboardDataHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.write_json({
            "counts": ProductRepository.get_counts(),
            "activity": ProductRepository.get_recent_activity(),
            "opinion": ProductRepository.analyze_opinion(),
        })


class AskDataHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("ask_data.html", title="智能问数", username=self.current_user, result=None, question="")

    @tornado.web.authenticated
    def post(self):
        question = self.get_body_argument("question", "")
        result = ProductRepository.ask_data(question)
        self.write_json(result)


class OpinionHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        if self.request.path.endswith("/api"):
            self.write_json(ProductRepository.analyze_opinion())
            return
        self.render("opinion.html", title="智慧舆情", username=self.current_user, analysis=ProductRepository.analyze_opinion())


class BigScreenHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        if self.get_argument("data", None):
            self.write_json(ProductRepository.get_screen_data())
            return
        self.render("big_screen.html", title="数智大屏", username=self.current_user,
                     counts=ProductRepository.get_counts(),
                     analysis=ProductRepository.analyze_opinion())


class InterfaceHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        endpoints = ProductRepository.get_endpoints()
        self.render("interface_list.html", title="接口管理", username=self.current_user,
                     endpoints=endpoints, endpoints_json=json.dumps(endpoints, ensure_ascii=False))

    @tornado.web.authenticated
    def post(self):
        data = {
            "id": self.get_body_argument("id", None),
            "name": self.get_body_argument("name", "").strip(),
            "path": self.get_body_argument("path", "").strip(),
            "method": self.get_body_argument("method", "GET").strip().upper(),
            "owner": self.get_body_argument("owner", "").strip(),
            "status": self.get_body_argument("status", "1"),
            "description": self.get_body_argument("description", "").strip(),
        }
        if not data["name"] or not data["path"]:
            self.write_json({"status": "error", "message": "接口名称和路径不能为空"})
            return
        ProductRepository.save_endpoint(data)
        self.write_json({"status": "success", "message": "接口配置已保存"})


class SettingsHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("settings.html", title="系统设置", username=self.current_user,
                     settings=ProductRepository.get_settings(),
                     db_config=get_db_config(), db_status=get_db_status())

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument("action", "base")
        if action == "db":
            config = {
                "type": self.get_body_argument("type", "sqlite"),
                "sqlite_path": self.get_body_argument("sqlite_path", ""),
                "mysql_host": self.get_body_argument("mysql_host", ""),
                "mysql_port": self.get_body_argument("mysql_port", "3306"),
                "mysql_user": self.get_body_argument("mysql_user", ""),
                "mysql_password": self.get_body_argument("mysql_password", ""),
                "mysql_database": self.get_body_argument("mysql_database", ""),
                "mysql_charset": self.get_body_argument("mysql_charset", "utf8mb4"),
            }
            save_db_config(config)
            self.write_json({"status": "success", "message": "数据库配置已保存，重启服务后生效", "db_status": get_db_status()})
            return
        key = self.get_body_argument("key", "").strip()
        value = self.get_body_argument("value", "").strip()
        if not key:
            self.write_json({"status": "error", "message": "设置键不能为空"})
            return
        ProductRepository.save_setting(key, value)
        self.write_json({"status": "success", "message": "系统设置已保存"})


class ExportConversationPdfHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self, conversation_id):
        conversation, messages = ProductRepository.conversation_export_payload(int(conversation_id))
        if not conversation:
            self.set_status(404)
            self.write("会话不存在")
            return
        lines = [f"会话：{conversation.get('name', '')}", f"导出时间：{conversation.get('updated_at', '')}", ""]
        for msg in messages:
            lines.append(f"[{msg.get('created_at', '')}] {msg.get('sender_name', '未知')}: {msg.get('content', '')}")
        pdf = build_simple_pdf(lines)
        filename = f"conversation-{conversation_id}.pdf"
        self.set_header("Content-Type", "application/pdf")
        self.set_header("Content-Disposition", f"attachment; filename={filename}")
        self.write(pdf)


class UserWorkspaceHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render("user_workspace.html", title="用户工作台", username=self.current_user,
                     counts=ProductRepository.get_counts(),
                     analysis=ProductRepository.analyze_opinion())


def build_simple_pdf(lines):
    safe_lines = []
    for line in lines:
        cleaned = html.unescape(str(line)).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        cleaned = "".join(ch if ord(ch) < 128 else "?" for ch in cleaned)
        safe_lines.extend(textwrap.wrap(cleaned, width=92) or [""])
    content = ["BT", "/F1 11 Tf", "50 790 Td", "14 TL"]
    for line in safe_lines[:52]:
        content.append(f"({line}) Tj")
        content.append("T*")
    content.append("ET")
    stream = "\n".join(content).encode("latin-1", errors="ignore")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    pdf = [b"%PDF-1.4\n"]
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(sum(len(part) for part in pdf))
        pdf.append(f"{idx} 0 obj\n".encode("ascii") + obj + b"\nendobj\n")
    xref = sum(len(part) for part in pdf)
    pdf.append(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets[1:]:
        pdf.append(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.append(f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("ascii"))
    return b"".join(pdf)
