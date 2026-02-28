#!/usr/bin/env python3
"""
基金行情推送脚本 - 通过Feishu直接推送
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from fund_tracker import FundTracker
from datetime import datetime
import time

def generate_compact_report() -> str:
    """生成简洁的基金行情报告"""
    tracker = FundTracker()
    summary = tracker.get_today_summary(use_mock=True)  # 使用模拟数据
    
    # 构建简洁报告
    report = []
    
    # 标题
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    report.append(f"📈 **【基金行情速递】** {now}")
    report.append("")
    
    # 统计概览
    total = summary['total_funds']
    up = summary['up_count']
    down = summary['down_count']
    flat = summary['flat_count']
    
    report.append(f"📊 **今日概览**")
    report.append(f"• 监控基金：{total}只")
    report.append(f"• 🟢 上涨：{up}只")
    report.append(f"• 🔴 下跌：{down}只")
    report.append(f"• ⚪ 平盘：{flat}只")
    report.append("")
    
    # 涨跌榜（取前3名）
    sorted_funds = sorted(summary['details'], key=lambda x: x['change_percent'], reverse=True)
    
    report.append("🏆 **涨幅榜 TOP3**")
    for i, fund in enumerate(sorted_funds[:3]):
        change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
        report.append(f"{i+1}. **{fund['name']}** {change} ({fund['category']})")
    report.append("")
    
    report.append("📉 **跌幅榜 TOP3**")
    for i, fund in enumerate(sorted_funds[-3:]):
        change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
        report.append(f"{i+1}. **{fund['name']}** {change} ({fund['category']})")
    report.append("")
    
    # 热门基金表现
    report.append("🔥 **热门基金表现**")
    hot_funds = [f for f in summary['details'] if f['category'] == '热门基金']
    
    # 只显示涨跌明显的
    significant = sorted(hot_funds, key=lambda x: abs(x['change_percent']), reverse=True)[:5]
    
    for fund in significant:
        change = fund['change_percent']
        if change > 1:
            icon = "🟢"
        elif change < -1:
            icon = "🔴"
        else:
            icon = "⚪"
        
        change_str = f"+{change}%" if change > 0 else f"{change}%"
        report.append(f"{icon} **{fund['name']}** {change_str}")
    
    report.append("")
    
    # 市场情绪
    if up > down * 1.5:
        sentiment = "😊 偏乐观"
    elif down > up * 1.5:
        sentiment = "😐 偏谨慎"
    else:
        sentiment = "😐 震荡整理"
    
    report.append(f"💡 **市场情绪**：{sentiment}")
    
    # 数据来源说明
    if summary.get('data_source') == 'mock':
        report.append("")
        report.append("_💾 数据来源：模拟数据（仅供测试）_")
    
    return "\n".join(report)

def generate_detailed_report() -> str:
    """生成详细报告"""
    tracker = FundTracker()
    summary = tracker.get_today_summary(use_mock=True)
    return tracker.generate_report(summary, format_type='text')

def save_report_to_file(report: str, filename: str = None):
    """保存报告到文件"""
    if not filename:
        today = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"fund_push_{today}.txt"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ 报告已保存到: {filename}")

def main():
    """主函数"""
    print("🚀 生成基金行情推送...")
    
    # 生成简洁报告（适合聊天推送）
    compact_report = generate_compact_report()
    
    # 生成详细报告（保存到文件）
    detailed_report = generate_detailed_report()
    save_report_to_file(detailed_report)
    
    # 打印简洁报告（这个会显示在对话中）
    print("\n" + "=" * 50)
    print("📤 推送内容预览:")
    print("=" * 50)
    print(compact_report)
    print("=" * 50)
    
    # 保存推送内容
    push_filename = f"push_content_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
    with open(push_filename, 'w', encoding='utf-8') as f:
        f.write(compact_report)
    
    print(f"\n📁 推送内容已保存到: {push_filename}")
    print("\n🎯 推送方式:")
    print("   1. 手动复制上面的内容发送")
    print("   2. 设置定时任务自动运行")
    print("   3. 我每天定时在这个对话中推送给你")

def setup_daily_push():
    """设置每日推送定时任务"""
    cron_content = """# 基金行情每日推送（通过Feishu对话）
# 工作日早上9:30推送
30 9 * * 1-5 cd /root/.openclaw/workspace && python3 push_fund_report.py >> /var/log/fund_push.log 2>&1 && echo "✅ 基金行情已推送"

# 工作日收盘后3:30推送
30 15 * * 1-5 cd /root/.openclaw/workspace && python3 push_fund_report.py >> /var/log/fund_push.log 2>&1 && echo "✅ 收盘行情已推送"

# 每日中午12:00简报
0 12 * * 1-5 cd /root/.openclaw/workspace && python3 push_fund_report.py >> /var/log/fund_midday.log 2>&1
"""
    
    print("📅 每日推送定时任务配置:")
    print("=" * 60)
    print(cron_content)
    print("=" * 60)
    print("使用方法:")
    print("1. 执行: crontab -e")
    print("2. 粘贴上面的内容")
    print("3. 保存退出")
    print("4. 我会每天定时推送行情到这个对话")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_daily_push()
    else:
        main()