"""
基金行情推送配置
"""
import os
from typing import Optional

class FundConfig:
    """基金配置"""
    
    # 飞书机器人webhook地址（需要你配置）
    # 获取方法：
    # 1. 飞书群 → 设置 → 群机器人 → 添加机器人 → 自定义机器人
    # 2. 复制webhook地址
    FEISHU_WEBHOOK_URL = os.getenv(
        "FEISHU_WEBHOOK_URL",
        "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxxxxxxxx"  # 替换为你的webhook
    )
    
    # 推送时间配置（CRON表达式）
    PUSH_SCHEDULE = {
        "morning": "30 9 * * 1-5",  # 工作日早上9:30
        "afternoon": "30 15 * * 1-5",  # 工作日收盘后15:30
        "test": "0 10 * * 6",  # 周六早上10点测试
    }
    
    # 监控的基金列表
    MONITOR_FUNDS = [
        # 格式: [基金代码, 基金名称, 类型]
        ["161725", "招商中证白酒", "行业指数"],
        ["161028", "富国新能源车", "行业指数"],
        ["501010", "汇添富中证医疗", "行业指数"],
        ["515000", "华宝科技ETF", "科技"],
        ["159928", "汇添富消费ETF", "消费"],
        ["512480", "国联安半导体", "科技"],
        ["512660", "国泰军工ETF", "军工"],
        ["512000", "华宝券商ETF", "金融"],
        ["512800", "华宝银行ETF", "金融"],
        ["518880", "华安黄金ETF", "商品"],
    ]
    
    # 行业ETF监控
    INDUSTRY_ETFS = [
        ["159939", "信息技术ETF", "科技"],
        ["159938", "医药卫生ETF", "医疗"],
        ["159928", "主要消费ETF", "消费"],
        ["159933", "金融地产ETF", "金融"],
        ["159981", "能源化工ETF", "能源"],
        ["159944", "原材料ETF", "材料"],
        ["159953", "工业ETF", "工业"],
        ["159936", "可选消费ETF", "消费"],
        ["159942", "电信业务ETF", "通信"],
        ["159956", "公用事业ETF", "公用事业"],
    ]
    
    @classmethod
    def validate(cls) -> bool:
        """验证配置"""
        if "xxxxxxxx" in cls.FEISHU_WEBHOOK_URL:
            print("⚠️ 警告: 请配置飞书机器人webhook地址")
            print("   1. 在飞书中创建群机器人")
            print("   2. 获取webhook地址")
            print("   3. 设置环境变量: export FEISHU_WEBHOOK_URL=你的webhook")
            return False
        return True
    
    @classmethod
    def print_config(cls):
        """打印配置信息"""
        print("🔧 基金行情推送配置")
        print("=" * 50)
        print(f"飞书webhook: {'已配置' if 'xxxxxxxx' not in cls.FEISHU_WEBHOOK_URL else '未配置'}")
        print(f"监控基金数: {len(cls.MONITOR_FUNDS)} 只")
        print(f"行业ETF数: {len(cls.INDUSTRY_ETFS)} 只")
        print(f"推送时间:")
        print(f"  早上: {cls.PUSH_SCHEDULE['morning']} (工作日9:30)")
        print(f"  下午: {cls.PUSH_SCHEDULE['afternoon']} (工作日15:30)")
        print(f"  测试: {cls.PUSH_SCHEDULE['test']} (周六10:00)")
        print("=" * 50)

# 创建配置实例
config = FundConfig()

if __name__ == "__main__":
    config.print_config()
    if not config.validate():
        print("\n❌ 配置不完整，请先配置飞书webhook")
    else:
        print("\n✅ 配置验证通过")