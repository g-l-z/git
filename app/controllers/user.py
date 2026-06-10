import tornado.web
import json
from app.controllers.base import BaseHandler
from app.models.user import UserRepository
from app.models.role import RoleRepository


class UserHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        page = int(self.get_query_argument('page', 1))
        keyword = self.get_query_argument('keyword', '')
        page_size = 20
        
        users = UserRepository.get_users(page, page_size, keyword)
        total = UserRepository.get_total_count(keyword)
        total_pages = (total + page_size - 1) // page_size
        roles = RoleRepository.get_all_roles()
        
        self.render("user_list.html",
                   title="用户管理",
                   username=self.current_user,
                   users=users,
                   roles=roles,
                   page=page,
                   keyword=keyword,
                   total=total,
                   total_pages=total_pages,
                   page_size=page_size)

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument('action', '')
        
        if action == 'add':
            self._add_user()
        elif action == 'delete':
            self._delete_user()
        elif action == 'edit':
            self._edit_user()
        elif action == 'set_role':
            self._set_role()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))

    def _add_user(self):
        username = self.get_body_argument('username', '').strip()
        password = self.get_body_argument('password', '')
        role_id = int(self.get_body_argument('role_id', '2'))
        
        if not username or not password:
            self.write(json.dumps({'status': 'error', 'message': '用户名和密码不能为空'}))
            return
        
        if UserRepository.create_user(username, password, role_id):
            self.write(json.dumps({'status': 'success', 'message': '用户创建成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '用户名已存在'}))

    def _delete_user(self):
        user_id = self.get_body_argument('id', '')
        
        if not user_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的用户ID'}))
            return
        
        user_id = int(user_id)
        
        if user_id == 1:
            self.write(json.dumps({'status': 'error', 'message': '不能删除管理员账号'}))
            return
        
        if UserRepository.delete_user(user_id):
            self.write(json.dumps({'status': 'success', 'message': '删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '删除失败'}))

    def _edit_user(self):
        user_id = self.get_body_argument('id', '')
        password = self.get_body_argument('password', '')
        
        if not user_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的用户ID'}))
            return
        
        if not password:
            self.write(json.dumps({'status': 'error', 'message': '密码不能为空'}))
            return
        
        if UserRepository.update_user(int(user_id), password):
            self.write(json.dumps({'status': 'success', 'message': '修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '修改失败'}))

    def _set_role(self):
        user_id = self.get_body_argument('id', '')
        role_id = self.get_body_argument('role_id', '')
        
        if not user_id.isdigit() or not role_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的ID'}))
            return
        
        user_id = int(user_id)
        role_id = int(role_id)
        
        # 不能修改超级管理员的角色
        if user_id == 1:
            self.write(json.dumps({'status': 'error', 'message': '超级管理员账号不能修改角色'}))
            return
        
        if UserRepository.set_user_role(user_id, role_id):
            self.write(json.dumps({'status': 'success', 'message': '角色分配成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '角色分配失败'}))