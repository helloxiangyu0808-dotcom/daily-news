# Daily News Web 界面使用说明

## 🌐 启动Web界面

### 开发环境（带调试模式）
```bash
# 激活虚拟环境
source venv/bin/activate

# 启动开发服务器
python start_web.py
```

### 生产环境（推荐）
```bash
# 激活虚拟环境
source venv/bin/activate

# 启动生产服务器
python start_web_prod.py
```

## 📍 访问地址

- **主界面**: http://localhost:5000
- **配置页面**: http://localhost:5000/config
- **结果页面**: http://localhost:5000/results
- **API测试**: http://localhost:5000/api-test

## 🎯 功能介绍

### 1. 搜索资讯（首页）
- 输入关键词（支持多个，用逗号分隔）
- 选择搜索分类（科技资讯、财经新闻）
- 选择输出格式（HTML或Markdown）
- 选择时间范围（6小时到72小时）
- 实时显示搜索进度和结果

### 2. 配置管理
- 编辑搜索关键词列表
- 设置默认搜索分类
- 保存配置到文件

### 3. 查看结果
- 预览生成的HTML文档
- 下载生成的文件
- 查看历史文件列表

### 4. API测试
- 测试API接口
- 查看请求和响应数据
- 调试API调用

## 🔌 API接口

### 搜索接口
```
POST /api/search
Content-Type: application/json

{
    "keywords": ["人工智能", "AI"],
    "categories": ["tech"],
    "output_format": "html",
    "time_hours": 24
}
```

### 获取配置
```
GET /api/config
```

### 更新配置
```
POST /api/config
Content-Type: application/json

{
    "keywords": ["人工智能", "区块链"],
    "categories": ["tech", "finance"],
    "output_format": "html",
    "time_range_hours": 24
}
```

### 获取文件列表
```
GET /api/files
```

### 获取RSS源列表
```
GET /api/rss-feeds
```

## 🔧 自定义配置

### 修改监听地址和端口
编辑 `start_web_prod.py`：
```python
serve(
    app,
    host='0.0.0.0',    # 修改为需要的地址
    port=5000,         # 修改为需要的端口
    ...
)
```

### 添加更多RSS源
编辑 `config/config.yaml` 文件，在对应分类下添加RSS源URL。

## 🚀 高级用法

### 使用Nginx反向代理（推荐）
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 使用systemd创建服务
创建 `/etc/systemd/system/dailynews.service`：
```ini
[Unit]
Description=Daily News Web Service
After=network.target

[Service]
Type=simple
User=your-user
WorkingDirectory=/path/to/daily-news
ExecStart=/path/to/venv/bin/python start_web_prod.py
Restart=always

[Install]
WantedBy=multi-user.target
```

然后运行：
```bash
sudo systemctl enable dailynews
sudo systemctl start dailynews
```

## 📋 注意事项

1. **端口占用**：确保5000端口未被其他程序占用
2. **防火墙**：如果使用云服务器，请开放对应端口
3. **RSS源**：部分RSS源可能需要更新，如遇解析失败请检查源地址
4. **性能**：建议使用生产环境启动脚本，性能更好

## 🛠️ 故障排除

### 端口被占用
```bash
# 查看端口占用
lsof -i :5000

# 使用其他端口
python start_web_prod.py  # 修改脚本中的端口
```

### 权限问题
```bash
# 确保脚本有执行权限
chmod +x start_web.py start_web_prod.py
```

### 依赖问题
```bash
# 重新安装依赖
pip install -r requirements.txt
```

## 📞 支持

如有问题，请查看日志文件或提交Issue。Web界面的日志会显示在控制台中。"}