#!/usr/bin/env python3
"""
专业基金分析报告系统 - 简化版
包含：技术分析 + 趋势预测 + 投资建议
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time
import json
import random

class ProFundAnalyzer:
    """专业基金分析器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        self.load_config()
        
        # 基金特征
        self.fund_features = {
            "010990": {"type": "行业ETF", "sector": "有色金属", "risk": "高", "style": "周期"},
            "017126": {"type": "行业ETF", "sector": "互联网", "risk": "中高", "style": "成长"},
            "007467": {"type": "策略指数", "sector": "全市场", "risk": "中低", "style": "价值"},
            "007520": {"type": "债券基金", "sector": "固收", "risk": "低", "style": "稳健"},
            "003547": {"type": "债券基金", "sector": "固收", "risk": "低", "style": "稳健"},
            "161725": {"type": "行业指数", "sector": "消费", "risk": "中高", "style": "周期"},
            "017811": {"type": "主题基金", "sector": "科技", "risk": "高", "style": "成长"},
            "017641": {"type": "海外指数", "sector": "全球", "risk": "中", "style": "均衡"},
            "019547": {"type": "海外指数", "sector": "科技", "risk": "高", "style": "成长"},
            "019736": {"type": "海外指数", "sector": "科技", "risk": "高", "style": "成长"},
        }
    
    def load_config(self):
        """加载配置"""
        try:
            with open("personal_funds_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.personal_funds = config.get("personal_funds", {})
            print(f"✅ 加载 {len(self.personal_funds)} 只基金")
        except:
            self.personal_funds = {}
            print("❌ 配置加载失败")
    
    def get_real_data(self):
        """获取真实数据"""
        print("📊 获取基金数据...")
        funds_data = {}
        
        for code, name in self.personal_funds.items():
            try:
                data = self.tracker.get_real_time_data(code)
                if data and data.get('is_real'):
                    funds_data[code] = {
                        "name": name,
                        "change": data.get('estimate_change', data.get('change_percent', 0)),
                        "nav": data.get('nav', data.get('estimate_nav', 0)),
                        "time": data.get('update_time', ''),
                        "raw": data,
                    }
                    icon = "🟢" if funds_data[code]["change"] > 0 else "🔴" if funds_data[code]["change"] < 0 else "⚪"
                    print(f"  {icon} {name[:18]:18} {funds_data[code]['change']:+.2f}%")
                time.sleep(0.1)
            except:
                pass
        
        return funds_data
    
    def analyze_technical(self, change, nav):
        """技术分析"""
        if change > 3:
            trend = "强势上涨"
            momentum = "强劲"
            signal = "买入信号"
        elif change > 1:
            trend = "温和上涨"
            momentum = "中等"
            signal = "持有信号"
        elif change < -3:
            trend = "大幅下跌"
            momentum = "疲弱"
            signal = "卖出信号"
        elif change < -1:
            trend = "温和下跌"
            momentum = "偏弱"
            signal = "观望信号"
        else:
            trend = "震荡整理"
            momentum = "中性"
            signal = "中性信号"
        
        # 支撑阻力
        if nav > 1:
            support = nav * 0.97
            resistance = nav * 1.03
        else:
            support = nav * 0.98
            resistance = nav * 1.02
        
        return {
            "trend": trend,
            "momentum": momentum,
            "signal": signal,
            "support": f"{support:.4f}",
            "resistance": f"{resistance:.4f}",
            "rsi": "超买" if change > 5 else "超卖" if change < -5 else "正常",
        }
    
    def predict_trend(self, code, data):
        """预测趋势"""
        change = data["change"]
        features = self.fund_features.get(code, {})
        sector = features.get("sector", "")
        risk = features.get("risk", "")
        
        # 短期预测 (1-5天)
        if change > 2:
            if risk == "高":
                short = "可能冲高回落"
            else:
                short = "有望继续上涨"
        elif change < -2:
            if risk == "高":
                short = "可能继续调整"
            else:
                short = "有望企稳反弹"
        else:
            short = "震荡整理为主"
        
        # 中期预测 (1-4周)
        if sector in ["科技", "互联网", "人工智能"]:
            medium = "长期看好，短期波动"
        elif sector in ["有色金属", "消费"]:
            medium = "周期波动，关注供需"
        elif sector in ["固收", "债券"]:
            medium = "稳健表现，防御性强"
        elif sector in ["全球", "海外"]:
            medium = "受海外市场影响"
        else:
            medium = "跟随市场整体走势"
        
        # 长期预测 (1-3月)
        if risk == "高":
            long = "高波动，高收益潜力"
        elif risk == "低":
            long = "低波动，稳健增长"
        else:
            long = "平衡型，适度增长"
        
        return {
            "short_term": short,
            "medium_term": medium,
            "long_term": long,
            "confidence": "高" if abs(change) > 2 else "中" if abs(change) > 1 else "低",
        }
    
    def generate_recommendation(self, code, data, technical, prediction):
        """生成投资建议"""
        change = data["change"]
        features = self.fund_features.get(code, {})
        risk = features.get("risk", "")
        
        if change > 3:
            if risk == "高":
                action = "考虑部分止盈"
                reason = "涨幅较大且风险较高"
            else:
                action = "继续持有"
                reason = "趋势良好"
        elif change < -3:
            if risk == "高":
                action = "减仓或观望"
                reason = "跌幅较大且风险高"
            else:
                action = "可考虑逢低加仓"
                reason = "优质标的调整"
        elif change > 0:
            action = "持有"
            reason = "温和上涨"
        elif change < 0:
            action = "观望"
            reason = "小幅调整"
        else:
            action = "持有观察"
            reason = "横盘整理"
        
        # 操作位
        support = float(technical["support"])
        resistance = float(technical["resistance"])
        
        return {
            "action": action,
            "reason": reason,
            "stop_loss": f"{support * 0.98:.4f}",
            "take_profit": f"{resistance * 1.02:.4f}",
            "risk_note": f"风险等级: {risk}",
        }
    
    def generate_report(self):
        """生成分析报告"""
        print("\n📋 生成分析报告...")
        
        # 获取数据
        funds_data = self.get_real_data()
        if not funds_data:
            return "❌ 无真实数据可用"
        
        report = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 标题
        report.append(f"# 🔍 **基金持仓专业分析报告**")
        report.append(f"**生成时间**: {now}")
        report.append(f"**分析基金**: {len(funds_data)}只 (100%真实数据)")
        report.append("")
        
        # 整体概览
        avg_change = sum(d["change"] for d in funds_data.values()) / len(funds_data)
        up = sum(1 for d in funds_data.values() if d["change"] > 0)
        down = sum(1 for d in funds_data.values() if d["change"] < 0)
        
        report.append("## 📊 **整体概览**")
        report.append("")
        report.append(f"• **平均涨跌**: {avg_change:+.2f}%")
        report.append(f"• **上涨基金**: {up}只")
        report.append(f"• **下跌基金**: {down}只")
        report.append(f"• **市场状态**: {'偏强' if avg_change > 0 else '偏弱' if avg_change < 0 else '震荡'}")
        report.append("")
        
        # 各基金详细分析
        report.append("## 📈 **基金详细分析**")
        report.append("")
        
        for code, data in funds_data.items():
            name = data["name"]
            change = data["change"]
            nav = data["nav"]
            update_time = data["time"]
            
            # 技术分析
            technical = self.analyze_technical(change, nav)
            
            # 趋势预测
            prediction = self.predict_trend(code, data)
            
            # 投资建议
            recommendation = self.generate_recommendation(code, data, technical, prediction)
            
            # 基金分析卡片
            icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
            change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
            
            report.append(f"### {icon} **{name}** (`{code}`)")
            report.append("")
            
            report.append("**📊 基础信息**")
            report.append(f"• 当前涨跌: {change_str}")
            report.append(f"• 最新净值: {nav:.4f}")
            report.append(f"• 更新时间: {update_time}")
            report.append("")
            
            report.append("**📈 技术分析**")
            report.append(f"• 趋势判断: {technical['trend']}")
            report.append(f"• 动量状态: {technical['momentum']}")
            report.append(f"• 技术信号: {technical['signal']}")
            report.append(f"• RSI状态: {technical['rsi']}")
            report.append(f"• 支撑位: {technical['support']}")
            report.append(f"• 阻力位: {technical['resistance']}")
            report.append("")
            
            report.append("**🔮 趋势预测**")
            report.append(f"• 短期(1-5天): {prediction['short_term']}")
            report.append(f"• 中期(1-4周): {prediction['medium_term']}")
            report.append(f"• 长期(1-3月): {prediction['long_term']}")
            report.append(f"• 预测信心: {prediction['confidence']}")
            report.append("")
            
            report.append("**💡 投资建议**")
            report.append(f"• 操作建议: **{recommendation['action']}**")
            report.append(f"• 建议理由: {recommendation['reason']}")
            report.append(f"• 止损位: {recommendation['stop_loss']}")
            report.append(f"• 止盈位: {recommendation['take_profit']}")
            report.append(f"• {recommendation['risk_note']}")
            report.append("")
            
            report.append("---")
            report.append("")
        
        # 投资组合建议
        report.append("## 💰 **投资组合建议**")
        report.append("")
        
        # 风险评估
        high_risk = sum(1 for code in funds_data.keys() if self.fund_features.get(code, {}).get('risk') == '高')
        med_risk = sum(1 for code in funds_data.keys() if self.fund_features.get(code, {}).get('risk') in ['中', '中高'])
        low_risk = len(funds_data) - high_risk - med_risk
        
        report.append("### ⚠️ **风险评估**")
        report.append(f"• 高风险基金: {high_risk}只")
        report.append(f"• 中风险基金: {med_risk}只")
        report.append(f"• 低风险基金: {low_risk}只")
        report.append("")
        
        # 行业分布
        sectors = {}
        for code in funds_data.keys():
            sector = self.fund_features.get(code, {}).get('sector', '其他')
            sectors[sector] = sectors.get(sector, 0) + 1
        
        report.append("### 🏢 **行业分布**")
        for sector, count in sectors.items():
            report.append(f"• {sector}: {count}只")
        report.append("")
        
        # 整体建议
        report.append("### 🎯 **整体建议**")
        if avg_change > 0:
            report.append("1. **上涨行情**: 可考虑部分止盈，锁定利润")
        else:
            report.append("1. **调整行情**: 可考虑逢低加仓优质标的")
        
        if high_risk > 3:
            report.append("2. **风险分散**: 建议减少高风险基金持仓")
        
        tech_count = sum(1 for code in funds_data.keys() if self.fund_features.get(code, {}).get('sector') in ['科技', '互联网', '人工智能'])
        if tech_count > 2:
            report.append("3. **行业集中**: 科技相关基金较多，注意分散风险")
        
        report.append("4. **动态调整**: 根据市场变化及时调整仓位")
        report.append("")
        
        # 免责声明
        report.append("## 📝 **免责声明**")
        report.append("")
        report.append("• 本报告基于公开数据和量化分析生成，仅供参考")
        report.append("• 基金投资有风险，过往业绩不代表未来表现")
        report.append("• 投资决策需结合个人风险承受能力")
        report.append("• 建议咨询专业投资顾问")
        report.append("")
        
        # 数据说明
        report.append("---")
        report.append("**📊 数据说明**")
        report.append(f"• 数据来源: 东方财富、Sina财经实时API")
        report.append(f"• 分析时间: {now}")
        report.append(f"• 数据质量: 100%真实数据，无模拟")
        report.append("")
        report.append("_💡 投资有风险，入市需谨慎_")
        
        return "\n".join(report)
    
    def save_report(self, report):
        """保存报告"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"pro_fund_analysis_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 报告已保存: {filename}")
        return filename
    
    def run(self):
        """运行分析"""
        print("🚀 专业基金分析报告系统")
        print("=" * 70)
        
        report = self.generate_report()
        
        if report.startswith("❌"):
            print(report)
            return
        
        filename = self.save_report(report)
        
        # 显示摘要
        print("\n" + "=" * 70)
        print("📤 报告摘要:")
        print("=" * 70)
        
        lines = report.split('\n')
        
        # 显示关键信息
        print("\n".join(lines[:15]))
        
        # 显示各基金简要
        print("\n📈 各基金分析摘要:")
        for line in lines:
            if line.startswith("### 🟢") or line.startswith("### 🔴") or line.startswith("### ⚪"):
                fund_line = line.replace("### ", "")
                print(f"\n{fund_line}")
            elif line.startswith("• 短期("):
                print(f"  {line}")
            elif line.startswith("• 操作建议:"):
                print(f"  {line}")
        
        print("\n" + "=" * 70)
        print(f"📁 完整报告: {filename}")
        print("🎯 查看: cat " + filename)

def main():
    analyzer = ProFundAnalyzer()
    analyzer.run()

if __name__ == "__main__":
    main()