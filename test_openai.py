import asyncio
import sys
from openai import OpenAI

async def test_openai_connection():
    try:
        client = OpenAI(
            api_key='sk-aigc-cbbc3e91219cf6f169312c44eefd7bb2ff62266f',
            base_url='https://aigc-api.aitoolcore.com/api/v1'
        )
        
        print("正在测试连接...")
        
        response = client.chat.completions.create(
            model='deepseek-v3',
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=10
        )
        
        content = response.choices[0].message.content.strip()
        # 使用 utf-8 输出
        sys.stdout.buffer.write(f"连接成功! 响应: {content}\n".encode('utf-8'))
        return True
    except Exception as e:
        print(f"连接失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_openai_connection())
