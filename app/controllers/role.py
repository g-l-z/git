import tornado.web
import json
from app.controllers.base import BaseHandler
from app.models.role import RoleRepository
from app.models.func import FunctionRepository
from app.models.permission import PermissionRepository


class RoleHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        if self.get_argument('get_permissions', None):
            role_id = self.get_argument('role_id', '')
            if role_id.isdigit():
                permissions = PermissionRepository.get_permissions_by_role(int(role_id))
                self.write({'status': 'success', 'data': permissions})
            else:
                self.write({'status': 'error', 'message': '无效的角色ID'})
            return
        
        roles = RoleRepository.get_all_roles()
        functions = FunctionRepository.get_function_tree()
        self.render("role_list.html",
                   title="角色管理",
                   username=self.current_user,
                   roles=roles,
                   functions=json.dumps(functions))

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument('action', '')
        
        if action == 'add':
            self._add_role()
        elif action == 'edit':
            self._edit_role()
        elif action == 'delete':
            self._delete_role()
        elif action == 'permissions':
            self._set_permissions()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))

    def _add_role(self):
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        description = self.get_body_argument('description', '')
        
        if not name or not code:
            self.write(json.dumps({'status': 'error', 'message': '角色名称和编码不能为空'}))
            return
        
        if RoleRepository.create_role(name, code, description):
            self.write(json.dumps({'status': 'success', 'message': '创建成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '角色名称或编码已存在'}))

    def _edit_role(self):
        role_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        description = self.get_body_argument('description', '')
        
        if not role_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的角色ID'}))
            return
        
        if not name or not code:
            self.write(json.dumps({'status': 'error', 'message': '角色名称和编码不能为空'}))
            return
        
        if RoleRepository.update_role(int(role_id), name, code, description):
            self.write(json.dumps({'status': 'success', 'message': '修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '修改失败，超级管理员角色禁止修改'}))

    def _delete_role(self):
        role_id = self.get_body_argument('id', '')
        
        if not role_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的角色ID'}))
            return
        
        if RoleRepository.delete_role(int(role_id)):
            self.write(json.dumps({'status': 'success', 'message': '删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '删除失败，超级管理员角色禁止删除'}))

    def _set_permissions(self):
        role_id = self.get_body_argument('role_id', '')
        func_ids = self.get_body_arguments('func_ids[]', [])
        
        if not role_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的角色ID'}))
            return
        
        func_ids = [int(fid) for fid in func_ids if fid.isdigit()]
        
        if PermissionRepository.set_permissions(int(role_id), func_ids):
            self.write(json.dumps({'status': 'success', 'message': '权限设置成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '权限设置失败'}))