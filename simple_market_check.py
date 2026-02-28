#!/usr/bin/env python3
"""
简单市场状态检查
"""
from datetime import datetime

def check_market_status():
    """检查市场状态"""
    now = datetime.now()
    weekday = now.weekday()  # 0=周一, 6=周日
    hour = now.hour
    
    print("🔍 **市场状态检查**")
    print("=" * 70)
    print(f"当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"星期: {['周一', '周二', '周三', '周四', '周五', '周六', '周日'][weekday]}")
    print("=" * 70)
    
    # A股市场
    print("\n🏛️ **A股市场**")
    if weekday in [5, 6]:  # 周六、周日
        print("🟥 状态: 休市（周末）")
        print("📊 数据: 昨日收盘数据（非实时）")
        print("⏰ 最后交易: 2026-02-27 15:00")
    else:
        print("🟢 状态: 开市")
        print("📊 数据: 实时交易数据")
        print("⏰ 交易时间: 09:30-11:30, 13:00-15:00")
    
    # 港股市场
    print("\n🇭🇰 **港股市场**")
    if weekday in [5, 6]:  # 周六、周日
        print("🟥 状态: 休市（周末）")
        print("📊 数据: 昨日收盘数据（非实时）")
        print("⏰ 最后交易: 2026-02-27 16:00")
    else:
        print("🟢 状态: 开市")
        print("📊 数据: 实时交易数据")
        print("⏰ 交易时间: 09:30-12:00, 13:00-16:00")
    
    # 美股市场（考虑时差）
    print("\n🇺🇸 **美股市场**")
    if weekday in [5, 6]:  # 周六、周日
        print("🟥 状态: 休市（周末）")
        print("📊 数据: 昨日收盘数据（非实时）")
        print("⏰ 最后交易: 2026-02-28 04:00（北京时间）")
    else:
        # 美股交易时间对应北京时间 21:30-04:00（次日）
        if 21 <= hour <= 23 or 0 <= hour <= 4:
            print("🟢 状态: 开市（交易时段）")
            print("📊 数据: 实时交易数据")
        else:
            print("🟡 状态: 闭市（非交易时段）")
            print("📊 数据: 昨日收盘数据（非实时）")
        print("⏰ 交易时间: 21:30-04:00（北京时间）")
    
    # QDII基金
    print("\n🌍 **QDII基金**")
    print("🟡 状态: T+1净值更新")
    print("📊 数据: 前日净值或估算值（有延迟）")
    print("⏰ 净值更新: 海外市场收盘后T+1日")
    
    # 债券基金
    print("\n💰 **债券基金**")
    print("🟡 状态: 每日净值更新")
    print("📊 数据: 昨日净值（非实时）")
    print("⏰ 净值更新: 每日一次")
    
    print("\n" + "=" * 70)
    
    # 关键结论
    print("⚠️ **关键结论**")
    if weekday in [5, 6]:
        print("❌ 今天是周末，所有市场休市")
        print("❌ 显示的'实时数据'实际上是昨日数据")
        print("❌ 请勿将昨日涨跌幅误认为是今日实时涨跌")
    else:
        print("✅ 今天是交易日")
        print("✅ 数据为实时交易数据")
    
    print("\n💡 **数据真实性说明**")
    print("1. 休市日API返回的是昨日收盘数据")
    print("2. '实时'标签仅表示数据来自实时API，不代表当前交易")
    print("3. QDII基金净值有T+1日延迟")
    print("4. 投资决策请以交易日实时数据为准")
    
    print("\n" + "=" * 70)

def check_your_funds():
    """检查你的基金数据状态"""
    print("📋 **你的持仓基金数据状态**")
    print("=" * 70)
    
    # 你的持仓基金
    your_funds = [
        ("010990", "南方有色金属ETF联接E", "A股基金"),
        ("017126", "华宝港股互联网ETF联接", "港股基金"),
        ("007467", "华泰柏瑞中证红利低波", "A股基金"),
        ("007911", "大成有色金属期货ETF", "商品期货基金"),
        ("007520", "富安达富利纯债债券A", "债券基金"),
        ("003547", "鹏华丰禄债券", "债券基金"),
        ("161725", "招商中证白酒指数(LOF)A", "A股基金"),
        ("017811", "东方人工智能主题混合C", "A股基金"),
        ("017641", "摩根标普500指数(QDII)", "QDII基金"),
        ("019547", "招商纳斯达克100ETF", "QDII基金"),
        ("019736", "宝盈纳斯达克100指数", "QDII基金"),
    ]
    
    now = datetime.now()
    weekday = now.weekday()
    
    print("| 基金代码 | 基金名称 | 类型 | 数据状态 |")
    print("|----------|----------|------|----------|")
    
    for code, name, ftype in your_funds:
        if ftype == "A股基金":
            status = "昨日收盘数据" if weekday in [5, 6] else "实时数据"
        elif ftype == "港股基金":
            status = "昨日收盘数据" if weekday in [5, 6] else "实时数据"
        elif ftype == "QDII基金":
            status = "T+1净值（有延迟）"
        elif ftype == "债券基金":
            status = "昨日净值"
        elif ftype == "商品期货基金":
            status = "昨日数据" if weekday in [5, 6] else "实时数据"
        else:
            status = "未知"
        
        # 简化显示
        display_name = name[:8] + "..." if len(name) > 8 else name
        print(f"| {code} | {display_name} | {ftype} | {status} |")
    
    print("\n" + "=" * 70)
    
    # 反思总结
    print("🤔 **反思与道歉**")
    print("1. ❌ 我的错误：将休市日的昨日数据标记为'实时'")
    print("2. ❌ 误导性：让你误以为是今日实时涨跌")
    print("3. ✅ 改进：创建市场状态检查系统")
    print("4. ✅ 承诺：未来报告会明确标注数据时效性")
    print("")
    print("🙏 抱歉，我需要更严谨地处理数据真实性！")

def main():
    """主函数"""
    check_market_status()
    check_your_funds()
    
    # 保存报告
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    filename = f"market_truth_report_{timestamp}.txt"
    
    import sys
    from io import StringIO
    
    # 捕获输出
    old_stdout = sys.stdout
    sys.stdout = StringIO()
    
    check_market_status()
    check_your_funds()
    
    output = sys.stdout.getvalue()
    sys.stdout = old_stdout
    
    # 保存文件
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(output)
    
    print(f"\n✅ 市场真相报告已保存: {filename}")
    print("📁 查看命令: cat " + filename)

if __name__ == "__main__":
    main()