# -*- coding: utf-8 -*-
import tornado.web
import json
from app.controllers.base import BaseHandler
from app.models.digital_employee import DigitalEmployeeRepository
from app.models.model_engine import ModelEngineRepository

class DigitalEmployeeHandler(BaseHandler):
    """数字员工控制器"""
    
    @tornado.web.authenticated
    def get(self):
        """显示数字员工列表"""
        # AJAX请求 - 返回JSON
        if self.get_argument("ajax", None):
            employees = DigitalEmployeeRepository.get_all_employees()
            self.write(json.dumps({"status": "success", "employees": employees}, ensure_ascii=False))
            return
        # 处理获取员工技能ID列表的API请求
        if self.get_argument('get_skills', None):
            employee_id = self.get_argument('employee_id', '')
            if employee_id.isdigit():
                skill_ids = DigitalEmployeeRepository.get_employee_skill_ids(int(employee_id))
                self.write(json.dumps({'status': 'success', 'data': skill_ids}))
            else:
                self.write(json.dumps({'status': 'error', 'message': '无效的员工ID'}))
            return
        
        employees = DigitalEmployeeRepository.get_all_employees()
        model_engines_data = ModelEngineRepository.get_all_engines()
        model_engines = model_engines_data.get('data', [])
        skills = DigitalEmployeeRepository.get_all_skills()
        
        self.render("digital_employee_list.html",
                   title="数字员工管理",
                   username=self.current_user,
                   employees=employees,
                   model_engines=model_engines,
                   skills=skills,
                   model_engines_json=json.dumps(model_engines),
                   employees_json=json.dumps(employees),
                   skills_json=json.dumps(skills))
    
    @tornado.web.authenticated
    def post(self):
        """处理数字员工操作"""
        action = self.get_body_argument('action', '')
        
        if action == 'add':
            self._add_employee()
        elif action == 'edit':
            self._edit_employee()
        elif action == 'delete':
            self._delete_employee()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))
    
    def _add_employee(self):
        """添加数字员工"""
        name = self.get_body_argument('name', '').strip()
        model_engine_id = self.get_body_argument('model_engine_id', '')
        description = self.get_body_argument('description', '')
        welcome_message = self.get_body_argument('welcome_message', '')
        skill_ids = self.get_body_argument('skill_ids', '')
        
        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入员工名称'}))
            return
        
        if not model_engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '请选择模型引擎'}))
            return
        
        # 解析技能ID列表
        skill_id_list = []
        if skill_ids:
            skill_id_list = [int(sid) for sid in skill_ids.split(',') if sid.isdigit()]
        
        employee_id = DigitalEmployeeRepository.create_employee(
            name, int(model_engine_id), description, welcome_message, skill_id_list
        )
        
        if employee_id:
            self.write(json.dumps({'status': 'success', 'message': '添加成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '员工名称已存在'}))
    
    def _edit_employee(self):
        """编辑数字员工"""
        employee_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        model_engine_id = self.get_body_argument('model_engine_id', '')
        description = self.get_body_argument('description', '')
        welcome_message = self.get_body_argument('welcome_message', '')
        skill_ids = self.get_body_argument('skill_ids', '')
        
        if not employee_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的员工ID'}))
            return
        
        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入员工名称'}))
            return
        
        if not model_engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '请选择模型引擎'}))
            return
        
        # 解析技能ID列表
        skill_id_list = []
        if skill_ids:
            skill_id_list = [int(sid) for sid in skill_ids.split(',') if sid.isdigit()]
        
        success = DigitalEmployeeRepository.update_employee(
            int(employee_id),
            name=name,
            model_engine_id=int(model_engine_id),
            description=description,
            welcome_message=welcome_message,
            skill_ids=skill_id_list
        )
        
        if success:
            self.write(json.dumps({'status': 'success', 'message': '修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '修改失败'}))
    
    def _delete_employee(self):
        """删除数字员工"""
        employee_id = self.get_body_argument('id', '')
        
        if not employee_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的员工ID'}))
            return
        
        if DigitalEmployeeRepository.delete_employee(int(employee_id)):
            self.write(json.dumps({'status': 'success', 'message': '删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '删除失败'}))
    
    def _add_skill(self):
        """添加技能"""
        employee_id = self.get_body_argument('employee_id', '')
        skill_name = self.get_body_argument('skill_name', '').strip()
        skill_description = self.get_body_argument('skill_description', '')
        skill_prompt = self.get_body_argument('skill_prompt', '')
        
        if not employee_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的员工ID'}))
            return
        
        if not skill_name:
            self.write(json.dumps({'status': 'error', 'message': '请输入技能名称'}))
            return
        
        skill_id = DigitalEmployeeRepository.add_skill(
            int(employee_id), skill_name, skill_description, skill_prompt
        )
        
        if skill_id:
            self.write(json.dumps({'status': 'success', 'message': '技能添加成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能名称已存在'}))
    
    def _edit_skill(self):
        """编辑技能"""
        skill_id = self.get_body_argument('id', '')
        skill_name = self.get_body_argument('skill_name', '').strip()
        skill_description = self.get_body_argument('skill_description', '')
        skill_prompt = self.get_body_argument('skill_prompt', '')
        
        if not skill_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的技能ID'}))
            return
        
        if not skill_name:
            self.write(json.dumps({'status': 'error', 'message': '请输入技能名称'}))
            return
        
        success = DigitalEmployeeRepository.update_skill(
            int(skill_id),
            skill_name=skill_name,
            skill_description=skill_description,
            skill_prompt=skill_prompt
        )
        
        if success:
            self.write(json.dumps({'status': 'success', 'message': '技能修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能修改失败'}))
    
    def _delete_skill(self):
        """删除技能"""
        skill_id = self.get_body_argument('id', '')
        
        if not skill_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的技能 ID'}))
            return
        
        if DigitalEmployeeRepository.delete_skill(int(skill_id)):
            self.write(json.dumps({'status': 'success', 'message': '技能删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能删除失败'}))


class DigitalEmployeeSkillsHandler(BaseHandler):
    """数字员工技能配置控制器"""
    
    @tornado.web.authenticated
    def get(self):
        """显示技能配置页面"""
        skills = DigitalEmployeeRepository.get_all_skills()
        
        self.render("digital_employee_skills.html",
                   title="技能配置",
                   username=self.current_user,
                   skills=skills,
                   skills_json=json.dumps(skills))
    
    @tornado.web.authenticated
    def post(self):
        """处理技能操作"""
        action = self.get_body_argument('action', '')
        
        if action == 'add_skill':
            self._add_skill()
        elif action == 'edit_skill':
            self._edit_skill()
        elif action == 'delete_skill':
            self._delete_skill()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))
    
    def _add_skill(self):
        """添加技能"""
        name = self.get_body_argument('name', '').strip()
        description = self.get_body_argument('description', '')
        prompt = self.get_body_argument('prompt', '')
        context_length = int(self.get_body_argument('context_length', '4096'))
        token_limit = int(self.get_body_argument('token_limit', '2048'))
        data_table = self.get_body_argument('data_table', '')
        status = int(self.get_body_argument('status', '1'))
        
        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入技能名称'}))
            return
        
        skill_id = DigitalEmployeeRepository.create_skill(
            name=name,
            description=description,
            prompt=prompt,
            context_length=context_length,
            token_limit=token_limit,
            data_table=data_table
        )
        
        if skill_id:
            # 创建后更新状态
            DigitalEmployeeRepository.update_skill(skill_id, status=status)
            self.write(json.dumps({'status': 'success', 'message': '技能添加成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能名称已存在'}))
    
    def _edit_skill(self):
        """编辑技能"""
        skill_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        description = self.get_body_argument('description', '')
        prompt = self.get_body_argument('prompt', '')
        context_length = self.get_body_argument('context_length', '')
        token_limit = self.get_body_argument('token_limit', '')
        data_table = self.get_body_argument('data_table', '')
        status = self.get_body_argument('status', '')
        
        if not skill_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的技能 ID'}))
            return
        
        if not name:
            self.write(json.dumps({'status': 'error', 'message': '请输入技能名称'}))
            return
        
        params = {
            'name': name,
            'description': description,
            'prompt': prompt,
        }
        
        if context_length.isdigit():
            params['context_length'] = int(context_length)
        if token_limit.isdigit():
            params['token_limit'] = int(token_limit)
        params['data_table'] = data_table
        if status.isdigit():
            params['status'] = int(status)
        
        success = DigitalEmployeeRepository.update_skill(int(skill_id), **params)
        
        if success:
            self.write(json.dumps({'status': 'success', 'message': '技能修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能修改失败'}))
    
    def _delete_skill(self):
        """删除技能（同时解除所有员工的绑定）"""
        skill_id = self.get_body_argument('id', '')
        
        if not skill_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的技能 ID'}))
            return
        
        if DigitalEmployeeRepository.delete_skill(int(skill_id)):
            self.write(json.dumps({'status': 'success', 'message': '技能删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '技能删除失败'}))