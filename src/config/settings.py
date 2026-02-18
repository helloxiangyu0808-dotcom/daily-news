import yaml
import os
from typing import Dict, List, Any
from pathlib import Path

class Settings:
    """配置管理类"""

    DEFAULT_CONFIG = {
        'search': {
            'keywords': ['人工智能', 'AI', '机器学习', '深度学习', '科技', '互联网'],
            'categories': ['tech', 'finance'],
            'time_range_hours': 24,
            'max_articles': 50
        },
        'sources': {
            'tech': [
                'https://www.ithome.com/rss/',
                'https://feed.iplaysoft.com/',
                'https://www.leiphone.com/rss/',
                'https://sspai.com/feed',
                'https://www.geekpark.net/rss',
                'https://www.pingwest.com/feed/',
                'https://www.36kr.com/feed',
                'https://www.techweb.com.cn/rss/focus.xml',
                'https://www.cnbeta.com/backend.php'
            ],
            'finance': [
                'https://finance.sina.com.cn/stock/jsy/rollnews.xml',
                'https://rss.cnfol.com/stock.xml',
                'https://www.eastmoney.com/rss/news.xml',
                'https://www.yicai.com/rss/',
                'https://wallstreetcn.com/rss'
            ]
        },
        'output': {
            'format': 'html',
            'directory': 'output',
            'filename_template': 'daily_news_{date}',
            'include_summary': True,
            'group_by_category': True
        },
        'formatting': {
            'max_summary_length': 500,
            'reading_speed': 500,  # 中文字符/分钟
            'date_format': '%Y-%m-%d %H:%M'
        }
    }

    def __init__(self, config_path: str = None):
        """初始化配置

        Args:
            config_path: 配置文件路径
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config = self.load_config()

    def _get_default_config_path(self) -> str:
        """获取默认配置文件路径"""
        # 首先查找项目目录下的config.yaml
        project_config = os.path.join(os.path.dirname(__file__), '../../config/config.yaml')
        if os.path.exists(project_config):
            return project_config

        # 其次查找用户主目录下的.daily-news/config.yaml
        home_config = os.path.join(Path.home(), '.daily-news/config.yaml')
        if os.path.exists(home_config):
            return home_config

        # 返回项目目录作为默认
        return project_config

    def load_config(self) -> Dict[str, Any]:
        """加载配置文件

        Returns:
            配置字典
        """
        # 如果配置文件存在，则加载它
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f)
                # 合并默认配置和用户配置
                return self._merge_config(self.DEFAULT_CONFIG, user_config)
            except Exception as e:
                print(f"加载配置文件失败: {e}，使用默认配置")
                return self.DEFAULT_CONFIG.copy()
        else:
            # 创建默认配置文件
            self.save_config(self.DEFAULT_CONFIG)
            return self.DEFAULT_CONFIG.copy()

    def save_config(self, config: Dict[str, Any] = None):
        """保存配置到文件

        Args:
            config: 配置字典，如果为None则使用当前配置
        """
        if config is None:
            config = self.config

        # 确保目录存在
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)

        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, allow_unicode=True, default_flow_style=False, indent=2)
            print(f"配置已保存到: {self.config_path}")
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def _merge_config(self, default: Dict, user: Dict) -> Dict:
        """合并默认配置和用户配置

        Args:
            default: 默认配置
            user: 用户配置

        Returns:
            合并后的配置
        """
        if not user:
            return default

        merged = default.copy()

        for key, value in user.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                merged[key] = self._merge_config(merged[key], value)
            else:
                merged[key] = value

        return merged

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值

        Args:
            key: 配置键，支持点分隔（如 'search.keywords'）
            default: 默认值

        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any):
        """设置配置值

        Args:
            key: 配置键，支持点分隔
            value: 配置值
        """
        keys = key.split('.')
        config = self.config

        # 遍历到倒数第二个键
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        # 设置最终值
        config[keys[-1]] = value

    def get_search_keywords(self) -> List[str]:
        """获取搜索关键词"""
        return self.get('search.keywords', [])

    def get_search_categories(self) -> List[str]:
        """获取搜索分类"""
        return self.get('search.categories', ['tech'])

    def get_time_range_hours(self) -> int:
        """获取时间范围（小时）"""
        return self.get('search.time_range_hours', 24)

    def get_max_articles(self) -> int:
        """获取最大文章数"""
        return self.get('search.max_articles', 50)

    def get_output_format(self) -> str:
        """获取输出格式"""
        return self.get('output.format', 'html')

    def get_output_directory(self) -> str:
        """获取输出目录"""
        return self.get('output.directory', 'output')

    def get_filename_template(self) -> str:
        """获取文件名模板"""
        return self.get('output.filename_template', 'daily_news_{date}')

    def get_rss_feeds(self, category: str = None) -> List[str]:
        """获取RSS源列表

        Args:
            category: 分类，如果为None则返回所有

        Returns:
            RSS源列表
        """
        if category:
            return self.get(f'sources.{category}', [])
        else:
            # 返回所有RSS源
            all_feeds = []
            sources = self.get('sources', {})
            for feeds in sources.values():
                all_feeds.extend(feeds)
            return all_feeds

    def add_keyword(self, keyword: str):
        """添加搜索关键词

        Args:
            keyword: 关键词
        """
        keywords = self.get_search_keywords()
        if keyword not in keywords:
            keywords.append(keyword)
            self.set('search.keywords', keywords)
            self.save_config()

    def remove_keyword(self, keyword: str):
        """移除搜索关键词

        Args:
            keyword: 关键词
        """
        keywords = self.get_search_keywords()
        if keyword in keywords:
            keywords.remove(keyword)
            self.set('search.keywords', keywords)
            self.save_config()

    def add_rss_feed(self, url: str, category: str):
        """添加RSS源

        Args:
            url: RSS源URL
            category: 分类
        """
        feeds = self.get_rss_feeds(category)
        if url not in feeds:
            feeds.append(url)
            self.set(f'sources.{category}', feeds)
            self.save_config()

    def create_sample_config(self):
        """创建示例配置文件"""
        sample_config = {
            'search': {
                'keywords': [
                    '人工智能',
                    'AI',
                    '机器学习',
                    '深度学习',
                    '区块链',
                    '元宇宙',
                    '自动驾驶',
                    '新能源',
                    '股市',
                    '基金',
                    '理财',
                    '投资'
                ],
                'categories': ['tech', 'finance'],
                'time_range_hours': 24,
                'max_articles': 50
            },
            'sources': {
                'tech': [
                    'https://www.ithome.com/rss/',
                    'https://feed.iplaysoft.com/',
                    'https://www.leiphone.com/rss/',
                    'https://sspai.com/feed',
                    'https://www.geekpark.net/rss'
                ],
                'finance': [
                    'https://finance.sina.com.cn/stock/jsy/rollnews.xml',
                    'https://www.yicai.com/rss/',
                    'https://wallstreetcn.com/rss'
                ]
            },
            'output': {
                'format': 'html',  # html, markdown
                'directory': 'output',
                'filename_template': 'daily_news_{date}',
                'include_summary': True
            }
        }

        self.save_config(sample_config)
        print(f"示例配置已创建: {self.config_path}")

    def __str__(self) -> str:
        """字符串表示"""
        return yaml.dump(self.config, allow_unicode=True, default_flow_style=False, indent=2)

    def print_config(self):
        """打印当前配置"""
        print("当前配置:")
        print(str(self))