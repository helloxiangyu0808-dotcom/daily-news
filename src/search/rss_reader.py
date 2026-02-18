import feedparser
import time
import hashlib
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

class RSSReader:
    """RSS阅读器，用于获取新闻源"""

    # 中文科技、财经类RSS源
    DEFAULT_FEEDS = {
        'tech': [
            'https://www.ithome.com/rss/',
            'https://feed.iplaysoft.com/',
            'https://www.leiphone.com/rss/',
            'https://sspai.com/feed',
            'https://www.geekpark.net/rss',
            'https://www.pingwest.com/feed/',
            'https://www.36kr.com/feed',
            'https://www.techweb.com.cn/rss/focus.xml',
            'https://www.cnbeta.com/backend.php',
            'https://www.52pojie.cn/forum.php?mod=rss&auth=0'
        ],
        'finance': [
            'https://finance.sina.com.cn/stock/jsy/rollnews.xml',
            'https://rss.cnfol.com/stock.xml',
            'https://www.eastmoney.com/rss/news.xml',
            'https://www.yicai.com/rss/',
            'https://wallstreetcn.com/rss',
            'https://www.10jqka.com.cn/rss/',
            'https://www.jrj.com.cn/rss/'
        ]
    }

    def __init__(self, feeds: Dict[str, List[str]] = None):
        """初始化RSS阅读器

        Args:
            feeds: 自定义RSS源字典，格式为{'tech': [...], 'finance': [...]}
        """
        self.feeds = feeds or self.DEFAULT_FEEDS
        self.processed_urls = set()  # 用于去重

    def parse_feed(self, url: str, category: str) -> List[Dict]:
        """解析单个RSS源

        Args:
            url: RSS源URL
            category: 分类（tech/finance）

        Returns:
            文章列表
        """
        articles = []
        try:
            logger.info(f"正在解析RSS源: {url}")
            feed = feedparser.parse(url)

            if feed.bozo:
                logger.warning(f"RSS解析警告: {url}")

            for entry in feed.entries:
                article = self._parse_entry(entry, category)
                if article:
                    articles.append(article)

            logger.info(f"从 {url} 获取到 {len(articles)} 篇文章")

        except Exception as e:
            logger.error(f"解析RSS源失败 {url}: {e}")

        return articles

    def _parse_entry(self, entry, category: str) -> Optional[Dict]:
        """解析单个文章条目

        Args:
            entry: feedparser的entry对象
            category: 分类

        Returns:
            文章字典或None
        """
        try:
            # 提取基本信息
            title = entry.get('title', '')
            link = entry.get('link', '')

            # 跳过已处理的URL
            if link in self.processed_urls:
                return None

            # 提取发布时间
            published = self._get_published_time(entry)
            if not published:
                published = datetime.now()

            # 提取摘要
            summary = entry.get('summary', '')
            if not summary and hasattr(entry, 'description'):
                summary = entry.description

            # 清理HTML标签
            summary = self._clean_html(summary)

            # 生成唯一ID
            article_id = hashlib.md5(f"{title}{link}".encode()).hexdigest()

            article = {
                'id': article_id,
                'title': title,
                'link': link,
                'summary': summary[:500] + '...' if len(summary) > 500 else summary,
                'published': published,
                'category': category,
                'source': self._get_source_name(link),
                'author': entry.get('author', ''),
                'tags': [tag.term for tag in entry.get('tags', [])] if hasattr(entry, 'tags') else []
            }

            self.processed_urls.add(link)
            return article

        except Exception as e:
            logger.error(f"解析文章条目失败: {e}")
            return None

    def _get_published_time(self, entry) -> Optional[datetime]:
        """提取发布时间"""
        time_fields = ['published_parsed', 'updated_parsed', 'created_parsed']

        for field in time_fields:
            if hasattr(entry, field):
                time_struct = getattr(entry, field)
                if time_struct:
                    return datetime.fromtimestamp(time.mktime(time_struct))

        return None

    def _clean_html(self, html: str) -> str:
        """清理HTML标签"""
        from bs4 import BeautifulSoup

        if not html:
            return ''

        soup = BeautifulSoup(html, 'html.parser')
        return soup.get_text(strip=True)

    def _get_source_name(self, url: str) -> str:
        """从URL提取来源名称"""
        domain = urlparse(url).netloc
        return domain.replace('www.', '')

    def filter_by_keywords(self, articles: List[Dict], keywords: List[str]) -> List[Dict]:
        """根据关键词过滤文章

        Args:
            articles: 文章列表
            keywords: 关键词列表

        Returns:
            过滤后的文章列表
        """
        if not keywords:
            return articles

        filtered = []
        for article in articles:
            # 在标题和摘要中搜索关键词
            text = f"{article['title']} {article['summary']}".lower()

            # 检查是否包含任一关键词
            if any(keyword.lower() in text for keyword in keywords):
                filtered.append(article)

        logger.info(f"关键词过滤后剩余 {len(filtered)} 篇文章")
        return filtered

    def filter_by_time(self, articles: List[Dict], hours: int = 24) -> List[Dict]:
        """根据时间范围过滤文章

        Args:
            articles: 文章列表
            hours: 时间范围（小时）

        Returns:
            过滤后的文章列表
        """
        if not hours:
            return articles

        cutoff_time = datetime.now() - timedelta(hours=hours)
        filtered = [
            article for article in articles
            if article['published'] and article['published'] > cutoff_time
        ]

        logger.info(f"时间过滤后剩余 {len(filtered)} 篇文章")
        return filtered

    def get_all_articles(self, categories: List[str] = None, keywords: List[str] = None, hours: int = 24) -> List[Dict]:
        """获取所有文章

        Args:
            categories: 分类列表，如['tech', 'finance']，None表示全部
            keywords: 关键词列表
            hours: 时间范围（小时）

        Returns:
            文章列表，按发布时间倒序排列
        """
        all_articles = []

        # 确定要处理的分类
        if not categories:
            categories = list(self.feeds.keys())

        # 遍历所有分类和RSS源
        for category in categories:
            if category not in self.feeds:
                logger.warning(f"未知的分类: {category}")
                continue

            for feed_url in self.feeds[category]:
                articles = self.parse_feed(feed_url, category)
                all_articles.extend(articles)

                # 避免请求过快
                time.sleep(0.5)

        # 应用过滤
        if keywords:
            all_articles = self.filter_by_keywords(all_articles, keywords)

        if hours:
            all_articles = self.filter_by_time(all_articles, hours)

        # 按发布时间倒序排列
        all_articles.sort(key=lambda x: x['published'], reverse=True)

        logger.info(f"总计获取 {len(all_articles)} 篇文章")
        return all_articles