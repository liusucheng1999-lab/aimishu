#!/usr/bin/env python3
"""
基金行情飞书机器人
自动获取行情并推送到飞书
"""
import requests
import json
from datetime import datetime
import time
from typing import Dict, List, Optional

class FeishuBot:
    """飞书机器人"""
    
    def __init__(self, webhook_url: str = None):
        """
        初始化飞书机器人
        
        Args:
            webhook_url: 飞书机器人webhook地址
        """
        self.webhook_url = webhook_url or self._get_default_webhook()
    
    def _get_default_webhook(self) -> str:
        """获取默认webhook（需要你配置）"""
        # 这里需要你配置自己的飞书机器人webhook
        # 获取方法：
        # 1. 在飞书中创建一个群
        # 2. 添加"群机器人"
        # 3. 选择"自定义机器人"
        # 4. 复制webhook地址
        return "https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxxxxxxxx"
    
    def send_text_message(self, text: str) -> bool:
        """发送文本消息"""
        if not self.webhook_url or "xxxxxxxx" in self.webhook_url:
            print("❌ 请先配置飞书机器人webhook地址")
            return False
        
        payload = {
            "msg_type": "text",
            "content": {
                "text": text
            }
        }
        
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ 消息发送成功")
                return True
            else:
                print(f"❌ 消息发送失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 发送消息异常: {e}")
            return False
    
    def send_markdown_message(self, title: str, content: str) -> bool:
        """发送Markdown消息"""
        if not self.webhook_url or "xxxxxxxx" in self.webhook_url:
            print("❌ 请先配置飞书机器人webhook地址")
            return False
        
        payload = {
            "msg_type": "interactive",
            "card": {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    },
                    "template": "blue"  # 蓝色标题
                },
                "elements": [
                    {
                        "tag": "markdown",
                        "content": content
                    },
                    {
                        "tag": "hr"  # 分隔线
                    },
                    {
                        "tag": "note",
                        "elements": [
                            {
                                "tag": "plain_text",
                                "content": f"📅 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                            }
                        ]
                    }
                ]
            }
        }
        
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                print("✅ Markdown消息发送成功")
                return True
            else:
                print(f"❌ Markdown消息发送失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ 发送Markdown消息异常: {e}")
            return False
    
    def send_fund_report(self, fund_data: Dict) -> bool:
        """发送基金行情报告"""
        # 生成报告卡片
        title = f"📈 基金行情日报 {datetime.now().strftime('%Y-%m-%d')}"
        
        # 构建Markdown内容
        content = self._generate_fund_card_content(fund_data)
        
        return self.send_markdown_message(title, content)
    
    def _generate_fund_card_content(self, fund_data: Dict) -> str:
        """生成基金卡片内容"""
        # 这里简化实现，实际可以根据fund_data生成详细报告
        content = []
        
        # 统计信息
        content.append(f"**📊 今日行情统计**")
        content.append(f"- 监控基金数: **{fund_data.get('total_funds', 0)}** 只")
        content.append(f"- 🟢 上涨: **{fund_data.get('up_count', 0)}** 只")
        content.append(f"- 🔴 下跌: **{fund_data.get('down_count', 0)}** 只")
        content.append(f"- ⚪ 平盘: **{fund_data.get('flat_count', 0)}** 只")
        content.append("")
        
        # 涨幅榜
        if 'top_gainers' in fund_data:
            content.append("**🏆 涨幅榜 TOP3**")
            for i, fund in enumerate(fund_data['top_gainers'][:3]):
                change = f"+{fund['change']}%" if fund['change'] > 0 else f"{fund['change']}%"
                content.append(f"{i+1}. **{fund['name']}**: {change}")
            content.append("")
        
        # 跌幅榜
        if 'top_losers' in fund_data:
            content.append("**📉 跌幅榜 TOP3**")
            for i, fund in enumerate(fund_data['top_losers'][:3]):
                change = f"+{fund['change']}%" if fund['change'] > 0 else f"{fund['change']}%"
                content.append(f"{i+1}. **{fund['name']}**: {change}")
            content.append("")
        
        # 市场情绪
        if fund_data.get('up_count', 0) > fund_data.get('down_count', 0):
            content.append("**😊 市场情绪**: 偏乐观")
        else:
            content.append("**😐 市场情绪**: 偏谨慎")
        
        return "\n".join(content)

class FundDataCollector:
    """基金数据收集器"""
    
    def __init__(self):
        # 热门基金列表
        self.funds = [
            {"code": "161725", "name": "招商中证白酒"},
            {"code": "161028", "name": "富国新能源车"},
            {"code": "501010", "name": "汇添富医疗"},
            {"code": "515000", "name": "华宝科技ETF"},
            {"code": "159928", "name": "汇添富消费"},
            {"code": "512480", "name": "国联安半导体"},
            {"code": "512660", "name": "国泰军工ETF"},
            {"code": "512000", "name": "华宝券商ETF"},
            {"code": "512800", "name": "华宝银行ETF"},
            {"code": "518880", "name": "华安黄金ETF"},
        ]
    
    def collect_mock_data(self) -> Dict:
        """收集模拟数据"""
        import random
        
        results = []
        for fund in self.funds:
            # 模拟涨跌幅
            change = round(random.uniform(-5, 5), 2)
            
            results.append({
                "code": fund["code"],
                "name": fund["name"],
                "change": change,
                "nav": round(random.uniform(1.0, 3.0), 4),
                "volume": random.randint(1000000, 50000000)
            })
        
        # 按涨跌幅排序
        sorted_results = sorted(results, key=lambda x: x['change'], reverse=True)
        
        # 生成汇总数据
        total_funds = len(results)
        up_count = sum(1 for f in results if f['change'] > 0)
        down_count = sum(1 for f in results if f['change'] < 0)
        flat_count = total_funds - up_count - down_count
        
        return {
            "total_funds": total_funds,
            "up_count": up_count,
            "down_count": down_count,
            "flat_count": flat_count,
            "top_gainers": sorted_results[:5],
            "top_losers": sorted_results[-5:],
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "is_mock": True
        }
    
    def collect_real_data(self) -> Dict:
        """收集真实数据（需要API）"""
        # 这里需要实现真实数据获取逻辑
        # 可以使用东方财富、新浪财经等API
        print("⚠️ 真实数据获取功能尚未实现，使用模拟数据")
        return self.collect_mock_data()

def main():
    """主函数"""
    print("🚀 基金行情飞书机器人启动...")
    print("=" * 60)
    
    # 1. 收集数据
    collector = FundDataCollector()
    fund_data = collector.collect_mock_data()  # 使用模拟数据
    
    print(f"📊 数据收集完成:")
    print(f"   监控基金: {fund_data['total_funds']} 只")
    print(f"   上涨: {fund_data['up_count']} 只")
    print(f"   下跌: {fund_data['down_count']} 只")
    print(f"   平盘: {fund_data['flat_count']} 只")
    
    # 2. 创建飞书机器人
    bot = FeishuBot()
    
    # 3. 发送报告
    print("\n📤 发送报告到飞书...")
    success = bot.send_fund_report(fund_data)
    
    if success:
        print("✅ 报告发送成功！")
    else:
        print("❌ 报告发送失败，请检查配置")
        
        # 生成本地报告文件
        print("\n📄 生成本地报告文件...")
        with open("fund_report_local.md", "w", encoding='utf-8') as f:
            f.write(f"# 📈 基金行情日报 {datetime.now().strftime('%Y-%m-%d')}\n\n")
            f.write(f"**数据来源**: {'模拟数据' if fund_data.get('is_mock') else '实时数据'}\n\n")
            
            f.write("## 🏆 涨幅榜\n")
            for i, fund in enumerate(fund_data['top_gainers'][:5]):
                change = f"+{fund['change']}%" if fund['change'] > 0 else f"{fund['change']}%"
                f.write(f"{i+1}. **{fund['name']}** ({fund['code']}): {change}\n")
            
            f.write("\n## 📉 跌幅榜\n")
            for i, fund in enumerate(fund_data['top_losers'][:5]):
                change = f"+{fund['change']}%" if fund['change'] > 0 else f"{fund['change']}%"
                f.write(f"{i+1}. **{fund['name']}** ({fund['code']}): {change}\n")
        
        print("✅ 本地报告已保存到: fund_report_local.md")
    
    print("\n🎯 下一步配置:")
    print("  1. 在飞书中创建群机器人，获取webhook地址")
    print("  2. 修改fund_bot.py中的webhook_url")
    print("  3. 设置定时任务自动运行")
    print("  4. 集成真实基金数据API")

def setup_cron_job():
    """设置定时任务"""
    cron_content = """# 基金行情每日推送
# 工作日早上9:30推送（股市开盘后）
30 9 * * 1-5 cd /root/.openclaw/workspace && python fund_bot.py >> /var/log/fund_bot.log 2>&1

# 工作日收盘后推送（下午3:30）
30 15 * * 1-5 cd /root/.openclaw/workspace && python fund_bot.py >> /var/log/fund_bot.log 2>&1

# 周末测试（周六早上10点）
0 10 * * 6 cd /root/.openclaw/workspace && python fund_bot.py >> /var/log/fund_bot.log 2>&1
"""
    
    print("📅 定时任务配置:")
    print("=" * 60)
    print(cron_content)
    print("=" * 60)
    print("使用方法:")
    print("1. 执行: crontab -e")
    print("2. 粘贴上面的内容")
    print("3. 保存退出")
    print("4. 检查: crontab -l")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        setup_cron_job()
    else:
        main()