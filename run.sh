#!/bin/bash
# Daily News 运行脚本

# 激活虚拟环境
source venv/bin/activate

# 运行主程序
python src/main.py "$@"

# 退出虚拟环境
deactivate