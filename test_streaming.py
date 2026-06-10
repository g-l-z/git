from openai import OpenAI

def test_streaming():
    try:
        client = OpenAI(
            api_key='sk-aigc-cbbc3e91219cf6f169312c44eefd7bb2ff62266f',
            base_url='https://aigc-api.aitoolcore.com/api/v1'
        )
        
        print("正在测试流式输出...")
        
        stream = client.chat.completions.create(
            model='deepseek-v3',
            messages=[{"role": "user", "content": "Hello"}],
            stream=True,
            max_tokens=50
        )
        
        full_response = ""
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                full_response += content
                print(f"收到: {content}", end='', flush=True)
        
        print(f"\n\n完整响应: {full_response}")
        return True
    except Exception as e:
        print(f"流式输出失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_streaming()
