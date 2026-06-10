import tornado.web
import json
import asyncio
from app.controllers.base import BaseHandler
from app.models.model_engine import ModelEngineRepository


class ModelEngineHandler(BaseHandler):
    @tornado.web.authenticated
    def get(self):
        action = self.get_argument('action', '')
        
        if action == 'list':
            self._list_engines()
        elif action == 'get':
            self._get_engine()
        elif action == 'test':
            self._test_engine()
        elif action == 'chat':
            self._chat()
        else:
            self._render_page()

    @tornado.web.authenticated
    def post(self):
        action = self.get_body_argument('action', '')
        
        if action == 'add':
            self._add_engine()
        elif action == 'edit':
            self._edit_engine()
        elif action == 'delete':
            self._delete_engine()
        elif action == 'set_default':
            self._set_default()
        elif action == 'chat':
            self._chat()
        else:
            self.write(json.dumps({'status': 'error', 'message': '未知操作'}))

    def _render_page(self):
        self.render("model_engine_list.html",
                   title="模型引擎管理",
                   username=self.current_user)

    def _list_engines(self):
        page = int(self.get_argument('page', 1))
        page_size = int(self.get_argument('page_size', 6))
        
        result = ModelEngineRepository.get_all_engines(page, page_size)
        self.write(json.dumps({
            'status': 'success',
            'data': result['data'],
            'total': result['total'],
            'page': result['page'],
            'page_size': result['page_size']
        }))

    def _get_engine(self):
        engine_id = self.get_argument('id', '')
        include_key = self.get_argument('include_key', '0')
        
        if not engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的引擎ID'}))
            return
        
        engine = ModelEngineRepository.get_engine_by_id(int(engine_id))
        
        if engine:
            if include_key != '1':
                engine['api_key'] = '******'
            self.write(json.dumps({'status': 'success', 'data': engine}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '引擎不存在'}))

    def _add_engine(self):
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        api_key = self.get_body_argument('api_key', '').strip()
        base_url = self.get_body_argument('base_url', '').strip()
        model_name = self.get_body_argument('model_name', '').strip()
        description = self.get_body_argument('description', '')
        is_default = int(self.get_body_argument('is_default', 0))
        token_limit = int(self.get_body_argument('token_limit', 1000000))
        
        if not name or not code or not api_key or not base_url or not model_name:
            self.write(json.dumps({'status': 'error', 'message': '必填字段不能为空'}))
            return
        
        if ModelEngineRepository.create_engine(name, code, api_key, base_url, model_name, description, is_default, token_limit):
            self.write(json.dumps({'status': 'success', 'message': '创建成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '名称或编码已存在'}))

    def _edit_engine(self):
        engine_id = self.get_body_argument('id', '')
        name = self.get_body_argument('name', '').strip()
        code = self.get_body_argument('code', '').strip()
        api_key = self.get_body_argument('api_key', '').strip()
        base_url = self.get_body_argument('base_url', '').strip()
        model_name = self.get_body_argument('model_name', '').strip()
        description = self.get_body_argument('description', '')
        is_default = int(self.get_body_argument('is_default', 0))
        token_limit = int(self.get_body_argument('token_limit', 1000000))
        
        if not engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的引擎ID'}))
            return
        
        if not name or not code or not api_key or not base_url or not model_name:
            self.write(json.dumps({'status': 'error', 'message': '必填字段不能为空'}))
            return
        
        update_data = {
            'name': name,
            'code': code,
            'api_key': api_key,
            'base_url': base_url,
            'model_name': model_name,
            'description': description,
            'is_default': is_default,
            'token_limit': token_limit
        }
        
        if ModelEngineRepository.update_engine(int(engine_id), **update_data):
            self.write(json.dumps({'status': 'success', 'message': '修改成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '修改失败，名称或编码已存在'}))

    def _delete_engine(self):
        engine_id = self.get_body_argument('id', '')
        
        if not engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的引擎ID'}))
            return
        
        if ModelEngineRepository.delete_engine(int(engine_id)):
            self.write(json.dumps({'status': 'success', 'message': '删除成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '删除失败'}))

    def _set_default(self):
        engine_id = self.get_body_argument('id', '')
        
        if not engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的引擎ID'}))
            return
        
        if ModelEngineRepository.update_engine(int(engine_id), is_default=1):
            self.write(json.dumps({'status': 'success', 'message': '设置默认成功'}))
        else:
            self.write(json.dumps({'status': 'error', 'message': '设置失败'}))

    async def _test_engine(self):
        engine_id = self.get_argument('id', '')
        
        if not engine_id.isdigit():
            self.write(json.dumps({'status': 'error', 'message': '无效的引擎ID'}))
            return
        
        engine = ModelEngineRepository.get_engine_by_id(int(engine_id))
        
        if not engine:
            self.write(json.dumps({'status': 'error', 'message': '引擎不存在'}))
            return
        
        try:
            from openai import OpenAI
            
            client = OpenAI(
                api_key=engine['api_key'],
                base_url=engine['base_url']
            )
            
            response = client.chat.completions.create(
                model=engine['model_name'],
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10
            )
            
            self.write(json.dumps({
                'status': 'success',
                'message': '连接成功',
                'response': response.choices[0].message.content.strip()
            }))
        except Exception as e:
            self.write(json.dumps({
                'status': 'error',
                'message': f'连接失败: {str(e)}'
            }))

    async def _chat(self):
        # 设置 CORS 头
        self.set_header('Access-Control-Allow-Origin', '*')
        self.set_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.set_header('Access-Control-Allow-Headers', 'Content-Type')
        
        # 设置 SSE 响应头
        self.set_header('Content-Type', 'text/event-stream')
        self.set_header('Cache-Control', 'no-cache')
        self.set_header('Connection', 'keep-alive')
        self.set_header('X-Accel-Buffering', 'no')
        
        engine_id = self.get_argument('id', '')
        message = self.get_argument('message', '')
        
        if not engine_id.isdigit():
            self.write(f"data: {json.dumps({'error': '无效的引擎ID'})}\n\n")
            await self.flush()
            return
        
        if not message.strip():
            self.write(f"data: {json.dumps({'error': '消息不能为空'})}\n\n")
            await self.flush()
            return
        
        engine = ModelEngineRepository.get_engine_by_id(int(engine_id))
        
        if not engine:
            self.write(f"data: {json.dumps({'error': '引擎不存在'})}\n\n")
            await self.flush()
            return
        
        try:
            from openai import OpenAI
            import traceback
            
            client = OpenAI(
                api_key=engine['api_key'],
                base_url=engine['base_url']
            )
            
            stream = client.chat.completions.create(
                model=engine['model_name'],
                messages=[{"role": "user", "content": message}],
                stream=True,
                max_tokens=500
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    self.write(f"data: {json.dumps({'content': chunk.choices[0].delta.content})}\n\n")
                    await self.flush()
                    await asyncio.sleep(0.01)
            
            self.write(f"data: {json.dumps({'content': '[END]'})}\n\n")
            await self.flush()
            
        except ImportError as e:
            error_msg = f"导入错误: OpenAI库未安装 - {str(e)}"
            self.write(f"data: {json.dumps({'error': error_msg})}\n\n")
            await self.flush()
        except Exception as e:
            error_msg = f"连接错误: {str(e)}"
            # 记录详细错误信息到控制台
            print(f"Chat Error: {error_msg}")
            traceback.print_exc()
            self.write(f"data: {json.dumps({'error': error_msg})}\n\n")
            await self.flush()


# SSE 聊天处理程序 - 用于 EventSource 请求
class ChatSSEHandler(tornado.web.RequestHandler):
    def check_xsrf_cookie(self):
        pass
    
    async def get(self):
        print("ChatSSEHandler 接收到请求")
        
        # 设置 CORS 头
        self.set_header('Access-Control-Allow-Origin', '*')
        self.set_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.set_header('Access-Control-Allow-Headers', 'Content-Type, Cookie')
        
        # 设置 SSE 响应头
        self.set_header('Content-Type', 'text/event-stream')
        self.set_header('Cache-Control', 'no-cache')
        self.set_header('Connection', 'keep-alive')
        self.set_header('X-Accel-Buffering', 'no')
        
        # 获取所有cookie
        cookies = self.request.cookies
        print(f"Cookies: {cookies}")
        
        # 检查认证 - 简化处理，暂时不强制要求登录以便测试
        username = self.get_secure_cookie("username")
        print(f"用户名: {username}")
        
        # 暂时注释认证检查，先让连接能正常工作
        # if not username:
        #     self.write(f"data: {json.dumps({'error': '未登录'})}\n\n")
        #     await self.flush()
        #     return
        
        engine_id = self.get_argument('id', '')
        message = self.get_argument('message', '')
        
        print(f"引擎ID: {engine_id}, 消息: {message}")
        
        if not engine_id.isdigit():
            self.write(f"data: {json.dumps({'error': '无效的引擎ID'})}\n\n")
            await self.flush()
            return
        
        if not message.strip():
            self.write(f"data: {json.dumps({'error': '消息不能为空'})}\n\n")
            await self.flush()
            return
        
        engine = ModelEngineRepository.get_engine_by_id(int(engine_id))
        
        if not engine:
            self.write(f"data: {json.dumps({'error': '引擎不存在'})}\n\n")
            await self.flush()
            return
        
        try:
            from openai import OpenAI
            import traceback
            
            print(f"连接到模型: {engine['model_name']}")
            print(f"Base URL: {engine['base_url']}")
            
            client = OpenAI(
                api_key=engine['api_key'],
                base_url=engine['base_url']
            )
            
            stream = client.chat.completions.create(
                model=engine['model_name'],
                messages=[{"role": "user", "content": message}],
                stream=True,
                max_tokens=500
            )
            
            print("开始流式输出...")
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    if content.strip():  # 跳过空内容
                        self.write(f"data: {json.dumps({'content': content})}\n\n")
                        await self.flush()
                        await asyncio.sleep(0.01)
            
            self.write(f"data: {json.dumps({'content': '[END]'})}\n\n")
            await self.flush()
            print("流式输出完成")
            
        except ImportError as e:
            error_msg = f"导入错误: OpenAI库未安装 - {str(e)}"
            print(f"错误: {error_msg}")
            self.write(f"data: {json.dumps({'error': error_msg})}\n\n")
            await self.flush()
        except Exception as e:
            error_msg = f"连接错误: {str(e)}"
            print(f"Chat Error: {error_msg}")
            traceback.print_exc()
            self.write(f"data: {json.dumps({'error': error_msg})}\n\n")
            await self.flush()
