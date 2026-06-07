import csv
import requests
from bs4 import BeautifulSoup


def fetch_zhongyao_list(url):
    """爬取中医百科中药大全页面，返回中药名称和链接"""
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

    # 中药列表在 class="p_content" 的 div 中
    # 每个中药在 <ol> 或 <ul> 的 <li> 里的 <a> 标签中
    results = []
    content_div = soup.find('div', class_='p_content')
    if content_div:
        for list_tag in content_div.find_all(['ol', 'ul']):
            for li in list_tag.find_all('li'):
                a_tag = li.find('a', href=True)
                if a_tag:
                    href = a_tag['href']
                    # 筛选指向 /wiki/ 的链接
                    if href.startswith('/wiki/'):
                        name = a_tag.get_text(strip=True)
                        if name:
                            full_url = 'https://zhongyibaike.com' + href
                            results.append((name, full_url))

    # 去重并保持顺序
    seen = set()
    unique_results = []
    for name, link in results:
        if link not in seen:
            seen.add(link)
            unique_results.append((name, link))

    return unique_results


def save_to_csv(data, filename='zhongyao_list.csv'):
    """将中药数据保存为 CSV 文件"""
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['中药名称', '链接'])
        writer.writerows(data)
    print(f"共保存 {len(data)} 条中药信息到 {filename}")


def main():
    url = 'https://zhongyibaike.com/wiki/%E4%B8%AD%E8%8D%AF%E5%A4%A7%E5%85%A8'
    print(f"正在爬取: {url}")
    zhongyao_list = fetch_zhongyao_list(url)
    save_to_csv(zhongyao_list)


if __name__ == '__main__':
    main()
