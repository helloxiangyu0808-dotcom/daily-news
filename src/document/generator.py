from typing import List, Dict
import os
from datetime import datetime
from jinja2 import Template
import logging
from .formatter import ArticleFormatter

logger = logging.getLogger(__name__)

class DocumentGenerator:
    """文档生成器，支持多种格式输出"""

    def __init__(self, output_dir: str = 'output', config: dict = None):
        """初始化文档生成器

        Args:
            output_dir: 输出目录
            config: 配置字典
        """
        self.output_dir = output_dir
        self.config = config or {}
        self.formatter = ArticleFormatter(config)

        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)

        # HTML模板
        self.html_template = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background-color: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            padding: 30px;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
        }
        h3 {
            color: #2c3e50;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        .article {
            border-left: 3px solid #3498db;
            padding-left: 15px;
            margin-bottom: 25px;
            background-color: #f8f9fa;
            padding: 15px;
            border-radius: 4px;
        }
        .article-header {
            display: flex;
            justify-content: space-between;
            align-items: start;
            margin-bottom: 10px;
        }
        .article-title {
            color: #2c3e50;
            text-decoration: none;
            font-size: 18px;
            font-weight: bold;
            flex: 1;
        }
        .article-title:hover {
            color: #3498db;
        }
        .article-meta {
            color: #7f8c8d;
            font-size: 14px;
            margin-top: 5px;
        }
        .article-summary {
            color: #555;
            margin-top: 10px;
            line-height: 1.5;
        }
        .article-tags {
            margin-top: 10px;
        }
        .tag {
            display: inline-block;
            background-color: #ecf0f1;
            color: #7f8c8d;
            padding: 2px 8px;
            border-radius: 3px;
            font-size: 12px;
            margin-right: 5px;
        }
        .stats {
            background-color: #ecf0f1;
            padding: 15px;
            border-radius: 4px;
            margin-bottom: 20px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 10px;
        }
        .stat-item {
            background-color: white;
            padding: 10px;
            border-radius: 4px;
            text-align: center;
        }
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #3498db;
        }
        .stat-label {
            color: #7f8c8d;
            font-size: 14px;
        }
        .keywords {
            margin-top: 20px;
            padding: 15px;
            background-color: #fff3cd;
            border-radius: 4px;
        }
        .keyword {
            display: inline-block;
            background-color: #ffc107;
            color: #856404;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 14px;
            margin: 2px;
        }
        .footer {
            text-align: center;
            color: #7f8c8d;
            font-size: 14px;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ecf0f1;
        }
        .category-section {
            margin-bottom: 30px;
        }
        .reading-time {
            color: #95a5a6;
            font-size: 12px;
        }
        @media (max-width: 600px) {
            body {
                padding: 10px;
            }
            .container {
                padding: 20px;
            }
            .article-header {
                flex-direction: column;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>

        {% if stats %}
        <div class="stats">
            <h2>📊 统计信息</h2>
            <div class="stats-grid">
                <div class="stat-item">
                    <div class="stat-value">{{ stats.total_articles }}</div>
                    <div class="stat-label">总文章数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{{ stats.categories|length }}</div>
                    <div class="stat-label">分类数</div>
                </div>
                <div class="stat-item">
                    <div class="stat-value">{{ stats.sources|length }}</div>
                    <div class="stat-label">来源数</div>
                </div>
            </div>
            {% if stats.date_range.earliest and stats.date_range.latest %}
            <p style="margin-top: 10px; color: #7f8c8d;">
                时间范围：{{ stats.date_range.earliest.strftime('%Y-%m-%d %H:%M') }} 至 {{ stats.date_range.latest.strftime('%Y-%m-%d %H:%M') }}
            </p>
            {% endif %}
        </div>
        {% endif %}

        {% if top_keywords %}
        <div class="keywords">
            <h2>🔑 热门关键词</h2>
            {% for keyword, count in top_keywords %}
            <span class="keyword">{{ keyword }} ({{ count }})</span>
            {% endfor %}
        </div>
        {% endif %}

        {% for category, articles in categorized.items() %}
        <div class="category-section">
            <h2>📰 {{ get_category_name(category) }} ({{ articles|length }}篇)</h2>
            {% for article in articles %}
            <div class="article">
                <div class="article-header">
                    <a href="{{ article.link }}" target="_blank" class="article-title">{{ article.title }}</a>
                </div>
                <div class="article-meta">
                    📅 {{ article.published_str }} |
                    🏷️ {{ article.source }} |
                    👤 {{ article.author or '未知' }} |
                    ⏱️ <span class="reading-time">约{{ article.reading_time }}分钟</span>
                </div>
                <div class="article-summary">
                    {{ article.summary }}
                </div>
                {% if article.tags %}
                <div class="article-tags">
                    {% for tag in article.tags %}
                    <span class="tag">{{ tag }}</span>
                    {% endfor %}
                </div>
                {% endif %}
            </div>
            {% endfor %}
        </div>
        {% endfor %}

        <div class="footer">
            <p>📄 由 Daily News 自动生成 | {{ generation_time }}</p>
            <p>💡 基于RSS源聚合，关键词筛选</p>
        </div>
    </div>
</body>
</html>
'''

    def _get_category_name(self, category: str) -> str:
        """获取分类中文名"""
        category_names = {
            'tech': '科技资讯',
            'finance': '财经新闻',
            'unknown': '其他'
        }
        return category_names.get(category, category)

    def generate_html(self, articles: List[Dict], output_file: str = None) -> str:
        """生成HTML文档

        Args:
            articles: 文章列表
            output_file: 输出文件名（可选）

        Returns:
            生成的HTML内容
        """
        logger.info(f"正在生成HTML文档，文章数: {len(articles)}")

        # 格式化文章
        formatted_data = self.formatter.format_articles(articles)

        # 获取热门关键词
        top_keywords = self.formatter.get_top_keywords(articles, 20)

        # 准备分类名称映射函数
        def get_category_name(category):
            return self._get_category_name(category)

        # 渲染模板
        template = Template(self.html_template)
        html_content = template.render(
            title=f"每日资讯 - {datetime.now().strftime('%Y年%m月%d日')}",
            stats=formatted_data.get('metadata', {}).get('summary'),
            categorized=formatted_data.get('categorized', {}),
            top_keywords=top_keywords,
            generation_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            get_category_name=get_category_name
        )

        # 保存文件
        if output_file:
            output_path = os.path.join(self.output_dir, output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f"HTML文档已保存: {output_path}")

        return html_content

    def generate_markdown(self, articles: List[Dict], output_file: str = None) -> str:
        """生成Markdown文档

        Args:
            articles: 文章列表
            output_file: 输出文件名（可选）

        Returns:
            生成的Markdown内容
        """
        logger.info(f"正在生成Markdown文档，文章数: {len(articles)}")

        # 格式化文章
        formatted_data = self.formatter.format_articles(articles)

        # 生成Markdown内容
        md_lines = []

        # 标题
        md_lines.append(f"# 每日资讯 - {datetime.now().strftime('%Y年%m月%d日')}\n")

        # 统计信息
        stats = formatted_data.get('metadata', {}).get('summary', {})
        if stats:
            md_lines.append("## 📊 统计信息\n")
            md_lines.append(f"- 总文章数: {stats.get('total_articles', 0)}")
            md_lines.append(f"- 分类数: {len(stats.get('categories', {}))}")
            md_lines.append(f"- 来源数: {len(stats.get('sources', {}))}")
            if stats.get('date_range', {}).get('earliest'):
                md_lines.append(f"- 时间范围: {stats['date_range']['earliest'].strftime('%Y-%m-%d %H:%M')} 至 {stats['date_range']['latest'].strftime('%Y-%m-%d %H:%M')}")
            md_lines.append("")

        # 热门关键词
        top_keywords = self.formatter.get_top_keywords(articles, 15)
        if top_keywords:
            md_lines.append("## 🔑 热门关键词\n")
            keywords_str = ", ".join([f"{kw}({cnt})" for kw, cnt in top_keywords])
            md_lines.append(f"{keywords_str}\n")

        # 按分类显示文章
        categorized = formatted_data.get('categorized', {})
        for category, category_articles in categorized.items():
            category_name = self._get_category_name(category)
            md_lines.append(f"## 📰 {category_name} ({len(category_articles)}篇)\n")

            for article in category_articles:
                md_lines.append(f"### [{article['title']}]({article['link']})")
                md_lines.append(f"📅 {article['published_str']} | 🏷️ {article['source']} | 👤 {article.get('author', '未知')} | ⏱️ 约{article['reading_time']}分钟")
                md_lines.append("")
                md_lines.append(f"{article['summary']}")
                md_lines.append("")

                if article.get('tags'):
                    tags_str = " ".join([f"`{tag}`" for tag in article['tags']])
                    md_lines.append(f"标签: {tags_str}")
                    md_lines.append("")

        # 页脚
        md_lines.append("---\n")
        md_lines.append(f"*📄 由 Daily News 自动生成 | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        md_lines.append("*💡 基于RSS源聚合，关键词筛选*")

        markdown_content = "\n".join(md_lines)

        # 保存文件
        if output_file:
            output_path = os.path.join(self.output_dir, output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            logger.info(f"Markdown文档已保存: {output_path}")

        return markdown_content

    def generate(self, articles: List[Dict], format: str = 'html', output_file: str = None) -> str:
        """生成指定格式的文档

        Args:
            articles: 文章列表
            format: 输出格式（html/markdown）
            output_file: 输出文件名

        Returns:
            生成的文档内容
        """
        if format.lower() == 'html':
            return self.generate_html(articles, output_file)
        elif format.lower() == 'markdown':
            return self.generate_markdown(articles, output_file)
        else:
            raise ValueError(f"不支持的格式: {format}")

    def get_default_filename(self, format: str = 'html') -> str:
        """获取默认文件名

        Args:
            format: 文件格式

        Returns:
            默认文件名
        """
        date_str = datetime.now().strftime('%Y%m%d')
        return f"daily_news_{date_str}.{format}"