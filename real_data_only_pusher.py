#!/usr/bin/env python3
"""
纯真实数据推送系统
只包含真实API数据，没有模拟数据
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time
import json
from typing import List, Dict

class RealDataOnlyPusher:
    """纯真实数据推送器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        self.load_personal_config()
    
    def load_personal_config(self):
        """加载个人基金配置"""
        config_file = "personal_funds_config.json"
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            self.personal_funds = config.get("personal_funds", {})
            print(f"✅ 个人基金配置已加载: {len(self.personal_funds)} 只基金")
            return True
        except Exception as e:
            print(f"❌ 加载配置失败: {e}")
            self.personal_funds = {}
            return False
    
    def get_real_data_only(self) -> Dict:
        """只获取真实数据"""
        print("🔍 筛选真实数据基金...")
        print("=" * 60)
        
        real_funds = {}
        failed_funds = []
        
        for code, name in self.personal_funds.items():
            try:
                data = self.tracker.get_real_time_data(code)
                if data and data.get('is_real'):
                    real_funds[code] = {
                        "name": name,
                        "data": data,
                        "change": data.get('estimate_change', data.get('change_percent', 0)),
                        "nav": data.get('nav', data.get('estimate_nav', 0)),
                        "update_time": data.get('update_time', '')
                    }
                    print(f"✅ {name[:20]:20} - 有真实数据")
                else:
                    failed_funds.append((code, name, "无真实数据"))
                    print(f"❌ {name[:20]:20} - 无真实数据（跳过）")
                
                time.sleep(0.2)
                
            except Exception as e:
                failed_funds.append((code, name, str(e)))
                print(f"❌ {name[:20]:20} - 获取失败: {e}")
        
        print("=" * 60)
        print(f"📊 数据统计:")
        print(f"   总持仓基金: {len(self.personal_funds)} 只")
        print(f"   真实数据: {len(real_funds)} 只")
        print(f"   跳过基金: {len(failed_funds)} 只")
        
        if failed_funds:
            print(f"\n📋 跳过的基金:")
            for code, name, reason in failed_funds:
                print(f"   • {name} ({code}): {reason}")
        
        return {
            "real_funds": real_funds,
            "failed_funds": failed_funds,
            "total": len(self.personal_funds),
            "real_count": len(real_funds),
            "failed_count": len(failed_funds)
        }
    
    def get_fund_category(self, fund_code: str) -> str:
        """获取基金分类"""
        categories = {
            "010990": "有色金属",
            "017126": "港股/互联网", 
            "007467": "红利/低波",
            "007520": "债券",
            "003547": "债券",
            "161725": "白酒",
            "017811": "人工智能",
            "017641": "海外指数",
            "019547": "海外指数",
            "019736": "海外指数",
        }
        return categories.get(fund_code, "其他")
    
    def get_category_icon(self, category: str) -> str:
        """获取分类图标"""
        icons = {
            "有色金属": "⛏️",
            "港股/互联网": "🌐",
            "红利/低波": "📊",
            "债券": "💰",
            "白酒": "🍶",
            "人工智能": "🤖",
            "海外指数": "🇺🇸",
            "其他": "📈",
        }
        return icons.get(category, "📈")
    
    def generate_real_data_report(self, data: Dict) -> str:
        """生成纯真实数据报告"""
        real_funds = data["real_funds"]
        
        if not real_funds:
            return "📭 **【持仓基金数据报告】**\n\n⚠️ 抱歉，当前没有获取到任何真实数据。\n\n可能原因:\n• 非交易时间\n• API服务暂时不可用\n• 基金代码格式不支持\n\n建议:\n1. 检查网络连接\n2. 稍后重试\n3. 确认基金代码是否正确"
        
        report = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 标题
        report.append(f"📈 **【持仓基金真实数据报告】** {now}")
        report.append("")
        
        # 数据说明
        report.append(f"📊 **数据说明**")
        report.append(f"• 总持仓基金: {data['total']} 只")
        report.append(f"• 获取成功: {data['real_count']} 只")
        report.append(f"• 数据缺失: {data['failed_count']} 只")
        report.append(f"• 数据来源: 东方财富/Sina 实时API")
        report.append(f"• 数据保证: 100%真实数据，无模拟")
        report.append("")
        
        # 按涨跌幅排序
        sorted_funds = sorted(
            real_funds.items(),
            key=lambda x: x[1]["change"],
            reverse=True
        )
        
        # 统计
        up_count = sum(1 for _, fund in sorted_funds if fund["change"] > 0)
        down_count = sum(1 for _, fund in sorted_funds if fund["change"] < 0)
        flat_count = len(sorted_funds) - up_count - down_count
        avg_change = sum(fund["change"] for _, fund in sorted_funds) / len(sorted_funds) if sorted_funds else 0
        
        report.append(f"📊 **今日表现统计**")
        report.append(f"• 🟢 上涨: {up_count}只")
        report.append(f"• 🔴 下跌: {down_count}只")
        report.append(f"• ⚪ 平盘: {flat_count}只")
        report.append(f"• 📈 平均涨跌: {avg_change:+.2f}%")
        report.append("")
        
        # 详细数据表格
        report.append("## 📋 **所有基金详细数据**")
        report.append("")
        
        # 按分类分组
        categorized = {}
        for code, fund in sorted_funds:
            category = self.get_fund_category(code)
            if category not in categorized:
                categorized[category] = []
            categorized[category].append((code, fund))
        
        for category, funds in categorized.items():
            category_icon = self.get_category_icon(category)
            report.append(f"### {category_icon} **{category}** ({len(funds)}只)")
            report.append("")
            
            for code, fund in funds:
                change = fund["change"]
                nav = fund["nav"]
                update_time = fund["update_time"]
                name = fund["name"]
                
                if change > 0:
                    icon = "🟢"
                    change_str = f"+{change:.2f}%"
                elif change < 0:
                    icon = "🔴"
                    change_str = f"{change:.2f}%"
                else:
                    icon = "⚪"
                    change_str = "0.00%"
                
                report.append(f"{icon} **{name}**")
                report.append(f"• 代码: `{code}`")
                report.append(f"• 涨跌: {change_str}")
                report.append(f"• 净值: {nav:.4f}")
                report.append(f"• 更新时间: {update_time}")
                report.append("")
        
        # 涨跌榜
        if len(sorted_funds) >= 3:
            report.append("## 🏆 **涨幅榜**")
            report.append("")
            
            for i, (code, fund) in enumerate(sorted_funds[:3], 1):
                change = fund["change"]
                name = fund["name"]
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                report.append(f"{i}. **{name}** {change_str}")
            report.append("")
            
            report.append("## 📉 **跌幅榜**")
            report.append("")
            
            for i, (code, fund) in enumerate(sorted_funds[-3:], 1):
                change = fund["change"]
                name = fund["name"]
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                report.append(f"{i}. **{name}** {change_str}")
            report.append("")
        
        # 数据质量说明
        report.append("---")
        report.append("**📊 数据质量说明:**")
        report.append("1. ✅ 所有数据均为实时API获取")
        report.append("2. ✅ 无模拟数据、无历史数据填充")
        report.append("3. ✅ 数据来源: 东方财富、Sina财经")
        report.append("4. ⚠️ 部分基金API可能暂时不支持")
        report.append("")
        
        # 更新时间
        latest_time = max(
            (fund["update_time"] for _, fund in sorted_funds if fund["update_time"]),
            default="N/A"
        )
        report.append(f"_⏰ 最新数据时间: {latest_time}_")
        report.append(f"_🔄 报告生成时间: {now}_")
        
        return "\n".join(report)
    
    def save_report(self, report: str):
        """保存报告"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"real_data_report_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 真实数据报告已保存: {filename}")
        return filename
    
    def run_real_data_push(self):
        """运行纯真实数据推送"""
        print("🚀 纯真实数据推送系统启动")
        print("=" * 60)
        
        # 获取数据
        data = self.get_real_data_only()
        
        # 生成报告
        report = self.generate_real_data_report(data)
        
        # 保存报告
        filename = self.save_report(report)
        
        # 显示报告摘要
        print("\n" + "=" * 60)
        print("📤 报告内容摘要:")
        print("=" * 60)
        
        # 显示关键信息
        lines = report.split('\n')
        
        # 显示标题和统计
        for i in range(min(15, len(lines))):
            if lines[i].strip() and not lines[i].startswith('_'):
                print(lines[i])
        
        # 显示涨跌榜
        print("\n📊 关键表现:")
        for line in lines:
            if '🟢' in line or '🔴' in line or '🏆' in line or '📉' in line:
                if line.startswith('###') or line.startswith('##'):
                    print(f"\n{line}")
                elif line.strip():
                    print(line)
        
        print("=" * 60)
        
        return report, filename

def main():
    """主函数"""
    pusher = RealDataOnlyPusher()
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "list":
        # 列出所有基金
        print("📋 当前持仓基金列表:")
        for code, name in pusher.personal_funds.items():
            print(f"  {code}: {name}")
        print(f"总计: {len(pusher.personal_funds)} 只基金")
    else:
        # 运行推送
        report, filename = pusher.run_real_data_push()
        
        print("\n🎯 后续操作:")
        print(f"  1. 查看完整报告: cat {filename}")
        print("  2. 设置定时推送: crontab -e")
        print("  3. 纯真实数据推送频率建议:")
        print("     • 9:45 - 早盘数据")
        print("     • 11:30 - 午盘数据")
        print("     • 15:05 - 收盘数据")

if __name__ == "__main__":
    main()