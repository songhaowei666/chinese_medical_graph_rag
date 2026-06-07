import csv
import requests
from bs4 import BeautifulSoup


def fetch_fangji_list(url):
    """爬取中医百科方剂列表页面，返回方剂名称和链接"""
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

    # 中医百科的方剂列表在 class="p_content" 的 div 中
    # 每个方剂在 <ol> 或 <ul> 的 <li> 里的 <a> 标签中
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


def save_to_csv(data, filename='fangji_list.csv'):
    """将方剂数据保存为 CSV 文件"""
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(['方剂名称', '链接'])
        writer.writerows(data)
    print(f"共保存 {len(data)} 条方剂信息到 {filename}")


def main():
    url = 'https://zhongyibaike.com/wiki/%E4%B8%AD%E5%8C%BB%E6%96%B9%E5%89%82'
    print(f"正在爬取: {url}")
    fangji_list = fetch_fangji_list(url)
    save_to_csv(fangji_list)


if __name__ == '__main__':
    main()
