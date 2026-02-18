#!/usr/bin/env python3
"""
Daily News Web 应用
提供浏览器访问的界面来配置和运行每日资讯搜索
"""

import os
import sys
import json
import threading
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_file
from flask_cors import CORS

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from main import DailyNews
from config.settings import Settings
import glob
import time

app = Flask(__name__)
app.secret_key = 'daily-news-secret-key-2024'
CORS(app)

# 全局变量存储搜索结果
search_results = {
    'status': 'idle',
    'message': '',
    'filename': None,
    'articles': [],
    'error': None
}

def get_daily_news():
    """获取DailyNews实例"""
    return DailyNews()

@app.route('/')
def index():
    """主页"""
    app_instance = get_daily_news()
    keywords = app_instance.settings.get_search_keywords()
    categories = app_instance.settings.get_search_categories()
    output_format = app_instance.settings.get_output_format()
    time_hours = app_instance.settings.get_time_range_hours()

    return render_template('index.html',
                         keywords=keywords,
                         categories=categories,
                         output_format=output_format,
                         time_hours=time_hours)

@app.route('/search', methods=['POST'])
def search():
    """执行搜索"""
    global search_results

    # 获取表单数据
    keywords = request.form.get('keywords', '').strip()
    categories = request.form.getlist('categories')
    output_format = request.form.get('output_format', 'html')
    time_hours = int(request.form.get('time_hours', 24))

    # 解析关键词
    if keywords:
        keyword_list = [k.strip() for k in keywords.split(',') if k.strip()]
    else:
        keyword_list = None

    # 更新搜索结果状态
    search_results['status'] = 'running'
    search_results['message'] = '正在搜索中...'
    search_results['filename'] = None
    search_results['articles'] = []
    search_results['error'] = None

    # 在新线程中执行搜索
    def run_search():
        try:
            app_instance = get_daily_news()
            filename = app_instance.run(
                keywords=keyword_list,
                categories=categories if categories else None,
                hours=time_hours,
                output_format=output_format
            )

            if filename:
                search_results['status'] = 'completed'
                search_results['message'] = '搜索完成！'
                search_results['filename'] = filename

                # 读取文章数据
                output_path = os.path.join(app_instance.settings.get_output_directory(), filename)
                if os.path.exists(output_path):
                    with open(output_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    search_results['content'] = content
            else:
                search_results['status'] = 'no_results'
                search_results['message'] = '未找到相关资讯'

        except Exception as e:
            search_results['status'] = 'error'
            search_results['message'] = f'搜索失败: {str(e)}'
            search_results['error'] = str(e)

    thread = threading.Thread(target=run_search)
    thread.start()

    return jsonify({'status': 'started', 'message': '搜索已启动'})

@app.route('/status')
def status():
    """获取搜索状态"""
    return jsonify(search_results)

@app.route('/config')
def config():
    """配置页面"""
    app_instance = get_daily_news()
    keywords = app_instance.settings.get_search_keywords()
    categories = app_instance.settings.get_search_categories()

    return render_template('config.html', keywords=keywords, categories=categories)

@app.route('/config/update', methods=['POST'])
def update_config():
    """更新配置"""
    try:
        app_instance = get_daily_news()

        # 更新关键词
        keywords = request.form.get('keywords', '').strip()
        if keywords:
            keyword_list = [k.strip() for k in keywords.split(',') if k.strip()]
            app_instance.settings.set('search.keywords', keyword_list)

        # 更新分类
        categories = request.form.getlist('categories')
        if categories:
            app_instance.settings.set('search.categories', categories)

        # 保存配置
        app_instance.settings.save_config()

        flash('配置已更新', 'success')
        return redirect(url_for('config'))

    except Exception as e:
        flash(f'更新配置失败: {str(e)}', 'error')
        return redirect(url_for('config'))

@app.route('/results')
def results():
    """查看结果页面"""
    return render_template('results.html', results=search_results)

@app.route('/download/<filename>')
def download(filename):
    """下载生成的文件"""
    app_instance = get_daily_news()
    output_dir = app_instance.settings.get_output_directory()
    file_path = os.path.join(output_dir, filename)

    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        flash('文件不存在', 'error')
        return redirect(url_for('results'))

@app.route('/preview/<filename>')
def preview(filename):
    """预览生成的HTML文件"""
    app_instance = get_daily_news()
    output_dir = app_instance.settings.get_output_directory()
    file_path = os.path.join(output_dir, filename)

    if os.path.exists(file_path) and filename.endswith('.html'):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    else:
        flash('文件不存在或不是HTML格式', 'error')
        return redirect(url_for('results'))

@app.route('/api/search', methods=['POST'])
def api_search():
    """API接口 - 执行搜索"""
    try:
        data = request.get_json()

        keywords = data.get('keywords', [])
        categories = data.get('categories', ['tech'])
        output_format = data.get('output_format', 'html')
        time_hours = data.get('time_hours', 24)

        app_instance = get_daily_news()
        filename = app_instance.run(
            keywords=keywords if keywords else None,
            categories=categories,
            hours=time_hours,
            output_format=output_format
        )

        if filename:
            return jsonify({
                'success': True,
                'filename': filename,
                'download_url': url_for('download', filename=filename),
                'preview_url': url_for('preview', filename=filename) if filename.endswith('.html') else None
            })
        else:
            return jsonify({
                'success': False,
                'message': '未找到相关资讯'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/config', methods=['GET'])
def api_get_config():
    """API接口 - 获取配置"""
    try:
        app_instance = get_daily_news()
        config = {
            'keywords': app_instance.settings.get_search_keywords(),
            'categories': app_instance.settings.get_search_categories(),
            'output_format': app_instance.settings.get_output_format(),
            'time_range_hours': app_instance.settings.get_time_range_hours(),
            'max_articles': app_instance.settings.get_max_articles(),
            'output_directory': app_instance.settings.get_output_directory()
        }
        return jsonify(config)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/config', methods=['POST'])
def api_update_config():
    """API接口 - 更新配置"""
    try:
        data = request.get_json()
        app_instance = get_daily_news()

        if 'keywords' in data:
            app_instance.settings.set('search.keywords', data['keywords'])

        if 'categories' in data:
            app_instance.settings.set('search.categories', data['categories'])

        if 'output_format' in data:
            app_instance.settings.set('output.format', data['output_format'])

        if 'time_range_hours' in data:
            app_instance.settings.set('search.time_range_hours', data['time_range_hours'])

        if 'max_articles' in data:
            app_instance.settings.set('search.max_articles', data['max_articles'])

        app_instance.settings.save_config()

        return jsonify({'success': True, 'message': '配置已更新'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api-test')
def api_test():
    """API测试页面"""
    return render_template('api_test.html')

@app.route('/api/rss-feeds', methods=['GET'])
def api_get_rss_feeds():
    """API接口 - 获取RSS源列表"""
    try:
        app_instance = get_daily_news()
        rss_feeds = {
            'tech': app_instance.settings.get_rss_feeds('tech'),
            'finance': app_instance.settings.get_rss_feeds('finance')
        }
        return jsonify(rss_feeds)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/files', methods=['GET'])
def api_get_files():
    """API接口 - 获取输出文件列表"""
    try:
        app_instance = get_daily_news()
        output_dir = app_instance.settings.get_output_directory()

        files = []
        pattern = os.path.join(output_dir, 'daily_news_*.html')

        for file_path in glob.glob(pattern):
            filename = os.path.basename(file_path)
            stat = os.stat(file_path)

            files.append({
                'name': filename,
                'size': format_file_size(stat.st_size),
                'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                'download_url': url_for('download', filename=filename),
                'preview_url': url_for('preview', filename=filename) if filename.endswith('.html') else None
            })

        # 按修改时间倒序排列
        files.sort(key=lambda x: x['modified'], reverse=True)

        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def format_file_size(size):
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"

def create_app():
    """创建Flask应用"""
    # 确保必要的目录存在
    os.makedirs('templates', exist_ok=True)
    os.makedirs('output', exist_ok=True)

    # 设置模板目录
    template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../templates')
    app.template_folder = template_dir

    return app

if __name__ == '__main__':
    print("=" * 50)
    print("Daily News Web 应用")
    print("=" * 50)
    print(f"访问地址: http://localhost:9000")
    print("=" * 50)

    # 使用waitress作为生产服务器
    from waitress import serve
    app = create_app()
    serve(app, host='0.0.0.0', port=9000)