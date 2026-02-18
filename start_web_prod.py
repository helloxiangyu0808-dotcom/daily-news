#!/usr/bin/env python3
"""
Daily News Web 生产环境启动脚本
使用Waitress作为WSGI服务器
"""

import sys
import os
from pathlib import Path

# 添加src目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir / 'src'))

from web_app import create_app
from waitress import serve

if __name__ == '__main__':
    print("=" * 60)
    print("Daily News Web 应用")
    print("=" * 60)
    print("🌐 Web界面地址: http://localhost:9000")
    print("📖 API文档地址: http://localhost:9000/api-test")
    print("🔧 配置页面地址: http://localhost:9000/config")
    print("=" * 60)
    print("按 Ctrl+C 停止服务")
    print("=" * 60)

    try:
        app = create_app()

        # 使用Waitress作为生产服务器
        serve(
            app,
            host='0.0.0.0',
            port=9000,
            threads=4,
            url_scheme='http',
            ident='DailyNews/1.0'
        )
    except KeyboardInterrupt:
        print("\n正在关闭服务...")
        print("服务已停止。再见！")