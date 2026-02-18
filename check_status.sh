#!/bin/bash
# Daily News 状态检查脚本

echo "=== Daily News 状态检查 ==="
echo

# 检查端口
echo "🔍 检查端口状态:"
if netstat -an | grep -q ":9000.*LISTEN"; then
    echo "✅ 端口9000正在监听"
else
    echo "❌ 端口9000未在监听"
fi
echo

# 检查进程
echo "🔍 检查进程状态:"
if pgrep -f "python start_web" > /dev/null; then
    echo "✅ Web服务进程正在运行"
    echo "   进程ID: $(pgrep -f "python start_web" | tr '\n' ' ')"
else
    echo "❌ Web服务进程未运行"
fi
echo

# 检查服务响应
echo "🔍 检查服务响应:"
if curl -s -o /dev/null -w "%{http_code}" http://localhost:9000 | grep -q "200"; then
    echo "✅ Web服务响应正常"
else
    echo "❌ Web服务响应异常"
fi
echo

# 检查最近生成的文件
echo "📁 最近生成的文件:"
if ls output/daily_news_*.html 2>/dev/null | tail -3 | head -3; then
    echo
else
    echo "暂无输出文件"
fi

echo "=== 检查完成 ==="