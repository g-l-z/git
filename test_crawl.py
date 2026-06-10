# -*- coding: utf-8 -*-
import httpx
from bs4 import BeautifulSoup
import json

# 测试采集百度新闻
def test_crawl():
    keyword = "西华大学"
    url = f"https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={keyword}"
    
    headers = {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "max-age=0",
        "Connection": "keep-alive",
        "Host": "www.baidu.com",
        "Referer": "https://www.baidu.com/",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36",
        "sec-ch-ua": "\"Chromium\";v=\"148\", \"Google Chrome\";v=\"148\", \"Not/A)Brand\";v=\"99\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\""
    }
    
    try:
        # 移除Accept-Encoding，让httpx自动处理压缩
        response = httpx.get(url, headers=headers, timeout=30)
        
        print(f"响应状态码: {response.status_code}")
        print(f"响应内容长度: {len(response.text)}")
        print(f"响应编码: {response.encoding}")
        
        # 保存HTML到文件以便分析
        with open('test_baidu.html', 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 尝试多种可能的class名称
        possible_classes = [
            'result-op c-container xpath-log new-pmd',
            'result-op c-container', 
            'c-container',
            'result',
            'news-item',
            'result-op'
        ]
        
        for class_name in possible_classes:
            items = soup.find_all('div', class_=class_name)
            print(f"class='{class_name}' 找到 {len(items)} 条结果")
        
        # 尝试查找所有h3标签
        h3_tags = soup.find_all('h3')
        print(f"找到 {len(h3_tags)} 个h3标签")
        
        # 打印前几个h3的内容
        for i, h3 in enumerate(h3_tags[:5]):
            print(f"\nH3 {i+1}: {h3.get_text(strip=True)[:100]}")
            print(f"H3 class: {h3.get('class')}")
        
        # 尝试查找所有a标签
        a_tags = soup.find_all('a', href=True)
        print(f"\n找到 {len(a_tags)} 个a标签")
        
        # 查找所有包含新闻的标签
        all_divs = soup.find_all('div')
        print(f"\n找到 {len(all_divs)} 个div标签")
        
        # 打印前几个div的class
        class_counts = {}
        for div in all_divs[:50]:
            cls = div.get('class')
            if cls:
                cls_str = str(cls)
                class_counts[cls_str] = class_counts.get(cls_str, 0) + 1
        
        print("\n前50个div的class统计:")
        for cls, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {cls}: {count}")
        
    except Exception as e:
        print(f"采集失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_crawl()