from typing import List, Dict
from datetime import datetime
import re
import html
import logging

logger = logging.getLogger(__name__)

class ArticleFormatter:
    """文章格式化器"""

    def __init__(self, config: dict = None):
        """初始化格式化器

        Args:
            config: 配置字典
        """
        self.config = config or {}

    def format_articles(self, articles: List[Dict]) -> Dict:
        """格式化文章列表

        Args:
            articles: 原始文章列表

        Returns:
            格式化后的数据字典
        """
        if not articles:
            return {}

        # 按分类分组
        categorized = self._categorize_articles(articles)

        # 生成摘要
        summary = self._generate_summary(articles)

        # 格式化每篇文章
        formatted_articles = []
        for article in articles:
            formatted = self._format_article(article)
            if formatted:
                formatted_articles.append(formatted)

        return {
            'metadata': {
                'generated_at': datetime.now(),
                'total_articles': len(articles),
                'categories': list(categorized.keys()),
                'summary': summary
            },
            'articles': formatted_articles,
            'categorized': categorized
        }

    def _categorize_articles(self, articles: List[Dict]) -> Dict[str, List[Dict]]:
        """按分类分组文章

        Args:
            articles: 文章列表

        Returns:
            按分类分组的文章字典
        """
        categorized = {}
        for article in articles:
            category = article.get('category', 'unknown')
            if category not in categorized:
                categorized[category] = []
            categorized[category].append(article)
        return categorized

    def _generate_summary(self, articles: List[Dict]) -> Dict:
        """生成文章摘要统计

        Args:
            articles: 文章列表

        Returns:
            摘要统计信息
        """
        total = len(articles)
        if total == 0:
            return {}

        # 分类统计
        categories = {}
        sources = {}
        date_range = {
            'earliest': None,
            'latest': None
        }

        for article in articles:
            # 分类统计
            cat = article.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1

            # 来源统计
            src = article.get('source', 'unknown')
            sources[src] = sources.get(src, 0) + 1

            # 时间范围
            pub_date = article.get('published')
            if pub_date:
                if not date_range['earliest'] or pub_date < date_range['earliest']:
                    date_range['earliest'] = pub_date
                if not date_range['latest'] or pub_date > date_range['latest']:
                    date_range['latest'] = pub_date

        return {
            'total_articles': total,
            'categories': categories,
            'sources': sources,
            'date_range': date_range,
            'avg_articles_per_source': total / len(sources) if sources else 0
        }

    def _format_article(self, article: Dict) -> Dict:
        """格式化单篇文章

        Args:
            article: 原始文章字典

        Returns:
            格式化后的文章字典
        """
        try:
            # 清理标题
            title = self._clean_text(article.get('title', ''))

            # 清理摘要
            summary = self._clean_text(article.get('summary', ''))

            # 格式化时间
            published = article.get('published')
            if published:
                pub_str = self._format_datetime(published)
            else:
                pub_str = '未知时间'

            # 提取关键词
            keywords = self._extract_keywords(title, summary)

            # 计算阅读时间（粗略估计）
            reading_time = self._estimate_reading_time(summary)

            return {
                'id': article.get('id', ''),
                'title': title,
                'link': article.get('link', ''),
                'summary': summary,
                'published': published,
                'published_str': pub_str,
                'category': article.get('category', 'unknown'),
                'source': article.get('source', 'unknown'),
                'author': article.get('author', ''),
                'keywords': keywords,
                'reading_time': reading_time,
                'tags': article.get('tags', [])
            }

        except Exception as e:
            logger.error(f"格式化文章失败: {e}")
            return None

    def _clean_text(self, text: str) -> str:
        """清理文本内容

        Args:
            text: 原始文本

        Returns:
            清理后的文本
        """
        if not text:
            return ''

        # HTML解码
        text = html.unescape(text)

        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)

        # 移除特殊字符（保留中文、英文、数字、常用标点）
        text = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s.,!?;:"()\-<>/]', '', text)

        # 移除首尾空白
        text = text.strip()

        return text

    def _format_datetime(self, dt: datetime) -> str:
        """格式化日期时间

        Args:
            dt: datetime对象

        Returns:
            格式化字符串
        """
        now = datetime.now()
        diff = now - dt

        if diff.days > 0:
            if diff.days == 1:
                return f"昨天 {dt.strftime('%H:%M')}"
            elif diff.days < 7:
                return f"{diff.days}天前"
            else:
                return dt.strftime('%Y-%m-%d %H:%M')
        else:
            hours = diff.seconds // 3600
            if hours > 0:
                return f"{hours}小时前"
            else:
                minutes = diff.seconds // 60
                if minutes > 0:
                    return f"{minutes}分钟前"
                else:
                    return "刚刚"

    def _extract_keywords(self, title: str, summary: str) -> List[str]:
        """提取关键词（简单实现）

        Args:
            title: 标题
            summary: 摘要

        Returns:
            关键词列表
        """
        text = f"{title} {summary}"

        # 简单的关键词提取：提取长度在2-10之间的中文词汇
        keywords = re.findall(r'[\u4e00-\u9fa5]{2,10}', text)

        # 统计词频
        word_freq = {}
        for word in keywords:
            if len(word) >= 2:
                word_freq[word] = word_freq.get(word, 0) + 1

        # 返回频率最高的前10个词
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:10]]

    def _estimate_reading_time(self, text: str) -> int:
        """估算阅读时间

        Args:
            text: 文本内容

        Returns:
            阅读时间（分钟）
        """
        if not text:
            return 0

        # 中文阅读速度：约500字/分钟
        chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', text))
        minutes = chinese_chars / 500

        # 向上取整，最少1分钟
        return max(1, int(minutes) + (1 if minutes % 1 > 0.1 else 0))

    def group_by_date(self, articles: List[Dict]) -> Dict[str, List[Dict]]:
        """按日期分组文章

        Args:
            articles: 文章列表

        Returns:
            按日期分组的文章字典
        """
        grouped = {}
        for article in articles:
            if article.get('published'):
                date_key = article['published'].strftime('%Y-%m-%d')
                if date_key not in grouped:
                    grouped[date_key] = []
                grouped[date_key].append(article)
        return grouped

    def get_top_keywords(self, articles: List[Dict], top_k: int = 20) -> List[tuple]:
        """获取文章中的高频关键词

        Args:
            articles: 文章列表
            top_k: 返回前K个关键词

        Returns:
            (关键词, 频率) 列表
        """
        all_keywords = []
        for article in articles:
            keywords = article.get('keywords', [])
            all_keywords.extend(keywords)

        # 统计词频
        word_freq = {}
        for word in all_keywords:
            if len(word) >= 2:
                word_freq[word] = word_freq.get(word, 0) + 1

        # 排序并返回前K个
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return sorted_words[:top_k]