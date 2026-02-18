#!/bin/bash
# 停止Daily News Web服务

echo "正在停止Daily News Web服务..."

# 查找并杀死相关进程
pids=$(pgrep -f "python start_web" || true)

if [ -n "$pids" ]; then
    echo "找到进程: $pids"
    echo "$pids" | xargs kill -9 2>/dev/null
    echo "服务已停止"
else
    echo "没有找到相关进程"
fi

# 清理日志文件
if [ -f "web_prod.log" ]; then
    rm -f web_prod.log
    echo "已清理日志文件"
fi

if [ -f "web_dev.log" ]; then
    rm -f web_dev.log
    echo "已清理日志文件"
fi

echo "完成"