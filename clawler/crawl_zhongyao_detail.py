import csv
import os
import time
import requests
from bs4 import BeautifulSoup


def fetch_zhongyao_detail(url):
    """爬取单个中药详情页，返回纯文本内容"""
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        )
    }
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    response.encoding = 'utf-8'

    soup = BeautifulSoup(response.text, 'html.parser')
    content_div = soup.find('div', class_='p_content')
    if content_div:
        # 获取纯文本内容，保留换行格式
        text = content_div.get_text(separator='\n', strip=True)
        return text
    return None


def main():
    csv_file = 'zhongyao_list.csv'
    output_dir = '中药'

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 读取中药列表
    with open(csv_file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        zhongyao_list = list(reader)

    total = len(zhongyao_list)
    print(f"共 {total} 个中药需要爬取")

    for idx, row in enumerate(zhongyao_list, 1):
        name = row['中药名称']
        url = row['链接']
        filename = os.path.join(output_dir, f"{name}.txt")

        # 跳过已存在的文件
        if os.path.exists(filename):
            print(f"[{idx}/{total}] {name} 已存在，跳过")
            continue

        try:
            detail = fetch_zhongyao_detail(url)
            if detail:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(detail)
                print(f"[{idx}/{total}] {name} 保存成功")
            else:
                print(f"[{idx}/{total}] {name} 未找到内容")
        except Exception as e:
            print(f"[{idx}/{total}] {name} 爬取失败: {e}")

        # 添加延迟，避免请求过快
        time.sleep(0.5)

    print("爬取完成！")


if __name__ == '__main__':
    main()
