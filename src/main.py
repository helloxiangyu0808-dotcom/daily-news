#!/usr/bin/env python3
"""
Daily News - 每日资讯聚合工具

基于RSS源自动搜索、聚合和整理每日资讯，支持关键词筛选和多种输出格式。
"""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from search.news_searcher import NewsSearcher
from document.generator import DocumentGenerator
from config.settings import Settings

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('daily_news.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class DailyNews:
    """每日资讯主类"""

    def __init__(self, config_path: str = None):
        """初始化

        Args:
            config_path: 配置文件路径
        """
        self.settings = Settings(config_path)
        self.searcher = NewsSearcher(self.settings.config)
        self.generator = DocumentGenerator(
            output_dir=self.settings.get_output_directory(),
            config=self.settings.config
        )

    def run(self, keywords: list = None, categories: list = None, hours: int = None, output_format: str = None):
        """运行每日资讯搜索和生成

        Args:
            keywords: 搜索关键词列表
            categories: 分类列表
            hours: 时间范围（小时）
            output_format: 输出格式

        Returns:
            生成的文件路径
        """
        start_time = datetime.now()
        logger.info("开始执行每日资讯任务")

        try:
            # 使用配置或参数
            search_keywords = keywords or self.settings.get_search_keywords()
            search_categories = categories or self.settings.get_search_categories()
            time_hours = hours or self.settings.get_time_range_hours()
            output_fmt = output_format or self.settings.get_output_format()

            logger.info(f"搜索配置 - 关键词: {search_keywords}, 分类: {search_categories}, 时间范围: {time_hours}小时")

            # 1. 搜索文章
            logger.info("正在搜索文章...")
            articles = self.searcher.search(
                keywords=search_keywords,
                categories=search_categories,
                hours=time_hours
            )

            if not articles:
                logger.warning("未找到任何文章")
                return None

            # 2. 生成文档
            logger.info("正在生成文档...")
            filename = self.generator.get_default_filename(output_fmt)
            content = self.generator.generate(
                articles=articles,
                format=output_fmt,
                output_file=filename
            )

            # 3. 显示统计信息
            stats = self.searcher.get_statistics(articles)
            logger.info(f"任务完成 - 总计: {stats['total']} 篇文章, 分类: {list(stats['categories'].keys())}")

            end_time = datetime.now()
            logger.info(f"总耗时: {(end_time - start_time).total_seconds():.2f} 秒")

            return filename

        except Exception as e:
            logger.error(f"执行任务失败: {e}")
            raise

    def interactive_mode(self):
        """交互模式"""
        print("=== Daily News 交互模式 ===")
        print("1. 搜索资讯")
        print("2. 配置管理")
        print("3. 查看统计")
        print("4. 退出")

        while True:
            choice = input("\n请选择操作 (1-4): ").strip()

            if choice == '1':
                self._interactive_search()
            elif choice == '2':
                self._interactive_config()
            elif choice == '3':
                self._show_statistics()
            elif choice == '4':
                print("感谢使用，再见！")
                break
            else:
                print("无效选择，请重试")

    def _interactive_search(self):
        """交互式搜索"""
        print("\n=== 搜索设置 ===")

        # 关键词
        current_keywords = self.settings.get_search_keywords()
        print(f"当前关键词: {', '.join(current_keywords)}")
        keywords_input = input("输入新的关键词（用逗号分隔，直接回车使用当前关键词）: ").strip()
        if keywords_input:
            keywords = [k.strip() for k in keywords_input.split(',') if k.strip()]
        else:
            keywords = current_keywords

        # 分类
        categories = self.settings.get_search_categories()
        print(f"当前分类: {', '.join(categories)}")

        # 时间范围
        hours = input("时间范围（小时，默认24）: ").strip()
        hours = int(hours) if hours else 24

        # 输出格式
        output_format = input("输出格式（html/markdown，默认html）: ").strip()
        output_format = output_format if output_format in ['html', 'markdown'] else 'html'

        print("\n正在搜索...")
        filename = self.run(
            keywords=keywords,
            categories=categories,
            hours=hours,
            output_format=output_format
        )

        if filename:
            print(f"\n✅ 文档已生成: {filename}")
            output_path = os.path.join(self.settings.get_output_directory(), filename)
            print(f"完整路径: {os.path.abspath(output_path)}")

    def _interactive_config(self):
        """交互式配置管理"""
        print("\n=== 配置管理 ===")
        print("1. 查看当前配置")
        print("2. 添加关键词")
        print("3. 删除关键词")
        print("4. 重置为默认配置")
        print("5. 返回主菜单")

        choice = input("\n请选择操作 (1-5): ").strip()

        if choice == '1':
            self.settings.print_config()
        elif choice == '2':
            keyword = input("输入要添加的关键词: ").strip()
            if keyword:
                self.settings.add_keyword(keyword)
                print(f"已添加关键词: {keyword}")
        elif choice == '3':
            keyword = input("输入要删除的关键词: ").strip()
            if keyword:
                self.settings.remove_keyword(keyword)
                print(f"已删除关键词: {keyword}")
        elif choice == '4':
            confirm = input("确定要重置配置吗？(y/n): ").strip().lower()
            if confirm == 'y':
                self.settings.save_config(self.settings.DEFAULT_CONFIG)
                print("配置已重置为默认值")
        elif choice == '5':
            return

    def _show_statistics(self):
        """显示统计信息"""
        print("\n=== 统计信息 ===")
        print("功能开发中...")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Daily News - 每日资讯聚合工具')
    parser.add_argument('-c', '--config', help='配置文件路径')
    parser.add_argument('-k', '--keywords', help='搜索关键词（逗号分隔）')
    parser.add_argument('--categories', help='分类（逗号分隔，如tech,finance）')
    parser.add_argument('--hours', type=int, help='时间范围（小时）')
    parser.add_argument('-f', '--format', choices=['html', 'markdown'], help='输出格式')
    parser.add_argument('-i', '--interactive', action='store_true', help='交互模式')
    parser.add_argument('--init-config', action='store_true', help='创建示例配置文件')

    args = parser.parse_args()

    # 初始化应用
    app = DailyNews(args.config)

    # 处理特殊命令
    if args.init_config:
        app.settings.create_sample_config()
        return

    # 交互模式
    if args.interactive:
        app.interactive_mode()
        return

    # 解析参数
    keywords = None
    if args.keywords:
        keywords = [k.strip() for k in args.keywords.split(',') if k.strip()]

    categories = None
    if args.categories:
        categories = [c.strip() for c in args.categories.split(',') if c.strip()]

    # 运行
    try:
        filename = app.run(
            keywords=keywords,
            categories=categories,
            hours=args.hours,
            output_format=args.format
        )

        if filename:
            print(f"\n✅ 文档生成成功: {filename}")
            output_path = os.path.join(app.settings.get_output_directory(), filename)
            print(f"📁 完整路径: {os.path.abspath(output_path)}")
        else:
            print("\n⚠️  未找到相关资讯")

    except KeyboardInterrupt:
        print("\n\n操作被用户中断")
        sys.exit(1)
    except Exception as e:
        logger.error(f"程序执行失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    import os
    main()