#!/usr/bin/env python3
"""
最终完整基金报告
包含所有11只基金的完整数据，明确标注数据时效性
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time
import json

class FinalCompleteReport:
    """最终完整报告"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        self.now = datetime.now()
        self.load_config()
        
        # 基金详细信息
        self.fund_details = {
            "010990": {
                "name": "南方有色金属ETF联接E",
                "type": "行业ETF",
                "sector": "有色金属",
                "risk": "高风险",
                "style": "周期型",
                "description": "跟踪有色金属指数，受大宗商品价格影响",
                "suitable": "风险承受能力强的投资者",
            },
            "017126": {
                "name": "华宝港股互联网ETF联接",
                "type": "行业ETF",
                "sector": "互联网科技",
                "risk": "中高风险",
                "style": "成长型",
                "description": "投资港股互联网科技公司",
                "suitable": "看好互联网发展的投资者",
            },
            "007467": {
                "name": "华泰柏瑞中证红利低波",
                "type": "策略指数",
                "sector": "全市场",
                "risk": "中低风险",
                "style": "价值型",
                "description": "高股息+低波动策略，防御性强",
                "suitable": "稳健型投资者",
            },
            "007911": {
                "name": "大成有色金属期货ETF",
                "type": "商品ETF",
                "sector": "大宗商品",
                "risk": "高风险",
                "style": "周期型",
                "description": "投资有色金属期货，波动极大",
                "suitable": "专业投资者，小仓位配置",
            },
            "007520": {
                "name": "富安达富利纯债债券A",
                "type": "债券基金",
                "sector": "固定收益",
                "risk": "低风险",
                "style": "稳健型",
                "description": "纯债基金，收益稳定",
                "suitable": "保守型投资者",
            },
            "003547": {
                "name": "鹏华丰禄债券",
                "type": "债券基金",
                "sector": "固定收益",
                "risk": "低风险",
                "style": "稳健型",
                "description": "优质债券基金，长期稳健",
                "suitable": "保守型投资者",
            },
            "161725": {
                "name": "招商中证白酒指数(LOF)A",
                "type": "行业指数",
                "sector": "消费",
                "risk": "中高风险",
                "style": "周期型",
                "description": "跟踪白酒行业指数",
                "suitable": "看好消费升级的投资者",
            },
            "017811": {
                "name": "东方人工智能主题混合C",
                "type": "主题基金",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "description": "投资人工智能相关公司",
                "suitable": "看好科技发展的投资者",
            },
            "017641": {
                "name": "摩根标普500指数(QDII)",
                "type": "海外指数",
                "sector": "全球市场",
                "risk": "中风险",
                "style": "均衡型",
                "description": "跟踪美国标普500指数",
                "suitable": "希望配置海外资产的投资者",
            },
            "019547": {
                "name": "招商纳斯达克100ETF",
                "type": "海外指数",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "description": "跟踪纳斯达克100指数",
                "suitable": "看好美国科技股的投资者",
            },
            "019736": {
                "name": "宝盈纳斯达克100指数",
                "type": "海外指数",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "description": "跟踪纳斯达克100指数",
                "suitable": "看好美国科技股的投资者",
            },
        }
    
    def load_config(self):
        """加载配置"""
        try:
            with open("personal_funds_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.holdings = config.get("personal_funds", {})
            print(f"✅ 加载持仓基金: {len(self.holdings)} 只")
        except:
            self.holdings = {}
            print("❌ 持仓配置加载失败")
    
    def get_all_fund_data(self):
        """获取所有基金数据"""
        print("📊 获取基金数据...")
        print("=" * 80)
        
        all_data = {}
        
        for code, name in self.holdings.items():
            try:
                data = self.tracker.get_real_time_data(code)
                fund_info = self.fund_details.get(code, {})
                
                if data:
                    # 计算真实数据状态
                    update_time = data.get('update_time', '')
                    is_real = data.get('is_real', False)
                    
                    # 判断数据时效性
                    data_status = "🌐 实时" if is_real else "💾 模拟"
                    
                    # 如果是周末，即使是"实时"API数据也是昨日数据
                    if self.now.weekday() in [5, 6]:  # 周六、周日
                        if "A股" in fund_info.get('type', '') or "港股" in fund_info.get('type', ''):
                            data_status = "📅 昨日收盘"
                        elif "QDII" in fund_info.get('type', '') or "海外" in fund_info.get('type', ''):
                            data_status = "⏳ T+1净值"
                        elif "债券" in fund_info.get('type', ''):
                            data_status = "📅 昨日净值"
                    
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": data.get('estimate_change', data.get('change_percent', 0)),
                        "净值": data.get('nav', data.get('estimate_nav', 0)),
                        "更新时间": update_time,
                        "数据状态": data_status,
                        "类型": fund_info.get('type', '未知'),
                        "行业": fund_info.get('sector', '未知'),
                        "风险等级": fund_info.get('risk', '未知'),
                        "投资风格": fund_info.get('style', '未知'),
                        "基金描述": fund_info.get('description', ''),
                        "适合人群": fund_info.get('suitable', ''),
                        "raw_data": data,
                    }
                    
                    # 显示进度
                    change = all_data[code]["涨跌幅"]
                    icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                    status = all_data[code]["数据状态"]
                    print(f"  {icon}{status} {name[:20]:20} {change:+.2f}%")
                    
                else:
                    # 数据获取失败
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": 0,
                        "净值": 0,
                        "更新时间": "获取失败",
                        "数据状态": "❌ 失败",
                        "类型": self.fund_details.get(code, {}).get('type', '未知'),
                        "行业": self.fund_details.get(code, {}).get('sector', '未知'),
                        "风险等级": self.fund_details.get(code, {}).get('risk', '未知'),
                        "投资风格": self.fund_details.get(code, {}).get('style', '未知'),
                        "基金描述": self.fund_details.get(code, {}).get('description', ''),
                        "适合人群": self.fund_details.get(code, {}).get('suitable', ''),
                        "raw_data": None,
                    }
                    print(f"  ❌ 失败 {name[:20]:20} 数据获取失败")
                
                time.sleep(0.1)
                
            except Exception as e:
                all_data[code] = {
                    "代码": code,
                    "名称": name,
                    "涨跌幅": 0,
                    "净值": 0,
                    "更新时间": f"异常: {str(e)[:20]}",
                    "数据状态": "❌ 异常",
                    "类型": self.fund_details.get(code, {}).get('type', '未知'),
                    "行业": self.fund_details.get(code, {}).get('sector', '未知'),
                    "风险等级": self.fund_details.get(code, {}).get('risk', '未知'),
                    "投资风格": self.fund_details.get(code, {}).get('style', '未知'),
                    "基金描述": self.fund_details.get(code, {}).get('description', ''),
                    "适合人群": self.fund_details.get(code, {}).get('suitable', ''),
                    "raw_data": None,
                }
                print(f"  ❌ 异常 {name[:20]:20} {str(e)[:20]}")
        
        print("=" * 80)
        return all_data
    
    def generate_technical_analysis(self, fund_data):
        """生成技术分析"""
        change = fund_data["涨跌幅"]
        nav = fund_data["净值"]
        
        # 趋势判断
        if change > 3:
            trend = "强势上涨"
            trend_icon = "📈🔥"
        elif change > 1:
            trend = "温和上涨"
            trend_icon = "📈"
        elif change < -3:
            trend = "大幅下跌"
            trend_icon = "📉🔥"
        elif change < -1:
            trend = "温和下跌"
            trend_icon = "📉"
        else:
            trend = "震荡整理"
            trend_icon = "↔️"
        
        # 支撑阻力位
        if nav > 0:
            support = nav * 0.97
            resistance = nav * 1.03
        else:
            support = resistance = 0
        
        # 技术信号
        if change > 5:
            signal = "超买信号"
            signal_desc = "可能回调"
        elif change < -5:
            signal = "超卖信号"
            signal_desc = "可能反弹"
        else:
            signal = "中性信号"
            signal_desc = "方向不明"
        
        return {
            "趋势": f"{trend_icon} {trend}",
            "支撑位": f"{support:.4f}",
            "阻力位": f"{resistance:.4f}",
            "技术信号": signal,
            "信号说明": signal_desc,
            "波动性": "高波动" if abs(change) > 2 else "中波动" if abs(change) > 1 else "低波动",
        }
    
    def generate_investment_advice(self, fund_data, technical):
        """生成投资建议"""
        change = fund_data["涨跌幅"]
        risk = fund_data["风险等级"]
        sector = fund_data["行业"]
        
        # 基本建议
        if change > 5:
            if risk == "高风险":
                action = "强烈建议止盈"
                reason = "涨幅过大且风险高"
                confidence = "高"
            else:
                action = "建议部分止盈"
                reason = "涨幅较大，锁定利润"
                confidence = "中"
        elif change > 2:
            action = "持有观察"
            reason = "温和上涨，趋势良好"
            confidence = "中"
        elif change < -5:
            if risk == "高风险":
                action = "建议减仓"
                reason = "跌幅过大且风险高"
                confidence = "高"
            else:
                action = "可考虑加仓"
                reason = "跌幅较大，可能超卖"
                confidence = "中"
        elif change < -2:
            action = "观望"
            reason = "温和下跌，观察支撑"
            confidence = "中"
        else:
            action = "持有"
            reason = "震荡整理，方向不明"
            confidence = "低"
        
        # 具体操作
        if "止盈" in action:
            if confidence == "高":
                operation = "卖出40-60%仓位"
            else:
                operation = "卖出20-40%仓位"
        elif "减仓" in action:
            operation = "卖出20-30%仓位"
        elif "加仓" in action:
            operation = "可分批买入5-10%"
        else:
            operation = "保持现有仓位"
        
        # 仓位建议
        if risk == "高风险":
            position = "建议仓位<10%"
        elif risk == "中高风险":
            position = "建议仓位10-20%"
        elif risk == "中风险":
            position = "建议仓位20-30%"
        elif risk == "中低风险":
            position = "建议仓位30-40%"
        else:  # 低风险
            position = "建议仓位40-50%"
        
        return {
            "操作建议": action,
            "建议理由": reason,
            "信心程度": confidence,
            "具体操作": operation,
            "仓位建议": position,
            "操作时机": "交易日执行" if self.now.weekday() < 5 else "周一开盘后",
        }
    
    def generate_complete_report(self, all_data):
        """生成完整报告"""
        print("\n📋 生成完整报告...")
        
        report = []
        report_time = self.now.strftime("%Y-%m-%d %H:%M:%S")
        weekday = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][self.now.weekday()]
        
        # ========== 报告标题 ==========
        report.append("# 📊 **基金持仓完整分析报告**")
        report.append(f"**报告时间**: {report_time}")
        report.append(f"**星期**: {weekday}")
        report.append(f"**市场状态**: {'🟥 休市日' if self.now.weekday() in [5, 6] else '🟢 交易日'}")
        report.append(f"**持仓基金**: {len(all_data)} 只")
        report.append("")
        
        # ========== 数据真实性声明 ==========
        report.append("## ⚠️ **数据真实性声明**")
        report.append("")
        
        if self.now.weekday() in [5, 6]:
            report.append("### 🔴 **重要提醒**")
            report.append(f"今天是**{weekday}**，所有金融市场**休市**。")
            report.append("")
            report.append("**以下数据显示的是**:")
            report.append("1. **A股基金**: 昨日（周五）收盘数据")
            report.append("2. **港股基金**: 昨日（周五）收盘数据")
            report.append("3. **QDII基金**: 前日（周四）净值（T+1延迟）")
            report.append("4. **债券基金**: 昨日（周五）净值")
            report.append("5. **商品期货基金**: 昨日（周五）数据")
            report.append("")
            report.append("**请勿将这些历史数据误认为是今日实时涨跌！**")
            report.append("")
        else:
            report.append("### 🟢 **正常交易日**")
            report.append("今天是正常交易日，以下为实时交易数据")
            report.append("")
        
        # ========== 整体表现 ==========
        report.append("## 📈 **整体表现概览**")
        report.append("")
        
        # 计算统计数据
        total_funds = len(all_data)
        up_count = sum(1 for d in all_data.values() if d["涨跌幅"] > 0)
        down_count = sum(1 for d in all_data.values() if d["涨跌幅"] < 0)
        flat_count = total_funds - up_count - down_count
        
        valid_changes = [d["涨跌幅"] for d in all_data.values() if d["涨跌幅"] != 0]
        avg_change = sum(valid_changes) / len(valid_changes) if valid_changes else 0
        
        # 风险分布
        risk_dist = {}
        for d in all_data.values():
            risk = d["风险等级"]
            risk_dist[risk] = risk_dist.get(risk, 0) + 1
        
        report.append("### 📊 **表现统计**")
        report.append(f"- **总基金数**: {total_funds} 只")
        report.append(f"- **平均涨跌**: {avg_change:+.2f}%")
        report.append(f"- **上涨/下跌/平盘**: {up_count}/{down_count}/{flat_count} 只")
        report.append("")
        
        report.append("### ⚠️ **风险分布**")
        for risk, count in sorted(risk_dist.items()):
            percentage = count / total_funds * 100
            report.append(f"- **{risk}**: {count} 只 ({percentage:.1f}%)")
        report.append("")
        
        # ========== 详细数据表 ==========
        report.append("## 📋 **所有基金详细数据**")
        report.append("")
        
        # 按涨跌幅排序
        sorted_data = sorted(all_data.items(), key=lambda x: x[1]["涨跌幅"], reverse=True)
        
        report.append("| 序号 | 基金代码 | 基金名称 | 涨跌幅 | 最新净值 | 数据状态 | 类型 | 风险等级 |")
        report.append("|------|----------|----------|--------|----------|----------|------|----------|")
        
        for i, (code, data) in enumerate(sorted_data, 1):
            change = data["涨跌幅"]
            change_str = f"{change:+.2f}%" if change != 0 else "0.00%"
            nav = data["净值"]
            nav_str = f"{nav:.4f}" if nav != 0 else "N/A"
            
            # 颜色标记
            if change > 0:
                change_display = f"🟢 {change_str}"
            elif change < 0:
                change_display = f"🔴 {change_str}"
            else:
                change_display = f"⚪ {change_str}"
            
            report.append(f"| {i} | `{code}` | {data['名称']} | {change_display} | {nav_str} | {data['数据状态']} | {data['类型']} | {data['风险等级']} |")
        
        report.append("")
        
        # ========== 各基金详细分析 ==========
        report.append("## 🔍 **各基金详细分析**")
        report.append("")
        
        for code, data in sorted_data:
            technical = self.generate_technical_analysis(data)
            advice = self.generate_investment_advice(data, technical)
            
            report.append(f"### 🎯 **{data['名称']}** (`{code}`)")
            report.append("")
            
            # 基础信息
            report.append("**📊 基础信息**")
            report.append(f"- 当前涨跌: {data['涨跌幅']:+.2f}%")
            report.append(f"- 最新净值: {data['净值']:.4f}")
            report.append(f"- 更新时间: {data['更新时间']}")
            report.append(f"- 数据状态: {data['数据状态']}")
            report.append(f"- 基金类型: {data['类型']}")
            report.append(f"- 所属行业: {data['行业']}")
            report.append(f"- 风险等级: {data['风险等级']}")
            report.append(f"- 投资风格: {data['投资风格']}")
            report.append("")
            
            # 基金描述
            report.append("**📝 基金描述**")
            report.append(f"- {data['基金描述']}")
            report.append(f"- 适合人群: {data['适合人群']}")
            report.append("")
            
            # 技术分析
            report.append("**📈 技术分析**")
            report.append(f"- 趋势判断: {technical['趋势']}")
            report.append(f"- 支撑位: {technical['支撑位']}")
            report.append(f"- 阻力位: {technical['阻力位']}")
            report.append(f"- 技术信号: {technical['技术信号']}")
            report.append(f"- 信号说明: {technical['信号说明']}")
            report.append(f"- 波动性: {technical['波动性']}")
            report.append("")
            
            # 投资建议
            report.append("**💡 投资建议**")
            report.append(f"- 操作建议: **{advice['操作建议']}**")
            report.append(f"- 建议理由: {advice['建议理由']}")
            report.append(f"- 信心程度: {advice['信心程度']}")
            report.append(f"- 具体操作: {advice['具体操作']}")
            report.append(f"- 仓位建议: {advice['仓位建议']}")
            report.append(f"- 操作时机: {advice['操作时机']}")
            report.append("")
            
            report.append("---")
            report.append("")
        
        # ========== 投资组合建议 ==========
        report.append("## 💰 **投资组合建议**")
        report.append("")
        
        # 行业分布
        sectors = {}
        for data in all_data.values():
            sector = data["行业"]
            sectors[sector] = sectors.get(sector, 0) + 1
        
        report.append("### 🏢 **行业分布**")
        for sector, count in sectors.items():
            percentage = count / total_funds * 100
            report.append(f"- **{sector}**: {count}只 ({percentage:.1f}%)")
        report.append("")
        
        # 高风险基金提醒
        high_risk_funds = [d for d in all_data.values() if d["风险等级"] in ["高风险", "中高风险"]]
        if high_risk_funds:
            report.append("### ⚠️ **高风险基金提醒**")
            report.append(f"当前持仓中高风险基金 **{len(high_risk_funds)}** 只:")
            for fund in high_risk_funds[:3]:  # 只显示前3只
                report.append(f"- **{fund['名称']}** ({fund['风险等级']})")
            if len(high_risk_funds) > 3:
                report.append(f"- ... 还有{len(high_risk_funds)-3}只")
            report.append("**建议**: 严格控制仓位，设置止损，避免重仓单一高风险基金")
            report.append("")
        
        # 整体操作建议
        report.append("### 🎯 **整体操作建议**")
        if avg_change > 0:
            report.append("1. **上涨行情**: 可考虑部分止盈，锁定利润")
        else:
            report.append("1. **调整行情**: 可考虑逢低加仓优质标的")
        
        if len(high_risk_funds) > 3:
            report.append("2. **风险分散**: 建议减少高风险基金持仓")
        
        tech_count = sum(1 for d in all_data.values() if d["行业"] in ["科技", "互联网科技"])
        if tech_count > 2:
            report.append("3. **行业集中**: 科技相关基金较多，注意分散风险")
        
        report.append("4. **动态调整**: 根据市场变化及时调整仓位")
        report.append("")
        
        # ========== 后续监控 ==========
        report.append("## 🔭 **后续监控要点**")
        report.append("")
        
        report.append("### 📅 **时间节点**")
        report.append("- **每日**: 关注基金净值更新")
        report.append("- **每周**: 回顾持仓表现，调整策略")
        report.append("- **每月**: 评估整体收益，再平衡仓位")
        report.append("- **季度**: 分析市场趋势，调整配置")
        report.append("")
        
        report.append("### 📊 **关键指标**")
        report.append("1. **基金涨跌幅**: 关注异常波动")
        report.append("2. **行业表现**: 关注持仓行业动态")
        report.append("3. **市场情绪**: 关注整体市场变化")
        report.append("4. **政策影响**: 关注相关政策出台")
        report.append("")
        
        # ========== 免责声明 ==========
        report.append("## 📝 **免责声明**")
        report.append("")
        report.append("1. 本报告基于公开数据生成，仅供参考")
        report.append("2. 基金投资有风险，过往业绩不代表未来表现")
        report.append("3. 投资决策需结合个人风险承受能力")
        report.append("4. 建议咨询专业投资顾问进行个性化配置")
        report.append("5. 投资者应自行承担投资风险")
        report.append("")
        
        # ========== 数据说明 ==========
        report.append("---")
        report.append("**📊 数据说明**")
        report.append(f"- 报告时间: {report_time}")
        report.append(f"- 市场状态: {'休市日' if self.now.weekday() in [5, 6] else '交易日'}")
        report.append(f"- 数据来源: 东方财富、Sina财经API")
        report.append(f"- 数据状态: 明确标注数据时效性")
        report.append(f"- 报告版本: 最终完整版 v1.0")
        report.append("")
        report.append("_💡 理性投资，长期持有，控制风险_")
        
        return "\n".join(report)
    
    def save_report(self, report):
        """保存报告"""
        timestamp = self.now.strftime("%Y%m%d_%H%M%S")
        filename = f"final_complete_report_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 完整报告已保存: {filename}")
        return filename
    
    def run(self):
        """运行报告生成"""
        print("🚀 生成最终完整基金报告")
        print("=" * 80)
        
        if not self.holdings:
            print("❌ 未找到持仓基金配置")
            return
        
        # 获取数据
        all_data = self.get_all_fund_data()
        
        # 生成报告
        report = self.generate_complete_report(all_data)
        
        # 保存报告
        filename = self.save_report(report)
        
        # 显示摘要
        print("\n" + "=" * 80)
        print("📤 报告内容摘要:")
        print("=" * 80)
        
        # 提取关键信息
        lines = report.split('\n')
        
        # 显示标题和基本信息
        for i, line in enumerate(lines):
            if i < 20:  # 显示前20行
                if line.strip():
                    print(line)
            else:
                break
        
        print("\n... 报告包含详细分析，请查看完整文件")
        print("=" * 80)
        print(f"📁 完整报告文件: {filename}")
        print(f"📖 查看命令: cat {filename}")

def main():
    """主函数"""
    reporter = FinalCompleteReport()
    reporter.run()

if __name__ == "__main__":
    main()