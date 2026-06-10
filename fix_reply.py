import re, json, random


# Read the conversation.py file
with open("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/models/conversation.py", "r", encoding="utf-8") as f:
    content = f.read()

# Find the generate_employee_reply method boundaries
idx = content.index("def generate_employee_reply(self, conversation_id, employee_id):")
# Find next method
next_def = content.index("\n    @staticmethod\n    def ", idx + 50)

old_method = content[idx:next_def]

new_method = """    @staticmethod
    def generate_employee_reply(conversation_id, employee_id):
        \"\"\"生成数字员工回复 - 调用AI模型生成智能回复\"\"\"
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
            
            # 检查是否有天气相关技能，且用户问题包含天气关键词
            has_weather_skill = any('天气' in skill['name'] for skill in skills)
            weather_keywords = ['天气', '温度', '气温', '下雨', '晴天', '预报', '降雨', '降雪', '风力', '湿度']
            is_weather_query = has_weather_skill and any(keyword in last_user_msg for keyword in weather_keywords)
            
            if is_weather_query:
                # 提取城市
                city_names = ['北京', '上海', '广州', '深圳', '成都', '杭州', '南京', '重庆', '西安', '武汉', '四川', '天津', '苏州', '长沙', '郑州', '东莞', '青岛', '沈阳', '宁波', '昆明']
                city = '本地'
                for name in city_names:
                    if name in last_user_msg:
                        city = name
                        break
                
                # 尝试调用AI模型生成天气回复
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
                                    {"role": "system", "content": f"你是一个天气预报助手。用户询问{city}的天气。请以JSON格式回复，包含以下字段：type(固定为weather), city(城市名), temperature(温度如\\"25-32°C\\"), description(天气描述如\\"晴朗\\"), icon(天气图标如☀️/☁️/🌧️), humidity(湿度如\\"45%\\"), wind(风向风力), visibility(能见度), tips(建议)。只返回JSON，不要其他文字。"},
                                    {"role": "user", "content": last_user_msg}
                                ],
                                max_tokens=300,
                                temperature=0.7
                            )
                            ai_reply = response.choices[0].message.content.strip()
                        except Exception as e:
                            print(f"AI天气调用失败: {e}")
                
                if ai_reply:
                    try:
                        parsed = json.loads(ai_reply)
                        if isinstance(parsed, dict) and parsed.get('type') == 'weather':
                            return ai_reply
                    except:
                        pass
                
                # AI失败则返回模拟天气卡片
                weather_data = {
                    'type': 'weather',
                    'city': city,
                    'temperature': '22-30°C',
                    'description': '晴朗转多云',
                    'icon': '⛅',
                    'humidity': '45%-65%',
                    'wind': '东北风 2-3级',
                    'visibility': '10km',
                    'tips': '适合出行，建议随身携带防晒用品'
                }
                return json.dumps(weather_data)
            
            # 非天气查询：尝试调用AI模型
            if employee.get('model_engine_id'):
                engine = ModelEngineRepository.get_engine_by_id(employee['model_engine_id'])
                if engine and engine.get('api_key') and engine.get('base_url'):
                    try:
                        from openai import OpenAI
                        client = OpenAI(api_key=engine['api_key'], base_url=engine['base_url'])
                        
                        # 构建对话历史
                        system_prompt = f"你是{employee['name']}，一个智能AI助手。"
                        if skill_names:
                            system_prompt += f"你的技能包括：{', '.join(skill_names)}。"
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
                        print(f"AI调用失败: {e}")
            
            # 没有模型引擎或AI调用失败时，尝试使用技能prompt生成回复
            for skill in skills:
                if skill.get('prompt') and skill.get('data_table'):
                    reply = f"关于您的问题「{last_user_msg}」，我已收到。我的技能「{skill['name']}」可以帮助您处理相关数据查询，请提供更多具体信息。"
                    return reply
            
            # 最后的兜底回复
            templates = [
                f"您好！我是{employee['name']}，已收到您的消息。",
                f"收到您的咨询，我来为您分析处理。",
                f"好的，我正在分析您的问题，请稍候...",
                f"感谢您的提问！我已记录您的问题，正在为您查询相关信息。"
            ]
            return random.choice(templates)
            
        except Exception as e:
            print(f"生成数字员工回复失败: {e}")
            return None"""

content = content[:idx] + new_method + content[next_def:]

with open("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/models/conversation.py", "w", encoding="utf-8") as f:
    f.write(content)

print("OK: generate_employee_reply rewritten with AI integration")
