#!/usr/bin/env python3
"""
修正颜色标记的报告
A股/亚洲市场：红色=上涨，绿色=下跌
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time
import json

class CorrectColorReport:
    """修正颜色标记的报告"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        self.now = datetime.now()
        self.load_config()
    
    def load_config(self):
        """加载配置"""
        try:
            with open("personal_funds_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.holdings = config.get("personal_funds", {})
        except:
            self.holdings = {}
    
    def get_correct_color(self, change):
        """获取正确的颜色标记（A股标准）"""
        if change > 0:
            return "🔴"  # 红色 = 上涨
        elif change < 0:
            return "🟢"  # 绿色 = 下跌
        else:
            return "⚪"  # 白色 = 平盘
    
    def get_all_fund_data(self):
        """获取所有基金数据（带正确颜色）"""
        print("📊 获取基金数据（修正颜色标记）...")
        print("=" * 80)
        
        all_data = {}
        
        for code, name in self.holdings.items():
            try:
                data = self.tracker.get_real_time_data(code)
                
                if data:
                    change = data.get('estimate_change', data.get('change_percent', 0))
                    color = self.get_correct_color(change)
                    
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": change,
                        "净值": data.get('nav', data.get('estimate_nav', 0)),
                        "更新时间": data.get('update_time', ''),
                        "颜色标记": color,
                        "raw_data": data,
                    }
                    
                    # 显示进度（带正确颜色）
                    status = "🌐 实时" if data.get('is_real') else "💾 模拟"
                    print(f"  {color}{status} {name[:20]:20} {change:+.2f}%")
                    
                else:
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": 0,
                        "净值": 0,
                        "更新时间": "获取失败",
                        "颜色标记": "⚪",
                        "raw_data": None,
                    }
                    print(f"  ⚪ 失败 {name[:20]:20} 数据获取失败")
                
                time.sleep(0.1)
                
            except Exception as e:
                all_data[code] = {
                    "代码": code,
                    "名称": name,
                    "涨跌幅": 0,
                    "净值": 0,
                    "更新时间": f"异常: {str(e)[:20]}",
                    "颜色标记": "⚪",
                    "raw_data": None,
                }
                print(f"  ⚪ 异常 {name[:20]:20} {str(e)[:20]}")
        
        print("=" * 80)
        return all_data
    
    def generate_correct_report(self):
        """生成修正颜色的报告"""
        all_data = self.get_all_fund_data()
        
        if not all_data:
            return "❌ 无基金数据可用"
        
        report = []
        report_time = self.now.strftime("%Y-%m-%d %H:%M:%S")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][self.now.weekday()]
        
        # ========== 报告标题 ==========
        report.append("# 📊 **基金持仓报告（修正颜色版）**")
        report.append(f"**报告时间**: {report_time}")
        report.append(f"**星期**: {weekday}")
        report.append(f"**颜色标准**: 🔴红色=上涨 🟢绿色=下跌 ⚪白色=平盘")
        report.append(f"**持仓基金**: {len(all_data)} 只")
        report.append("")
        
        # ========== 颜色说明 ==========
        report.append("## 🎨 **颜色标记说明**")
        report.append("")
        report.append("**A股/亚洲市场标准**:")
        report.append("- 🔴 **红色** = 上涨（正向涨跌）")
        report.append("- 🟢 **绿色** = 下跌（负向涨跌）")
        report.append("- ⚪ **白色** = 平盘（无涨跌）")
        report.append("")
        report.append("**注意**: 与欧美市场（绿色=上涨，红色=下跌）相反")
        report.append("")
        
        # ========== 所有基金数据（正确颜色） ==========
        report.append("## 📋 **所有基金数据（正确颜色标记）**")
        report.append("")
        
        # 按涨跌幅排序（从高到低）
        sorted_data = sorted(all_data.items(), key=lambda x: x[1]["涨跌幅"], reverse=True)
        
        report.append("| 序号 | 基金代码 | 基金名称 | 涨跌幅 | 颜色标记 | 最新净值 |")
        report.append("|------|----------|----------|--------|----------|----------|")
        
        for i, (code, data) in enumerate(sorted_data, 1):
            change = data["涨跌幅"]
            change_str = f"{change:+.2f}%" if change != 0 else "0.00%"
            nav = data["净值"]
            nav_str = f"{nav:.4f}" if nav != 0 else "N/A"
            
            color = data["颜色标记"]
            report.append(f"| {i} | `{code}` | {data['名称']} | {color} {change_str} | {color} | {nav_str} |")
        
        report.append("")
        
        # ========== 上涨榜（红色） ==========
        up_funds = [d for d in all_data.values() if d["涨跌幅"] > 0]
        if up_funds:
            report.append("## 🔴 **上涨榜（红色）**")
            report.append("")
            
            for fund in sorted(up_funds, key=lambda x: x["涨跌幅"], reverse=True):
                report.append(f"- 🔴 **{fund['名称']}** (`{fund['代码']}`): **+{fund['涨跌幅']:.2f}%**")
            report.append("")
        
        # ========== 下跌榜（绿色） ==========
        down_funds = [d for d in all_data.values() if d["涨跌幅"] < 0]
        if down_funds:
            report.append("## 🟢 **下跌榜（绿色）**")
            report.append("")
            
            for fund in sorted(down_funds, key=lambda x: x["涨跌幅"]):
                report.append(f"- 🟢 **{fund['名称']}** (`{fund['代码']}`): **{fund['涨跌幅']:.2f}%**")
            report.append("")
        
        # ========== 平盘基金 ==========
        flat_funds = [d for d in all_data.values() if d["涨跌幅"] == 0]
        if flat_funds:
            report.append("## ⚪ **平盘基金**")
            report.append("")
            
            for fund in flat_funds:
                report.append(f"- ⚪ **{fund['名称']}** (`{fund['代码']}`): 0.00%")
            report.append("")
        
        # ========== 统计分析 ==========
        report.append("## 📊 **统计分析**")
        report.append("")
        
        total = len(all_data)
        up_count = len(up_funds)
        down_count = len(down_funds)
        flat_count = len(flat_funds)
        
        report.append(f"**基金总数**: {total} 只")
        report.append(f"**上涨基金**: {up_count} 只 🔴 ({up_count/total*100:.1f}%)")
        report.append(f"**下跌基金**: {down_count} 只 🟢 ({down_count/total*100:.1f}%)")
        report.append(f"**平盘基金**: {flat_count} 只 ⚪ ({flat_count/total*100:.1f}%)")
        report.append("")
        
        if up_funds:
            avg_up = sum(f["涨跌幅"] for f in up_funds) / len(up_funds)
            max_up = max(f["涨跌幅"] for f in up_funds)
            report.append(f"**平均涨幅**: +{avg_up:.2f}%")
            report.append(f"**最大涨幅**: +{max_up:.2f}%")
            report.append("")
        
        if down_funds:
            avg_down = sum(f["涨跌幅"] for f in down_funds) / len(down_funds)
            min_down = min(f["涨跌幅"] for f in down_funds)
            report.append(f"**平均跌幅**: {avg_down:.2f}%")
            report.append(f"**最大跌幅**: {min_down:.2f}%")
            report.append("")
        
        # ========== 我的错误说明 ==========
        report.append("## 🤔 **我的错误与修正**")
        report.append("")
        
        report.append("### ❌ **我之前犯的错误**")
        report.append("1. **颜色标记错误**: 使用了欧美市场的颜色标准")
        report.append("2. **🔴🟢混淆**: 将红色=下跌，绿色=上涨（欧美标准）")
        report.append("3. **不符合A股习惯**: 没有使用A股投资者熟悉的颜色标准")
        report.append("")
        
        report.append("### ✅ **现在的修正**")
        report.append("1. **使用A股标准**: 🔴红色=上涨，🟢绿色=下跌")
        report.append("2. **明确标注**: 在报告中说明颜色标准")
        report.append("3. **统一标记**: 所有表格和列表使用正确颜色")
        report.append("")
        
        report.append("**感谢指出错误！我会记住A股的颜色标准。**")
        report.append("")
        
        # ========== 正确颜色对照表 ==========
        report.append("## 📚 **全球市场颜色对照表**")
        report.append("")
        
        report.append("| 市场 | 上涨颜色 | 下跌颜色 | 说明 |")
        report.append("|------|----------|----------|------|")
        report.append("| **A股/中国** | 🔴 红色 | 🟢 绿色 | 中国投资者习惯 |")
        report.append("| **港股** | 🔴 红色 | 🟢 绿色 | 与A股一致 |")
        report.append("| **台湾股市** | 🔴 红色 | 🟢 绿色 | 与A股一致 |")
        report.append("| **日本股市** | 🔴 红色 | 🟢 绿色 | 与A股一致 |")
        report.append("| **韩国股市** | 🔴 红色 | 🟢 绿色 | 与A股一致 |")
        report.append("| **美股** | 🟢 绿色 | 🔴 红色 | 欧美标准 |")
        report.append("| **欧洲股市** | 🟢 绿色 | 🔴 红色 | 欧美标准 |")
        report.append("")
        
        report.append("**注意**: 我是AI助手，需要学习不同市场的习惯。")
        report.append("")
        
        # ========== 正确投资建议 ==========
        report.append("## 💡 **投资建议（基于正确颜色）**")
        report.append("")
        
        if up_funds:
            report.append("### 🔴 **红色基金操作建议**")
            report.append("红色表示上涨，可考虑：")
            report.append("1. **强势上涨**: 涨幅>3%，可考虑部分止盈")
            report.append("2. **温和上涨**: 涨幅1-3%，持有观察")
            report.append("3. **小幅上涨**: 涨幅<1%，继续持有")
            report.append("")
        
        if down_funds:
            report.append("### 🟢 **绿色基金操作建议**")
            report.append("绿色表示下跌，可考虑：")
            report.append("1. **大幅下跌**: 跌幅>3%，评估风险，考虑减仓")
            report.append("2. **温和下跌**: 跌幅1-3%，观察支撑，可考虑加仓")
            report.append("3. **小幅下跌**: 跌幅<1%，正常调整，继续持有")
            report.append("")
        
        report.append("---")
        report.append(f"**报告生成**: {report_time}")
        report.append(f"**颜色标准**: A股标准（🔴涨 🟢跌）")
        report.append(f"**市场状态**: {'休市日' if self.now.weekday() in [5, 6] else '交易日'}")
        report.append("**报告版本**: 修正颜色版 v1.0")
        report.append("")
        report.append("_🎨 记住：红色喜庆上涨，绿色环保下跌_")
        
        return "\n".join(report)
    
    def save_report(self, report):
        """保存报告"""
        timestamp = self.now.strftime("%Y%m%d_%H%M%S")
        filename = f"correct_color_report_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 修正颜色报告已保存: {filename}")
        return filename
    
    def run(self):
        """运行报告生成"""
        print("🎨 生成修正颜色基金报告")
        print("=" * 80)
        
        if not self.holdings:
            print("❌ 未找到持仓基金配置")
            return
        
        report = self.generate_correct_report()
        filename = self.save_report(report)
        
        # 显示关键信息
        print(f"\n📅 报告时间: {self.now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎨 颜色标准: 🔴红色=上涨 🟢绿色=下跌")
        print(f"📋 持仓基金: {len(self.holdings)} 只")
        print("")
        
        print("📁 完整报告文件:", filename)
        print("📖 查看命令: cat", filename)

def main():
    """主函数"""
    reporter = CorrectColorReport()
    reporter.run()

if __name__ == "__main__":
    main()