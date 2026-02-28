#!/bin/bash

# 基金分析系统自动Git推送脚本
# 每次生成新报告后自动推送到GitHub仓库

echo "🚀 开始自动Git推送流程..."
echo "========================================"

# 进入工作目录
cd /root/.openclaw/workspace

# 1. 添加所有更改
echo "📁 添加文件更改..."
git add .

# 2. 检查是否有更改
if git diff-index --quiet HEAD --; then
    echo "✅ 没有需要提交的更改"
    exit 0
fi

# 3. 生成提交信息
COMMIT_TIME=$(date '+%Y-%m-%d %H:%M:%S')
COMMIT_MSG="自动更新：基金报告 ${COMMIT_TIME}

更新内容：
- 📊 最新基金数据分析
- 📈 技术指标更新
- 💰 投资建议调整
- 📋 报告文件生成

系统状态：
- 数据源：东方财富、Sina财经
- 分析模型：技术分析+基本面
- 报告类型：完整分析+专业建议

更新时间: ${COMMIT_TIME}"

# 4. 提交更改
echo "📝 提交更改..."
git commit -m "$COMMIT_MSG"

# 5. 推送到GitHub
echo "🚀 推送到GitHub仓库..."
if git push origin main; then
    echo "🎉 推送成功！"
    echo "📊 仓库地址: https://github.com/liusucheng1999-lab/aimishu"
    echo "🕐 更新时间: ${COMMIT_TIME}"
else
    echo "❌ 推送失败，请检查网络或权限"
    exit 1
fi

echo "========================================"
echo "✅ 自动Git推送完成"