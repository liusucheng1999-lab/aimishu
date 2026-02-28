#!/bin/bash

# 基金行情机器人一键设置脚本

echo "🚀 基金行情机器人设置脚本"
echo "=========================================="

# 检查Python环境
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python版本: $python_version"

# 检查依赖
echo "📦 检查依赖..."
pip3 list | grep -E "requests|schedule" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "安装依赖..."
    pip3 install requests schedule --quiet
    echo "✅ 依赖安装完成"
fi

# 显示配置说明
echo ""
echo "🔧 配置说明:"
echo "=========================================="
echo "1. 飞书机器人设置:"
echo "   - 打开飞书，创建一个群"
echo "   - 群设置 → 群机器人 → 添加机器人"
echo "   - 选择'自定义机器人'"
echo "   - 设置机器人名称: '基金行情助手'"
echo "   - 复制webhook地址"
echo ""
echo "2. 配置webhook地址:"
echo "   方法A: 设置环境变量"
echo "     export FEISHU_WEBHOOK_URL='你的webhook地址'"
echo ""
echo "   方法B: 直接修改配置文件"
echo "     编辑 fund_config.py 中的 FEISHU_WEBHOOK_URL"
echo ""

# 测试当前配置
echo "📊 当前配置状态:"
python3 -c "
from fund_config import config
config.print_config()
"

# 创建运行脚本
echo ""
echo "📁 创建运行脚本..."
cat > /root/.openclaw/workspace/run_fund_bot.py << 'EOF'
#!/usr/bin/env python3
"""
基金行情机器人运行脚本
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from fund_bot import main

if __name__ == "__main__":
    print("开始运行基金行情机器人...")
    main()
EOF

chmod +x /root/.openclaw/workspace/run_fund_bot.py

# 创建定时任务配置
echo ""
echo "📅 定时任务配置:"
echo "=========================================="
cat > /tmp/fund_cron.txt << 'EOF'
# 基金行情每日推送
# 工作日早上9:30推送（股市开盘后）
30 9 * * 1-5 cd /root/.openclaw/workspace && python3 run_fund_bot.py >> /var/log/fund_bot.log 2>&1

# 工作日收盘后推送（下午3:30）
30 15 * * 1-5 cd /root/.openclaw/workspace && python3 run_fund_bot.py >> /var/log/fund_bot.log 2>&1

# 周末测试（周六早上10点）
0 10 * * 6 cd /root/.openclaw/workspace && python3 run_fund_bot.py >> /var/log/fund_bot.log 2>&1

# 每天生成报告（凌晨1点）
0 1 * * * cd /root/.openclaw/workspace && python3 fund_tracker.py >> /var/log/fund_report.log 2>&1
EOF

cat /tmp/fund_cron.txt

echo ""
echo "🎯 使用说明:"
echo "=========================================="
echo "1. 手动测试:"
echo "   cd /root/.openclaw/workspace"
echo "   python3 fund_tracker.py           # 查看行情"
echo "   python3 run_fund_bot.py           # 测试推送"
echo ""
echo "2. 设置定时任务:"
echo "   crontab -e                        # 编辑定时任务"
echo "   粘贴上面的定时任务配置"
echo "   crontab -l                        # 查看定时任务"
echo ""
echo "3. 查看日志:"
echo "   tail -f /var/log/fund_bot.log"
echo "   tail -f /var/log/fund_report.log"
echo ""
echo "4. 更新基金列表:"
echo "   编辑 fund_config.py 中的 MONITOR_FUNDS"
echo ""
echo "✅ 设置完成！请先配置飞书机器人webhook地址"

# 创建日志目录
mkdir -p /var/log/fund/
echo "📁 日志目录: /var/log/fund/"
echo "=========================================="