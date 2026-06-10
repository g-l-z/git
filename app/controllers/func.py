import tornado.web
import json
from app.controllers.base import BaseHandler
from app.models.func import FunctionRepository


class FunctionHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        functions = FunctionRepository.get_function_tree()
        self.render("func_list.html", 
                   title="功能管理", 
                   username=self.current_user,
                   functions=functions)

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument('action', '')
        
        if action == 'add':
            self._add_function()
        elif action == 'edit':
            self._edit_function()
        elif action == 'delete':
            self._delete_function()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))

    def _add_function(self):
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        parent_id = int(self.get_body_argument('parent_id', 0))
        url = self.get_body_argument('url', '')
        icon = self.get_body_argument('icon', '')
        sort_order = int(self.get_body_argument('sort_order', 0))
        
        if not name or not code:
            self.write(json.dumps({'status': 'error', 'message': '功能名称和编码不能为空'}))
            return
        
        if FunctionRepository.create_function(name, code, parent_id, url, icon, sort_order):
            self.write(json.dumps({'status': 'success', 'message': '创建成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '功能名称或编码已存在'}))

    def _edit_function(self):
        func_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        parent_id = self.get_body_argument('parent_id', '')
        url = self.get_body_argument('url', '')
        icon = self.get_body_argument('icon', '')
        sort_order = self.get_body_argument('sort_order', '')
        
        if not func_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的功能ID'}))
            return
        
        if not name or not code:
            self.write(json.dumps({'status': 'error', 'message': '功能名称和编码不能为空'}))
            return
        
        kwargs = {'name': name, 'code': code}
        if parent_id.isdigit():
            kwargs['parent_id'] = int(parent_id)
        if url:
            kwargs['url'] = url
        if icon:
            kwargs['icon'] = icon
        if sort_order.isdigit():
            kwargs['sort_order'] = int(sort_order)
        
        if FunctionRepository.update_function(int(func_id), **kwargs):
            self.write(json.dumps({'status': 'success', 'message': '修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '修改失败或功能编码已存在'}))

    def _delete_function(self):
        func_id = self.get_body_argument('id', '')
        
        if not func_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的功能ID'}))
            return
        
        if FunctionRepository.delete_function(int(func_id)):
            self.write(json.dumps({'status': 'success', 'message': '删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '删除失败'}))