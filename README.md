# Daily News - 每日资讯聚合工具

基于RSS源自动搜索、聚合和整理每日资讯，支持关键词筛选和多种输出格式。

## 功能特点

- 🚀 **自动聚合**：从多个RSS源自动获取最新资讯
- 🔍 **关键词筛选**：根据关键词智能筛选相关文章
- 📊 **分类管理**：支持科技、财经等多个分类
- 🎨 **精美输出**：生成美观的HTML或Markdown文档
- ⚡ **高效去重**：基于标题相似度自动去重
- 📈 **统计信息**：提供详细的统计和关键词分析
- 🔧 **灵活配置**：支持配置文件自定义各项参数

## 安装

1. 克隆或下载项目
2. 安装依赖：
```bash
pip install -r requirements.txt
```

## 使用方法

### 🌐 Web界面（推荐）
```bash
# 启动Web服务
python start_web_prod.py

# 访问地址
http://localhost:8080
```

Web界面功能：
- 📍 可视化搜索界面
- ⚙️ 配置管理
- 📊 结果查看和下载
- 🔌 API测试工具

### 命令行模式

```bash
# 使用默认配置搜索资讯
cd daily-news
python src/main.py

# 指定关键词搜索
python src/main.py -k "人工智能,区块链,元宇宙"

# 指定分类搜索
python src/main.py --categories tech,finance

# 指定时间范围（小时）
python src/main.py --hours 12

# 指定输出格式
python src/main.py -f markdown
```

### 交互模式

```bash
# 进入交互模式
python src/main.py -i
```

### 配置文件

```bash
# 创建示例配置文件
python src/main.py --init-config

# 使用指定配置文件
python src/main.py -c /path/to/config.yaml
```

## 配置说明

编辑 `config/config.yaml` 文件：

```yaml
search:
  keywords:  # 搜索关键词列表
    - "人工智能"
    - "AI"
    - "机器学习"
  categories:  # 搜索分类
    - "tech"
    - "finance"
  time_range_hours: 24  # 时间范围（小时）
  max_articles: 50  # 最大文章数

sources:  # RSS源配置
  tech:  # 科技类RSS源
    - "https://www.ithome.com/rss/"
    - "https://www.leiphone.com/rss/"
  finance:  # 财经类RSS源
    - "https://finance.sina.com.cn/stock/jsy/rollnews.xml"
    - "https://www.yicai.com/rss/"

output:
  format: "html"  # 输出格式（html/markdown）
  directory: "output"  # 输出目录
  filename_template: "daily_news_{date}"  # 文件名模板
```

## 支持的RSS源

### 科技资讯
- ithome
- 雷锋网
- 少数派
- 极客公园
- 品玩
- 36氪
-  techweb
- cnBeta

### 财经新闻
- 新浪财经
- 东方财富
- 第一财经
- 华尔街见闻

## 输出示例

生成的HTML文档包含：
- 📊 统计信息（总文章数、分类数、来源数）
- 🔑 热门关键词云
- 📰 按分类分组的文章列表
- ⏱️ 预计阅读时间
- 🏷️ 文章标签

## 高级功能

### 自定义RSS源

在配置文件中添加：

```yaml
sources:
  mycategory:  # 自定义分类
    - "https://example.com/rss.xml"
```

### 程序化使用

```python
from src.main import DailyNews

# 初始化应用
app = DailyNews()

# 搜索资讯
filename = app.run(
    keywords=["人工智能", "区块链"],
    categories=["tech"],
    hours=24,
    output_format="html"
)

print(f"文档已生成: {filename}")
```

## 日志

程序运行日志保存在 `daily_news.log` 文件中。

## 注意事项

1. RSS源可能会变更，如遇到解析失败请检查源地址
2. 建议使用虚拟环境安装依赖
3. 生成的文档默认保存在 `output/` 目录

## 更新日志

### v1.0.0
- ✨ 初始版本发布
- 支持RSS源聚合
- 支持关键词筛选
- 支持HTML和Markdown输出
- 支持配置文件
- 支持交互模式

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 支持

如有问题，请查看日志文件或提交Issue。