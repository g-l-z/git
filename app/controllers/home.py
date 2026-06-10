# -*- coding: utf-8 -*-
import tornado.web
from app.controllers.base import BaseHandler
from app.models.db import get_db_status
from app.models.product import ProductRepository


class HomeHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        self.render(
            "admin.html",
            title="管理后台",
            username=self.current_user,
            counts=ProductRepository.get_counts(),
            activity=ProductRepository.get_recent_activity(),
            opinion=ProductRepository.analyze_opinion(),
            db_status=get_db_status(),
        )
