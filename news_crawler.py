"""
新闻爬虫模块
用于爬取气候变化与供应链相关的新闻报道
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import json
import os
from datetime import datetime, timedelta


class ClimateSupplyChainNewsCrawler:
    """气候供应链新闻爬虫"""
    
    def __init__(self, output_dir="./data/news"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
        })
        
    def search_google_news_rss(self, query, max_results=20):
        """
        通过Google News RSS获取新闻
        """
        print(f"正在搜索: {query}")
        
        # Google News RSS URL
        base_url = "https://news.google.com/rss/search"
        params = {
            'q': query,
            'hl': 'en-US',
            'gl': 'US',
            'ceid': 'US:en'
        }
        
        try:
            response = self.session.get(base_url, params=params, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                items = soup.find_all('item')[:max_results]
                
                news_list = []
                for item in items:
                    news_list.append({
                        'title': item.title.text if item.title else '',
                        'link': item.link.text if item.link else '',
                        'pub_date': item.pubDate.text if item.pubDate else '',
                        'source': item.source.text if item.source else '',
                        'description': BeautifulSoup(item.description.text, 'html.parser').get_text() if item.description else ''
                    })
                
                print(f"  ✓ 获取到 {len(news_list)} 条新闻")
                return news_list
            else:
                print(f"  ✗ 请求失败: HTTP {response.status_code}")
                return []
                
        except Exception as e:
            print(f"  ✗ 搜索异常: {e}")
            return []
    
    def fetch_freightwaves_articles(self):
        """
        爬取FreightWaves供应链新闻
        """
        print("\n正在爬取FreightWaves...")
        
        url = "https://www.freightwaves.com/news"
        
        try:
            response = self.session.get(url, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                articles = []
                # 查找文章卡片
                article_cards = soup.find_all('article', class_='post-card')[:10]
                
                for card in article_cards:
                    title_elem = card.find('h2') or card.find('h3')
                    link_elem = card.find('a')
                    
                    if title_elem and link_elem:
                        articles.append({
                            'title': title_elem.get_text(strip=True),
                            'link': link_elem.get('href', ''),
                            'source': 'FreightWaves'
                        })
                
                print(f"  ✓ 获取到 {len(articles)} 篇文章")
                return articles
            else:
                print(f"  ✗ 请求失败: HTTP {response.status_code}")
                return []
                
        except Exception as e:
            print(f"  ✗ 爬取异常: {e}")
            return []
    
    def fetch_supply_chain_dive(self):
        """
        爬取Supply Chain Dive新闻
        """
        print("\n正在爬取Supply Chain Dive...")
        
        url = "https://www.supplychaindive.com/topic/logistics/"
        
        try:
            response = self.session.get(url, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                articles = []
                # 查找文章列表
                article_items = soup.find_all('li', class_='row')[:10]
                
                for item in article_items:
                    title_elem = item.find('h3') or item.find('a', class_='feed__title')
                    link_elem = item.find('a')
                    
                    if title_elem:
                        articles.append({
                            'title': title_elem.get_text(strip=True),
                            'link': 'https://www.supplychaindive.com' + link_elem.get('href', '') if link_elem else '',
                            'source': 'Supply Chain Dive'
                        })
                
                print(f"  ✓ 获取到 {len(articles)} 篇文章")
                return articles
            else:
                print(f"  ✗ 请求失败: HTTP {response.status_code}")
                return []
                
        except Exception as e:
            print(f"  ✗ 爬取异常: {e}")
            return []
    
    def search_climate_supply_chain_news(self):
        """
        搜索气候变化供应链相关新闻
        """
        queries = [
            "extreme weather supply chain disruption",
            "climate change logistics impact",
            "hurricane port shutdown",
            "heatwave factory production",
            "flood supply chain cost",
            "drought shipping Rhine river"
        ]
        
        all_news = []
        
        for query in queries:
            news = self.search_google_news_rss(query, max_results=10)
            for item in news:
                item['search_query'] = query
            all_news.extend(news)
            time.sleep(2)  # 请求间隔
        
        return all_news
    
    def extract_article_content(self, url):
        """
        提取文章正文内容
        """
        try:
            response = self.session.get(url, timeout=30)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # 移除脚本和样式
                for script in soup(['script', 'style', 'nav', 'header', 'footer']):
                    script.decompose()
                
                # 尝试多种正文选择器
                content = None
                selectors = [
                    'article',
                    '.article-content',
                    '.post-content',
                    '.entry-content',
                    'main'
                ]
                
                for selector in selectors:
                    elem = soup.select_one(selector)
                    if elem:
                        content = elem.get_text(separator='\n', strip=True)
                        break
                
                if not content:
                    content = soup.get_text(separator='\n', strip=True)
                
                # 截取前2000字符
                return content[:2000] if content else ''
            
        except Exception as e:
            print(f"  ✗ 提取内容失败: {e}")
        
        return ''
    
    def analyze_news_keywords(self, news_list):
        """
        分析新闻关键词频率
        """
        keyword_categories = {
            'disaster_type': {
                'hurricane': 0, 'typhoon': 0, 'flood': 0, 'drought': 0,
                'heatwave': 0, 'storm': 0, 'wildfire': 0, 'earthquake': 0
            },
            'impact': {
                'disruption': 0, 'delay': 0, 'shortage': 0, 'cost': 0,
                'shutdown': 0, 'loss': 0, 'damage': 0
            },
            'industry': {
                'logistics': 0, 'shipping': 0, 'manufacturing': 0,
                'semiconductor': 0, 'automotive': 0, 'retail': 0, 'agriculture': 0
            },
            'region': {
                'china': 0, 'asia': 0, 'europe': 0, 'america': 0,
                'texas': 0, 'california': 0, 'germany': 0
            }
        }
        
        for news in news_list:
            text = (news.get('title', '') + ' ' + news.get('description', '')).lower()
            
            for category, keywords in keyword_categories.items():
                for keyword in keywords:
                    if keyword in text:
                        keyword_categories[category][keyword] += 1
        
        return keyword_categories
    
    def run(self):
        """
        执行完整的新闻爬取流程
        """
        print("=" * 60)
        print("气候供应链新闻爬虫")
        print("=" * 60)
        
        all_news = []
        
        # 1. Google News搜索
        google_news = self.search_climate_supply_chain_news()
        all_news.extend(google_news)
        
        # 2. FreightWaves
        fw_articles = self.fetch_freightwaves_articles()
        all_news.extend(fw_articles)
        
        # 3. Supply Chain Dive
        scd_articles = self.fetch_supply_chain_dive()
        all_news.extend(scd_articles)
        
        # 去重
        seen_titles = set()
        unique_news = []
        for news in all_news:
            title = news.get('title', '')
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        
        # 保存新闻数据
        if unique_news:
            df = pd.DataFrame(unique_news)
            df.to_csv(
                os.path.join(self.output_dir, "climate_supply_chain_news.csv"),
                index=False, encoding='utf-8-sig'
            )
            print(f"\n✓ 共收集 {len(unique_news)} 条新闻")
        
        # 关键词分析
        keyword_stats = self.analyze_news_keywords(unique_news)
        with open(os.path.join(self.output_dir, "keyword_analysis.json"), 'w', encoding='utf-8') as f:
            json.dump(keyword_stats, f, ensure_ascii=False, indent=2)
        print(f"✓ 关键词分析已保存")
        
        print("\n" + "=" * 60)
        print(f"新闻爬取完成! 数据保存在: {os.path.abspath(self.output_dir)}")
        print("=" * 60)
        
        return unique_news, keyword_stats


if __name__ == "__main__":
    crawler = ClimateSupplyChainNewsCrawler()
    crawler.run()
