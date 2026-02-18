from typing import List, Dict, Optional
import logging
from datetime import datetime
from .rss_reader import RSSReader

logger = logging.getLogger(__name__)

class NewsSearcher:
    """新闻搜索器，整合多个搜索源"""

    def __init__(self, config: dict = None):
        """初始化新闻搜索器

        Args:
            config: 配置字典
        """
        self.config = config or {}
        self.rss_reader = RSSReader()

        # 设置日志
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

    def search(self, keywords: List[str] = None, categories: List[str] = None, hours: int = 24) -> List[Dict]:
        """搜索新闻

        Args:
            keywords: 搜索关键词列表
            categories: 分类列表（tech/finance）
            hours: 时间范围（小时）

        Returns:
            新闻文章列表
        """
        logger.info(f"开始搜索新闻，关键词: {keywords}, 分类: {categories}, 时间范围: {hours}小时")

        # 使用RSS获取文章
        articles = self.rss_reader.get_all_articles(
            categories=categories,
            keywords=keywords,
            hours=hours
        )

        # 去重（基于标题相似度）
        articles = self._remove_duplicates(articles)

        # 限制数量
        max_articles = self.config.get('max_articles', 50)
        if len(articles) > max_articles:
            articles = articles[:max_articles]
            logger.info(f"限制文章数量为 {max_articles}")

        logger.info(f"搜索完成，共获取 {len(articles)} 篇文章")
        return articles

    def _remove_duplicates(self, articles: List[Dict]) -> List[Dict]:
        """基于标题相似度去重

        Args:
            articles: 文章列表

        Returns:
            去重后的文章列表
        """
        unique_articles = []
        seen_titles = set()

        for article in articles:
            # 简化标题用于比较
            simplified_title = self._simplify_title(article['title'])

            if simplified_title not in seen_titles:
                seen_titles.add(simplified_title)
                unique_articles.append(article)

        removed_count = len(articles) - len(unique_articles)
        if removed_count > 0:
            logger.info(f"去重: 移除了 {removed_count} 篇重复文章")

        return unique_articles

    def _simplify_title(self, title: str) -> str:
        """简化标题用于去重比较

        Args:
            title: 原始标题

        Returns:
            简化后的标题
        """
        import re

        # 移除特殊字符和数字
        title = re.sub(r'[^\u4e00-\u9fa5a-zA-Z]', '', title)

        # 移除常见后缀
        title = re.sub(r'(重磅|突发|快讯|原创|独家|图|视频|直播)$', '', title)

        # 截取前20个字符
        return title[:20]

    def get_categories(self) -> List[str]:
        """获取可用的分类列表

        Returns:
            分类列表
        """
        return list(self.rss_reader.feeds.keys())

    def get_statistics(self, articles: List[Dict]) -> Dict:
        """获取文章统计信息

        Args:
            articles: 文章列表

        Returns:
            统计信息字典
        """
        if not articles:
            return {}

        # 按分类统计
        categories = {}
        for article in articles:
            cat = article.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1

        # 按来源统计
        sources = {}
        for article in articles:
            src = article.get('source', 'unknown')
            sources[src] = sources.get(src, 0) + 1

        # 时间分布
        time_dist = {
            'morning': 0,  # 6-12
            'afternoon': 0,  # 12-18
            'evening': 0,  # 18-24
            'night': 0  # 0-6
        }

        for article in articles:
            if article.get('published'):
                hour = article['published'].hour
                if 6 <= hour < 12:
                    time_dist['morning'] += 1
                elif 12 <= hour < 18:
                    time_dist['afternoon'] += 1
                elif 18 <= hour < 24:
                    time_dist['evening'] += 1
                else:
                    time_dist['night'] += 1

        return {
            'total': len(articles),
            'categories': categories,
            'sources': sources,
            'time_distribution': time_dist,
            'date_range': {
                'start': min(a['published'] for a in articles if a.get('published')),
                'end': max(a['published'] for a in articles if a.get('published'))
            }
        }