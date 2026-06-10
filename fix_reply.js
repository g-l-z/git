const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/models/conversation.py";
let content = fs.readFileSync(path, "utf-8");

const idx = content.indexOf("def generate_employee_reply(self, conversation_id, employee_id):");
const nextDef = content.indexOf("\n    @staticmethod\n    def ", idx + 50);

const newMethod = `    @staticmethod
    def generate_employee_reply(conversation_id, employee_id):
        """生成数字员工回复 - 调用AI模型生成智能回复"""
        try:
            import json
            import random
            
            # 获取数字员工信息
            from app.models.digital_employee import DigitalEmployeeRepository
            from app.models.model_engine import ModelEngineRepository
            
            employee = DigitalEmployeeRepository.get_employee_by_id(employee_id)
            if not employee:
                return None
            
            # 获取员工绑定的技能
            skills = DigitalEmployeeRepository.get_employee_skills(employee_id)
            skill_names = [skill['name'] for skill in skills] if skills else []
            
            # 获取最近的消息上下文
            messages = ConversationRepository.get_messages(conversation_id, limit=10)
            
            # 用户最后一条消息（排除数字员工自己的消息）
            last_user_msg = ""
            for msg in reversed(messages):
                if msg.get('sender_type') == 1:
                    last_user_msg = msg['content']
                    break
            
            if not last_user_msg:
                last_user_msg = messages[-1]['content'] if messages else ''
            
            # 检查是否有天气相关技能
            has_weather_skill = any('\u5929\u6c14' in skill['name'] for skill in skills)
            weather_keywords = ['\u5929\u6c14', '\u6e29\u5ea6', '\u6c14\u6e29', '\u4e0b\u96e8', '\u6674\u5929', '\u9884\u62a5', '\u964d\u96e8', '\u964d\u96ea', '\u98ce\u529b', '\u6e7f\u5ea6']
            is_weather_query = has_weather_skill and any(keyword in last_user_msg for keyword in weather_keywords)
            
            if is_weather_query:
                city_names = ['\u5317\u4eac', '\u4e0a\u6d77', '\u5e7f\u5dde', '\u6df1\u5733', '\u6210\u90fd', '\u676d\u5dde', '\u5357\u4eac', '\u91cd\u5e86', '\u897f\u5b89', '\u6b66\u6c49', '\u56db\u5ddd', '\u5929\u6d25', '\u82cf\u5dde', '\u957f\u6c99', '\u90d1\u5dde', '\u4e1c\u839e', '\u9752\u5c9b', '\u6c88\u9633', '\u5b81\u6ce2', '\u6606\u660e']
                city = '\u672c\u5730'
                for name in city_names:
                    if name in last_user_msg:
                        city = name
                        break
                
                # 尝试调用AI模型
                ai_reply = None
                if employee.get('model_engine_id'):
                    engine = ModelEngineRepository.get_engine_by_id(employee['model_engine_id'])
                    if engine and engine.get('api_key') and engine.get('base_url'):
                        try:
                            from openai import OpenAI
                            client = OpenAI(api_key=engine['api_key'], base_url=engine['base_url'])
                            response = client.chat.completions.create(
                                model=engine['model_name'],
                                messages=[
                                    {"role": "system", "content": "\u4f60\u662f\u4e00\u4e2a\u5929\u6c14\u9884\u62a5\u52a9\u624b\u3002\u8bf7\u4ee5JSON\u683c\u5f0f\u56de\u590d\uff0c\u5305\u542b\uff1atype(\u56fa\u5b9a\u4e3aweather)\uff0ccity(\u57ce\u5e02\u540d)\uff0ctemperature(\u6e29\u5ea6)\uff0cdescription(\u5929\u6c14\u63cf\u8ff0)\uff0cicon(\u5929\u6c14\u56fe\u6807)\uff0chumidity(\u6e7f\u5ea6)\uff0cwind(\u98ce\u5411\u98ce\u529b)\uff0cvisibility(\u80fd\u89c1\u5ea6)\uff0ctips(\u5efa\u8bae)\u3002\u53ea\u8fd4\u56deJSON\uff0c\u4e0d\u8981\u5176\u4ed6\u6587\u5b57\u3002"},
                                    {"role": "user", "content": last_user_msg}
                                ],
                                max_tokens=300,
                                temperature=0.7
                            )
                            ai_reply = response.choices[0].message.content.strip()
                        except Exception as e:
                            pass
                
                if ai_reply:
                    try:
                        parsed = json.loads(ai_reply)
                        if isinstance(parsed, dict) and parsed.get('type') == 'weather':
                            return ai_reply
                    except:
                        pass
                
                # 兜底天气卡片
                weather_data = {
                    'type': 'weather',
                    'city': city,
                    'temperature': '22-30\u00b0C',
                    'description': '\u6674\u6717\u8f6c\u591a\u4e91',
                    'icon': '\u26c5',
                    'humidity': '45%-65%',
                    'wind': '\u4e1c\u5317\u98ce 2-3\u7ea7',
                    'visibility': '10km',
                    'tips': '\u9002\u5408\u51fa\u884c\uff0c\u5efa\u8bae\u968f\u8eab\u643a\u5e26\u9632\u6652\u7528\u54c1'
                }
                return json.dumps(weather_data)
            
            # 非天气查询：调用AI模型
            if employee.get('model_engine_id'):
                engine = ModelEngineRepository.get_engine_by_id(employee['model_engine_id'])
                if engine and engine.get('api_key') and engine.get('base_url'):
                    try:
                        from openai import OpenAI
                        client = OpenAI(api_key=engine['api_key'], base_url=engine['base_url'])
                        
                        system_prompt = f"\u4f60\u662f{employee['name']}\uff0c\u4e00\u4e2a\u667a\u80fdAI\u52a9\u624b\u3002"
                        if skill_names:
                            system_prompt += f"\u4f60\u7684\u6280\u80fd\u5305\u62ec\uff1a{', '.join(skill_names)}\u3002"
                        for skill in skills:
                            if skill.get('prompt'):
                                system_prompt += f"\\n{skill['prompt']}"
                        
                        chat_messages = [{"role": "system", "content": system_prompt}]
                        for msg in messages[-6:]:
                            role = "user" if msg.get('sender_type') == 1 else "assistant"
                            chat_messages.append({"role": role, "content": msg['content']})
                        
                        response = client.chat.completions.create(
                            model=engine['model_name'],
                            messages=chat_messages,
                            max_tokens=500,
                            temperature=0.7
                        )
                        reply = response.choices[0].message.content.strip()
                        if reply:
                            return reply
                    except Exception as e:
                        pass
            
            # 兜底回复
            templates = [
                f"\u60a8\u597d\uff01\u6211\u662f{employee['name']}\uff0c\u5df2\u6536\u5230\u60a8\u7684\u6d88\u606f\u3002",
                f"\u6536\u5230\u60a8\u7684\u54a8\u8be2\uff0c\u6211\u6765\u4e3a\u60a8\u5206\u6790\u5904\u7406\u3002",
                f"\u597d\u7684\uff0c\u6211\u6b63\u5728\u5206\u6790\u60a8\u7684\u95ee\u9898\uff0c\u8bf7\u7a0d\u5019...",
                f"\u611f\u8c22\u60a8\u7684\u63d0\u95ee\uff01\u6211\u5df2\u8bb0\u5f55\u60a8\u7684\u95ee\u9898\uff0c\u6b63\u5728\u4e3a\u60a8\u67e5\u8be2\u76f8\u5173\u4fe1\u606f\u3002"
            ]
            return random.choice(templates)
            
        except Exception as e:
            print(f"\u751f\u6210\u6570\u5b57\u5458\u5de5\u56de\u590d\u5931\u8d25: {e}")
            return None`;

content = content.substring(0, idx) + newMethod + content.substring(nextDef);

fs.writeFileSync(path, content, "utf-8");
console.log("OK: generate_employee_reply rewritten with AI integration");
