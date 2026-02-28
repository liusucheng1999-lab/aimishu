#!/usr/bin/env python3
"""
批量添加主包的基金持仓
"""
import json
from datetime import datetime

# 主包的基金持仓列表
my_funds = {
    # 国内基金
    "010990": "南方有色金属ETF联接E",
    "017126": "华宝港股互联网ETF联接",
    "007467": "华泰柏瑞中证红利低波",
    "007911": "大成有色金属期货ETF",
    "007520": "富安达富利纯债债券A",
    "003547": "鹏华丰禄债券",
    "161725": "招商中证白酒指数(LOF)A",
    "017811": "东方人工智能主题混合C",
    
    # QDII基金（海外）
    "017641": "摩根标普500指数(QDII)",
    "019547": "招商纳斯达克100ETF",
    "019736": "宝盈纳斯达克100指数",
    
    # 原油基金（可能）
    "160723": "嘉实原油(QDII-LOF-FOF)",
}

def add_all_funds():
    """添加所有基金到配置"""
    # 加载现有配置
    try:
        with open('personal_funds_config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
    except:
        config = {
            "personal_funds": {},
            "push_config": {
                "include_personal": True,
                "include_popular": True,
                "max_funds_per_push": 25,
                "sort_by": "change"
            },
            "last_updated": ""
        }
    
    # 添加基金
    added_count = 0
    for code, name in my_funds.items():
        if code not in config["personal_funds"]:
            config["personal_funds"][code] = name
            added_count += 1
            print(f"✅ 添加: {code} - {name}")
    
    config["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 保存配置
    with open('personal_funds_config.json', 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    
    print(f"\n🎯 添加完成:")
    print(f"   新增基金: {added_count} 只")
    print(f"   总持仓数: {len(config['personal_funds'])} 只")
    print(f"   配置已保存: personal_funds_config.json")
    
    # 显示基金分类
    print("\n📊 基金分类:")
    
    # 按类型分类
    fund_types = {
        "行业/主题ETF": ["010990", "017126", "007467", "161725", "017811"],
        "商品/期货ETF": ["007911", "160723"],
        "债券基金": ["007520", "003547"],
        "海外指数(QDII)": ["017641", "019547", "019736"],
    }
    
    for fund_type, codes in fund_types.items():
        count = sum(1 for code in codes if code in config["personal_funds"])
        if count > 0:
            print(f"  • {fund_type}: {count} 只")

def test_funds():
    """测试基金数据获取"""
    print("🔍 测试基金数据获取...")
    
    from real_fund_tracker import RealFundTracker
    tracker = RealFundTracker()
    
    test_codes = ["161725", "010990", "017126", "003547"]
    
    for code in test_codes:
        data = tracker.get_real_time_data(code)
        if data:
            change = data.get('estimate_change', data.get('change_percent', 0))
            icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
            real_marker = "🌐" if data.get('is_real') else "💾"
            print(f"  {real_marker}{icon} {data['name'][:20]:20} {change:+.2f}%")
        else:
            print(f"  ❌ {code}: 获取失败")

def create_push_schedule():
    """创建推送时间表"""
    schedule = """# 个人基金持仓推送时间表
# 交易日推送安排

# 早上开盘后 (9:45)
45 9 * * 1-5 cd /root/.openclaw/workspace && python3 personal_fund_pusher.py >> /var/log/personal_fund_am.log 2>&1

# 午间休市前 (11:30)
30 11 * * 1-5 cd /root/.openclaw/workspace && python3 personal_fund_pusher.py >> /var/log/personal_fund_noon.log 2>&1

# 下午开盘后 (14:15)
15 14 * * 1-5 cd /root/.openclaw/workspace && python3 personal_fund_pusher.py >> /var/log/personal_fund_pm.log 2>&1

# 收盘后总结 (15:15)
15 15 * * 1-5 cd /root/.openclaw/workspace && python3 personal_fund_pusher.py >> /var/log/personal_fund_close.log 2>&1

# 周末测试 (周六早上10点)
0 10 * * 6 cd /root/.openclaw/workspace && python3 personal_fund_pusher.py >> /var/log/personal_fund_test.log 2>&1
"""
    
    print("\n📅 推荐推送时间表:")
    print("=" * 60)
    print(schedule)
    print("=" * 60)
    print("使用方法:")
    print("1. 执行: crontab -e")
    print("2. 粘贴上面的内容")
    print("3. 保存退出")

if __name__ == "__main__":
    print("🚀 配置主包的个人基金持仓推送系统")
    print("=" * 60)
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test_funds()
    elif len(sys.argv) > 1 and sys.argv[1] == "schedule":
        create_push_schedule()
    else:
        add_all_funds()
        print("\n")
        test_funds()
        print("\n")
        create_push_schedule()
        
        print("\n🎯 下一步:")
        print("  1. 测试推送: python3 personal_fund_pusher.py")
        print("  2. 设置定时任务: crontab -e")
        print("  3. 查看持仓: python3 personal_fund_pusher.py list")