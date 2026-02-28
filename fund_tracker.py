#!/usr/bin/env python3
"""
基金行情查询工具
支持查询热门基金和行业ETF
"""
import requests
import json
from datetime import datetime
import time
from typing import List, Dict, Optional

class FundTracker:
    """基金行情跟踪器"""
    
    def __init__(self):
        # 热门基金代码列表（示例）
        self.popular_funds = {
            "白酒": "161725",  # 招商中证白酒指数
            "新能源": "161028",  # 富国中证新能源汽车
            "医疗": "501010",  # 汇添富中证医疗
            "科技": "515000",  # 华宝科技ETF
            "消费": "159928",  # 汇添富中证主要消费ETF
            "半导体": "512480",  # 国联安半导体ETF
            "军工": "512660",  # 国泰中证军工ETF
            "券商": "512000",  # 华宝券商ETF
            "银行": "512800",  # 华宝银行ETF
            "黄金": "518880",  # 华安黄金ETF
        }
        
        # 行业ETF
        self.industry_etfs = {
            "信息技术": "159939",
            "医药卫生": "159938",
            "主要消费": "159928",
            "金融地产": "159933",
            "能源化工": "159981",
            "原材料": "159944",
            "工业": "159953",
            "可选消费": "159936",
            "电信业务": "159942",
            "公用事业": "159956",
        }
    
    def get_fund_data(self, fund_code: str) -> Optional[Dict]:
        """
        获取基金数据（使用公开API）
        注意：实际使用时需要替换为可靠的API
        """
        try:
            # 这里使用一个公开的基金API示例
            # 实际使用时需要注册相关API服务
            url = f"https://fundgz.1234567.com.cn/js/{fund_code}.js"
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                # 解析JSONP格式的数据
                content = response.text
                if content.startswith("jsonpgz(") and content.endswith(");"):
                    json_str = content[8:-2]
                    data = json.loads(json_str)
                    return data
            return None
            
        except Exception as e:
            print(f"获取基金数据失败 {fund_code}: {e}")
            return None
    
    def get_mock_fund_data(self, fund_code: str, name: str) -> Dict:
        """
        模拟基金数据（用于测试）
        """
        import random
        
        # 模拟涨跌幅（-5% 到 +5%）
        change_percent = round(random.uniform(-5, 5), 2)
        
        # 模拟净值
        base_nav = random.uniform(1.0, 3.0)
        nav = round(base_nav * (1 + change_percent / 100), 4)
        
        # 模拟交易量
        volume = random.randint(1000000, 50000000)
        
        return {
            "fund_code": fund_code,
            "name": name,
            "nav": nav,  # 单位净值
            "change_percent": change_percent,
            "change_amount": round(nav * change_percent / 100, 4),
            "volume": volume,
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "is_mock": True  # 标记为模拟数据
        }
    
    def get_today_summary(self, use_mock: bool = True) -> Dict:
        """
        获取今日行情总结
        """
        print(f"📊 获取基金行情数据 ({'模拟数据' if use_mock else '实时数据'})...")
        
        results = []
        total_up = 0
        total_down = 0
        
        for category, funds in [("热门基金", self.popular_funds), ("行业ETF", self.industry_etfs)]:
            print(f"\n📈 {category}:")
            print("-" * 50)
            
            for name, code in funds.items():
                if use_mock:
                    data = self.get_mock_fund_data(code, name)
                else:
                    data = self.get_fund_data(code)
                    if not data:
                        continue
                
                # 添加分类信息
                data["category"] = category
                
                # 统计涨跌
                if data["change_percent"] > 0:
                    total_up += 1
                elif data["change_percent"] < 0:
                    total_down += 1
                
                # 格式化输出
                change_str = f"+{data['change_percent']}%" if data['change_percent'] > 0 else f"{data['change_percent']}%"
                color = "🟢" if data['change_percent'] > 0 else "🔴" if data['change_percent'] < 0 else "⚪"
                
                print(f"{color} {name:8} {change_str:>8} 净值: {data['nav']:.4f}")
                
                results.append(data)
        
        # 生成总结
        summary = {
            "total_funds": len(results),
            "up_count": total_up,
            "down_count": total_down,
            "flat_count": len(results) - total_up - total_down,
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data_source": "mock" if use_mock else "real",
            "details": results
        }
        
        return summary
    
    def generate_report(self, summary: Dict, format_type: str = "text") -> str:
        """
        生成行情报告
        """
        if format_type == "text":
            return self._generate_text_report(summary)
        elif format_type == "markdown":
            return self._generate_markdown_report(summary)
        else:
            return self._generate_text_report(summary)
    
    def _generate_text_report(self, summary: Dict) -> str:
        """生成文本报告"""
        report = []
        report.append("=" * 60)
        report.append(f"📈 基金行情日报 {summary['update_time']}")
        report.append("=" * 60)
        report.append(f"📊 统计: 共{summary['total_funds']}只基金 | 🟢 上涨: {summary['up_count']} | 🔴 下跌: {summary['down_count']} | ⚪ 平盘: {summary['flat_count']}")
        report.append("")
        
        # 按涨跌幅排序
        sorted_funds = sorted(summary['details'], key=lambda x: x['change_percent'], reverse=True)
        
        # 涨幅榜
        report.append("🏆 涨幅榜 TOP5:")
        for i, fund in enumerate(sorted_funds[:5]):
            change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
            report.append(f"  {i+1}. {fund['name']:10} {change:>8} ({fund['category']})")
        
        report.append("")
        
        # 跌幅榜
        report.append("📉 跌幅榜 TOP5:")
        for i, fund in enumerate(sorted_funds[-5:]):
            change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
            report.append(f"  {i+1}. {fund['name']:10} {change:>8} ({fund['category']})")
        
        report.append("")
        
        # 热门行业表现
        report.append("🏭 热门行业表现:")
        categories = {}
        for fund in summary['details']:
            if fund['category'] not in categories:
                categories[fund['category']] = []
            categories[fund['category']].append(fund['change_percent'])
        
        for category, changes in categories.items():
            avg_change = sum(changes) / len(changes)
            avg_str = f"+{avg_change:.2f}%" if avg_change > 0 else f"{avg_change:.2f}%"
            report.append(f"  • {category:10} 平均涨跌: {avg_str:>10}")
        
        report.append("")
        report.append("💡 数据来源: 公开市场数据" if summary['data_source'] == 'real' else "💡 数据来源: 模拟数据（仅供测试）")
        report.append("=" * 60)
        
        return "\n".join(report)
    
    def _generate_markdown_report(self, summary: Dict) -> str:
        """生成Markdown报告（适合飞书、钉钉等）"""
        report = []
        report.append(f"## 📈 基金行情日报 {summary['update_time']}")
        report.append("")
        report.append(f"**📊 统计**：共 **{summary['total_funds']}** 只基金 | 🟢 上涨：**{summary['up_count']}** | 🔴 下跌：**{summary['down_count']}** | ⚪ 平盘：**{summary['flat_count']}**")
        report.append("")
        
        # 涨幅榜表格
        sorted_funds = sorted(summary['details'], key=lambda x: x['change_percent'], reverse=True)
        
        report.append("### 🏆 涨幅榜 TOP5")
        report.append("| 排名 | 基金名称 | 涨跌幅 | 分类 |")
        report.append("|------|----------|--------|------|")
        for i, fund in enumerate(sorted_funds[:5]):
            change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
            report.append(f"| {i+1} | {fund['name']} | {change} | {fund['category']} |")
        
        report.append("")
        
        report.append("### 📉 跌幅榜 TOP5")
        report.append("| 排名 | 基金名称 | 涨跌幅 | 分类 |")
        report.append("|------|----------|--------|------|")
        for i, fund in enumerate(sorted_funds[-5:]):
            change = f"+{fund['change_percent']}%" if fund['change_percent'] > 0 else f"{fund['change_percent']}%"
            report.append(f"| {i+1} | {fund['name']} | {change} | {fund['category']} |")
        
        report.append("")
        report.append("> 💡 数据来源: 公开市场数据" if summary['data_source'] == 'real' else "> 💡 数据来源: 模拟数据（仅供测试）")
        
        return "\n".join(report)
    
    def save_report(self, report: str, filename: Optional[str] = None):
        """保存报告到文件"""
        if not filename:
            today = datetime.now().strftime("%Y%m%d")
            filename = f"fund_report_{today}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 报告已保存到: {filename}")

def main():
    """主函数"""
    print("🚀 基金行情查询工具启动...")
    print("=" * 60)
    
    tracker = FundTracker()
    
    # 获取行情数据（目前使用模拟数据）
    summary = tracker.get_today_summary(use_mock=True)
    
    # 生成报告
    report = tracker.generate_report(summary, format_type="text")
    
    # 打印报告
    print("\n" + report)
    
    # 保存报告
    tracker.save_report(report)
    
    # 生成Markdown版本（适合发送到聊天工具）
    md_report = tracker.generate_report(summary, format_type="markdown")
    with open("fund_report.md", "w", encoding='utf-8') as f:
        f.write(md_report)
    print("📄 Markdown报告已保存到: fund_report.md")
    
    print("\n🎯 下一步:")
    print("  1. 配置真实API获取实时数据")
    print("  2. 设置定时任务自动推送")
    print("  3. 集成到飞书/钉钉机器人")

if __name__ == "__main__":
    main()