import requests
from bs4 import BeautifulSoup
import re
import time

# 全國法規資料庫的搜尋與法條頁面 URL
SEARCH_URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx"
LAW_CONTENT_BASE = "https://law.moj.gov.tw"

def search_law(keyword):
    """
    搜尋法規，例如：刑法第277條、民法第193條 等
    keyword: str，例如 "刑法第277條"
    返回可能的法規連結列表
    """
    # 模擬瀏覽器 headers
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
    }
    
    # 網站搜尋參數
    payload = {
        "keyWord": keyword
    }
    
    session = requests.Session()
    response = session.post(SEARCH_URL, data=payload, headers=headers)
    
    if response.status_code != 200:
        return None, "搜尋請求失敗"
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 找到搜尋結果的表格
    results = []
    table = soup.find("table", class_="law-table")
    if not table:
        return None, "找不到搜尋結果（可能關鍵字無符合）"
    
    rows = table.find_all("tr")[1:]  # 跳過表頭
    
    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 4:
            continue
        
        law_name_td = cols[1]
        article_td = cols[2]
        
        law_link = law_name_td.find("a")
        if not law_link:
            continue
            
        law_title = law_link.get_text(strip=True)
        law_url = LAW_CONTENT_BASE + law_link['href']
        
        article_text = article_td.get_text(strip=True)
        
        # 簡單比對是否包含目標條號
        if re.search(keyword.replace("第", "").replace("條", ".*條"), article_text, re.IGNORECASE):
            results.append({
                "law_title": law_title,
                "article": article_text,
                "url": law_url
            })
    
    return results, session

def get_law_article_content(url, session):
    """
    進入法條頁面，提取目標條文的完整內容
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    response = session.get(url, headers=headers)
    if response.status_code != 200:
        return "無法取得法條內容"
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # 法條內容通常在 class="row" 的 div 內
    content_divs = soup.find_all("div", class_="row")
    article_texts = []
    
    for div in content_divs:
        text = div.get_text(strip=True)
        if text and "第" in text and "條" in text:
            article_texts.append(text)
    
    return "\n\n".join(article_texts)

def search_and_get_article(keyword):
    """
    主函數：輸入如「刑法第277條」，輸出法條內容
    """
    print(f"正在搜尋：{keyword}")
    results, session = search_law(keyword)
    
    if not results:
        print("找不到相關法條")
        return None
    
    # 取第一筆最相關結果
    target = results[0]
    print(f"找到法規：{target['law_title']}")
    print(f"條文摘要：{target['article']}")
    print(f"網址：{target['url']}")
    
    content = get_law_article_content(target['url'], session)
    print("\n=== 法條內容 ===")
    print(content)
    
    return content

# ======================
# 使用範例
# ======================
if __name__ == "__main__":
    keywords = [
        "刑法第277條",
        "民法第193條",
        "道路交通管理處罰條例第33條"
    ]
    
    for kw in keywords:
        search_and_get_article(kw)
        print("\n" + "="*60 + "\n")
        time.sleep(1)  # 禮貌延遲
