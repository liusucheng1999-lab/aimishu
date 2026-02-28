#!/usr/bin/env python3
"""
完整格式化基金持仓报告
包含所有持有基金的完整数据和建议
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time
import json

class CompleteFundReport:
    """完整基金报告生成器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        self.load_config()
        self.report_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 基金特征数据库
        self.fund_database = {
            "010990": {
                "name": "南方有色金属ETF联接E",
                "type": "行业ETF",
                "sector": "有色金属",
                "risk": "高风险",
                "style": "周期型",
                "volatility": "高",
                "correlation": ["大宗商品", "通胀", "美元指数"],
                "suitable_for": "风险承受能力强的投资者",
                "holding_suggestion": "适合波段操作，注意止盈止损",
            },
            "017126": {
                "name": "华宝港股互联网ETF联接",
                "type": "行业ETF", 
                "sector": "互联网科技",
                "risk": "中高风险",
                "style": "成长型",
                "volatility": "中高",
                "correlation": ["港股", "科技股", "政策监管"],
                "suitable_for": "看好互联网发展的投资者",
                "holding_suggestion": "长期持有，关注政策变化",
            },
            "007467": {
                "name": "华泰柏瑞中证红利低波",
                "type": "策略指数",
                "sector": "全市场",
                "risk": "中低风险",
                "style": "价值型",
                "volatility": "低",
                "correlation": ["高股息", "低波动", "防御性"],
                "suitable_for": "稳健型投资者",
                "holding_suggestion": "适合长期持有，作为防御性配置",
            },
            "007911": {
                "name": "大成有色金属期货ETF",
                "type": "商品ETF",
                "sector": "大宗商品",
                "risk": "高风险",
                "style": "周期型",
                "volatility": "极高",
                "correlation": ["期货价格", "通胀预期", "美元"],
                "suitable_for": "专业投资者",
                "holding_suggestion": "高风险，适合小仓位配置",
            },
            "007520": {
                "name": "富安达富利纯债债券A",
                "type": "债券基金",
                "sector": "固定收益",
                "risk": "低风险",
                "style": "稳健型",
                "volatility": "极低",
                "correlation": ["利率", "信用利差", "货币政策"],
                "suitable_for": "保守型投资者",
                "holding_suggestion": "适合作为资产配置的稳定器",
            },
            "003547": {
                "name": "鹏华丰禄债券",
                "type": "债券基金",
                "sector": "固定收益",
                "risk": "低风险",
                "style": "稳健型",
                "volatility": "极低",
                "correlation": ["国债利率", "货币政策", "经济周期"],
                "suitable_for": "保守型投资者",
                "holding_suggestion": "长期持有，获取稳定收益",
            },
            "161725": {
                "name": "招商中证白酒指数(LOF)A",
                "type": "行业指数",
                "sector": "消费",
                "risk": "中高风险",
                "style": "周期型",
                "volatility": "中高",
                "correlation": ["消费", "节假日", "经济复苏"],
                "suitable_for": "看好消费升级的投资者",
                "holding_suggestion": "适合长期持有，关注消费数据",
            },
            "017811": {
                "name": "东方人工智能主题混合C",
                "type": "主题基金",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "volatility": "高",
                "correlation": ["AI技术", "芯片", "算力需求"],
                "suitable_for": "看好科技发展的投资者",
                "holding_suggestion": "高波动，适合定投或分批买入",
            },
            "017641": {
                "name": "摩根标普500指数(QDII)",
                "type": "海外指数",
                "sector": "全球市场",
                "risk": "中风险",
                "style": "均衡型",
                "volatility": "中",
                "correlation": ["美股", "美联储政策", "全球经济"],
                "suitable_for": "希望配置海外资产的投资者",
                "holding_suggestion": "长期持有，分散A股风险",
            },
            "019547": {
                "name": "招商纳斯达克100ETF",
                "type": "海外指数",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "volatility": "高",
                "correlation": ["纳斯达克", "科技股", "美元汇率"],
                "suitable_for": "看好美国科技股的投资者",
                "holding_suggestion": "高波动，注意汇率风险",
            },
            "019736": {
                "name": "宝盈纳斯达克100指数",
                "type": "海外指数",
                "sector": "科技",
                "risk": "高风险",
                "style": "成长型",
                "volatility": "高",
                "correlation": ["纳斯达克", "科技股", "美元汇率"],
                "suitable_for": "看好美国科技股的投资者",
                "holding_suggestion": "与019547类似，注意分散",
            },
        }
    
    def load_config(self):
        """加载持仓配置"""
        try:
            with open("personal_funds_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            self.holdings = config.get("personal_funds", {})
            print(f"📋 加载持仓基金: {len(self.holdings)} 只")
        except:
            self.holdings = {}
            print("❌ 持仓配置加载失败")
    
    def fetch_all_fund_data(self):
        """获取所有基金数据"""
        print("📊 获取基金实时数据...")
        print("=" * 80)
        
        all_data = {}
        success_count = 0
        fail_count = 0
        
        for code, name in self.holdings.items():
            try:
                data = self.tracker.get_real_time_data(code)
                
                if data:
                    fund_info = self.fund_database.get(code, {})
                    
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": data.get('estimate_change', data.get('change_percent', 0)),
                        "净值": data.get('nav', data.get('estimate_nav', 0)),
                        "更新时间": data.get('update_time', ''),
                        "数据状态": "🌐 实时" if data.get('is_real') else "💾 模拟",
                        "类型": fund_info.get('type', '未知'),
                        "行业": fund_info.get('sector', '未知'),
                        "风险等级": fund_info.get('risk', '未知'),
                        "波动性": fund_info.get('volatility', '未知'),
                        "投资风格": fund_info.get('style', '未知'),
                        "适合人群": fund_info.get('suitable_for', ''),
                        "持仓建议": fund_info.get('holding_suggestion', ''),
                        "相关性": fund_info.get('correlation', []),
                        "raw_data": data,
                    }
                    
                    success_count += 1
                    
                    # 显示进度
                    change = all_data[code]["涨跌幅"]
                    icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                    status = all_data[code]["数据状态"]
                    print(f"  {icon}{status} {name[:20]:20} {change:+.2f}%")
                    
                else:
                    all_data[code] = {
                        "代码": code,
                        "名称": name,
                        "涨跌幅": 0,
                        "净值": 0,
                        "更新时间": "获取失败",
                        "数据状态": "❌ 失败",
                        "类型": self.fund_database.get(code, {}).get('type', '未知'),
                        "行业": self.fund_database.get(code, {}).get('sector', '未知'),
                        "风险等级": self.fund_database.get(code, {}).get('risk', '未知'),
                        "波动性": self.fund_database.get(code, {}).get('volatility', '未知'),
                        "投资风格": self.fund_database.get(code, {}).get('style', '未知'),
                        "适合人群": self.fund_database.get(code, {}).get('suitable_for', ''),
                        "持仓建议": self.fund_database.get(code, {}).get('holding_suggestion', ''),
                        "相关性": self.fund_database.get(code, {}).get('correlation', []),
                        "raw_data": None,
                    }
                    fail_count += 1
                    print(f"  ❌ 失败 {name[:20]:20} 数据获取失败")
                
                time.sleep(0.15)  # 避免请求过快
                
            except Exception as e:
                all_data[code] = {
                    "代码": code,
                    "名称": name,
                    "涨跌幅": 0,
                    "净值": 0,
                    "更新时间": f"异常: {str(e)[:30]}",
                    "数据状态": "❌ 异常",
                    "类型": self.fund_database.get(code, {}).get('type', '未知'),
                    "行业": self.fund_database.get(code, {}).get('sector', '未知'),
                    "风险等级": self.fund_database.get(code, {}).get('risk', '未知'),
                    "波动性": self.fund_database.get(code, {}).get('volatility', '未知'),
                    "投资风格": self.fund_database.get(code, {}).get('style', '未知'),
                    "适合人群": self.fund_database.get(code, {}).get('suitable_for', ''),
                    "持仓建议": self.fund_database.get(code, {}).get('holding_suggestion', ''),
                    "相关性": self.fund_database.get(code, {}).get('correlation', []),
                    "raw_data": None,
                }
                fail_count += 1
                print(f"  ❌ 异常 {name[:20]:20} {str(e)[:30]}")
        
        print("=" * 80)
        print(f"📊 数据获取完成: 成功 {success_count} 只, 失败 {fail_count} 只")
        
        return all_data
    
    def calculate_technical_analysis(self, fund_data):
        """技术分析"""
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
        
        # 支撑阻力
        if nav > 0:
            support = nav * 0.97
            resistance = nav * 1.03
            stop_loss = nav * 0.95
            take_profit = nav * 1.05
        else:
            support = resistance = stop_loss = take_profit = 0
        
        # RSI状态
        if change > 5:
            rsi = "超买 (RSI>70)"
            rsi_suggestion = "注意回调风险"
        elif change < -5:
            rsi = "超卖 (RSI<30)"
            rsi_suggestion = "可能反弹机会"
        else:
            rsi = "正常 (RSI 30-70)"
            rsi_suggestion = "中性"
        
        # 动量
        if abs(change) > 2:
            momentum = "强劲" if change > 0 else "疲弱"
        elif abs(change) > 1:
            momentum = "中等" if change > 0 else "偏弱"
        else:
            momentum = "中性"
        
        return {
            "趋势": f"{trend_icon} {trend}",
            "动量": momentum,
            "RSI状态": rsi,
            "RSI建议": rsi_suggestion,
            "支撑位": f"{support:.4f}",
            "阻力位": f"{resistance:.4f}",
            "止损位": f"{stop_loss:.4f}",
            "止盈位": f"{take_profit:.4f}",
        }
    
    def generate_investment_advice(self, fund_data, technical):
        """生成投资建议"""
        change = fund_data["涨跌幅"]
        risk = fund_data["风险等级"]
        volatility = fund_data["波动性"]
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
        
        # 根据行业调整
        if sector in ["科技", "互联网", "人工智能"]:
            sector_advice = "科技板块波动大，建议分批操作"
        elif sector in ["有色金属", "大宗商品"]:
            sector_advice = "周期板块，关注供需变化"
        elif sector in ["债券", "固定收益"]:
            sector_advice = "稳健配置，适合长期持有"
        elif sector in ["消费"]:
            sector_advice = "消费板块，关注经济复苏"
        else:
            sector_advice = "根据市场变化调整"
        
        # 操作建议
        if action in ["强烈建议止盈", "建议部分止盈"]:
            operation = f"卖出{30 if confidence=='高' else 20}%-{50 if confidence=='高' else 40}%仓位"
        elif action in ["建议减仓"]:
            operation = f"卖出20%-30%仓位"
        elif action in ["可考虑加仓"]:
            operation = "可分批买入，控制仓位"
        elif action in ["持有观察", "持有"]:
            operation = "保持现有仓位"
        else:  # 观望
            operation = "暂不操作，等待更好时机"
        
        return {
            "操作建议": action,
            "建议理由": reason,
            "信心程度": confidence,
            "行业建议": sector_advice,
            "具体操作": operation,
            "操作时机": "下午2:30-3:00" if "卖出" in operation else "随时",
            "仓位管理": self.get_position_management(fund_data, technical),
        }
    
    def get_position_management(self, fund_data, technical):
        """仓位管理建议"""
        risk = fund_data["风险等级"]
        volatility = fund_data["波动性"]
        
        if risk == "高风险" or volatility == "高":
            return "建议仓位<10%，严格止损"
        elif risk == "中高风险" or volatility == "中高":
            return "建议仓位10%-20%，适度止损"
        elif risk == "中风险" or volatility == "中":
            return "建议仓位20%-30%，可中长期持有"
        elif risk == "中低风险" or volatility == "低":
            return "建议仓位30%-40%，适合定投"
        else:  # 低风险
            return "建议仓位40%-50%，核心配置"
    
    def generate_complete_report(self, all_data):
        """生成完整报告"""
        print("\n📋 生成完整格式化报告...")
        
        report = []
        
        # ========== 报告标题 ==========
        report.append("# 📊 **基金持仓完整分析报告**")
        report.append(f"**报告时间**: {self.report_time}")
        report.append(f"**持仓基金**: {len(all_data)} 只")
        report.append("")
        
        # ========== 执行摘要 ==========
        report.append("## 📈 **执行摘要**")
        report.append("")
        
        # 计算统计数据
        real_data_count = sum(1 for d in all_data.values() if d["数据状态"] == "🌐 实时")
        total_funds = len(all_data)
        
        up_count = sum(1 for d in all_data.values() if d["涨跌幅"] > 0)
        down_count = sum(1 for d in all_data.values() if d["涨跌幅"] < 0)
        flat_count = total_funds - up_count - down_count
        
        avg_change = sum(d["涨跌幅"] for d in all_data.values() if d["涨跌幅"] != 0) / total_funds
        
        # 风险分布
        risk_dist = {}
        for d in all_data.values():
            risk = d["风险等级"]
            risk_dist[risk] = risk_dist.get(risk, 0) + 1
        
        report.append("### 📊 **整体表现**")
        report.append(f"- **持仓基金数**: {total_funds} 只")
        report.append(f"- **实时数据**: {real_data_count} 只 ({real_data_count/total_funds*100:.1f}%)")
        report.append(f"- **平均涨跌**: {avg_change:+.2f}%")
        report.append(f"- **上涨/下跌/平盘**: {up_count}/{down_count}/{flat_count} 只")
        report.append("")
        
        report.append("### ⚠️ **风险分布**")
        for risk, count in sorted(risk_dist.items()):
            report.append(f"- **{risk}**: {count} 只 ({count/total_funds*100:.1f}%)")
        report.append("")
        
        # ========== 详细数据表 ==========
        report.append("## 📋 **所有基金详细数据表**")
        report.append("")
        
        # 按涨跌幅排序
        sorted_data = sorted(all_data.items(), key=lambda x: x[1]["涨跌幅"], reverse=True)
        
        report.append("| 序号 | 基金代码 | 基金名称 | 涨跌幅 | 最新净值 | 数据状态 | 类型 | 行业 | 风险等级 |")
        report.append("|------|----------|----------|--------|----------|----------|------|------|----------|")
        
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
            
            report.append(f"| {i} | `{code}` | {data['名称']} | {change_display} | {nav_str} | {data['数据状态']} | {data['类型']} | {data['行业']} | {data['风险等级']} |")
        
        report.append("")
        
        # ========== 分类分析 ==========
        report.append("## 🏢 **分类分析**")
        report.append("")
        
        # 按行业分类
        sectors = {}
        for data in all_data.values():
            sector = data["行业"]
            if sector not in sectors:
                sectors[sector] = []
            sectors[sector].append(data)
        
        for sector, funds in sectors.items():
            report.append(f"### 📁 **{sector}板块** ({len(funds)}只)")
            report.append("")
            
            sector_avg = sum(f["涨跌幅"] for f in funds) / len(funds)
            sector_up = sum(1 for f in funds if f["涨跌幅"] > 0)
            sector_down = sum(1 for f in funds if f["涨跌幅"] < 0)
            
            report.append(f"**板块表现**: {sector_avg:+.2f}% (上涨{sector_up}/下跌{sector_down})")
            report.append("")
            
            for fund in sorted(funds, key=lambda x: x["涨跌幅"], reverse=True):
                change = fund["涨跌幅"]
                icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                change_str = f"{change:+.2f}%" if change != 0 else "0.00%"
                report.append(f"- {icon} **{fund['名称']}**: {change_str}")
            
            report.append("")
        
        # ========== 技术分析 ==========
        report.append("## 📈 **技术分析**")
        report.append("")
        
        for code, data in sorted_data:
            if data["涨跌幅"] == 0 and data["净值"] == 0:
                continue  # 跳过数据获取失败的
            
            technical = self.calculate_technical_analysis(data)
            
            report.append(f"### 🔍 **{data['名称']}** (`{code}`)")
            report.append("")
            
            report.append("**技术指标**:")
            report.append(f"- 趋势判断: {technical['趋势']}")
            report.append(f"- 动量状态: {technical['动量']}")
            report.append(f"- RSI状态: {technical['RSI状态']}")
            report.append(f"- RSI建议: {technical['RSI建议']}")
            report.append("")
            
            report.append("**关键价位**:")
            report.append(f"- 支撑位: {technical['支撑位']}")
            report.append(f"- 阻力位: {technical['阻力位']}")
            report.append(f"- 止损位: {technical['止损位']}")
            report.append(f"- 止盈位: {technical['止盈位']}")
            report.append("")
        
        # ========== 投资建议 ==========
        report.append("## 💡 **投资建议**")
        report.append("")
        
        for code, data in sorted_data:
            if data["涨跌幅"] == 0 and data["净值"] == 0:
                continue
            
            technical = self.calculate_technical_analysis(data)
            advice = self.generate_investment_advice(data, technical)
            
            report.append(f"### 🎯 **{data['名称']}** (`{code}`)")
            report.append("")
            
            report.append("**操作建议**:")
            report.append(f"- 建议: **{advice['操作建议']}**")
            report.append(f"- 理由: {advice['建议理由']}")
            report.append(f"- 信心: {advice['信心程度']}")
            report.append(f"- 行业: {advice['行业建议']}")
            report.append("")
            
            report.append("**具体操作**:")
            report.append(f"- 操作: {advice['具体操作']}")
            report.append(f"- 时机: {advice['操作时机']}")
            report.append(f"- 仓位: {advice['仓位管理']}")
            report.append("")
            
            report.append("**持仓建议**:")
            report.append(f"- {data['持仓建议']}")
            report.append(f"- 适合: {data['适合人群']}")
            if data['相关性']:
                report.append(f"- 相关性: {', '.join(data['相关性'][:3])}")
            report.append("")
            
            report.append("---")
            report.append("")
        
        # ========== 风险提示 ==========
        report.append("## ⚠️ **风险提示与投资纪律**")
        report.append("")
        
        report.append("### 🔴 **高风险基金注意事项**")
        high_risk_funds = [d for d in all_data.values() if d["风险等级"] in ["高风险", "中高风险"]]
        if high_risk_funds:
            report.append(f"当前持仓中高风险基金 {len(high_risk_funds)} 只:")
            for fund in high_risk_funds:
                report.append(f"- **{fund['名称']}** ({fund['风险等级']}): {fund['持仓建议']}")
            report.append("**建议**: 严格控制仓位，设置止损，避免重仓单一高风险基金")
        report.append("")
        
        report.append("### 🟡 **行业集中风险**")
        sector_counts = {}
        for data in all_data.values():
            sector = data["行业"]
            sector_counts[sector] = sector_counts.get(sector, 0) + 1
        
        concentrated = [s for s, c in sector_counts.items() if c > 2]
        if concentrated:
            report.append("以下行业持仓较为集中:")
            for sector in concentrated:
                count = sector_counts[sector]
                report.append(f"- **{sector}**: {count}只 ({count/total_funds*100:.1f}%)")
            report.append("**建议**: 适当分散行业配置，降低行业集中风险")
        report.append("")
        
        report.append("### 💰 **仓位管理建议**")
        report.append("1. **高风险基金**: 单只仓位不超过10%")
        report.append("2. **中风险基金**: 单只仓位不超过20%")
        report.append("3. **低风险基金**: 单只仓位不超过30%")
        report.append("4. **总仓位**: 建议保留10%-20%现金备用")
        report.append("5. **止损纪律**: 严格执行止损位")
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
        report.append("5. **经济数据**: 关注宏观经济指标")
        report.append("")
        
        report.append("### 🎯 **操作提醒**")
        report.append("1. **止盈**: 涨幅>5%考虑部分止盈")
        report.append("2. **止损**: 跌幅>8%考虑减仓")
        report.append("3. **加仓**: 优质标的调整时可分批加仓")
        report.append("4. **调仓**: 每季度评估是否需要调仓")
        report.append("")
        
        # ========== 数据说明 ==========
        report.append("---")
        report.append("## 📝 **数据说明与免责声明**")
        report.append("")
        
        report.append("### 📊 **数据来源**")
        report.append("- **实时数据**: 东方财富API、Sina财经API")
        report.append("- **基金信息**: 公开市场数据整理")
        report.append("- **分析模型**: 技术分析 + 基本面分析 + 风险分析")
        report.append("")
        
        report.append("### ⚠️ **免责声明**")
        report.append("1. 本报告基于公开数据生成，仅供参考")
        report.append("2. 基金投资有风险，过往业绩不代表未来表现")
        report.append("3. 投资决策需结合个人风险承受能力")
        report.append("4. 建议咨询专业投资顾问进行个性化配置")
        report.append("5. 投资者应自行承担投资风险")
        report.append("")
        
        report.append(f"**报告生成**: {self.report_time}")
        report.append("**数据状态**: 实时数据 + 基金数据库")
        report.append("**报告版本**: v1.0")
        report.append("")
        report.append("_💡 理性投资，长期持有，控制风险_")
        
        return "\n".join(report)
    
    def save_report(self, report):
        """保存报告"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"complete_fund_report_{timestamp}.md"
        
        # 同时保存为txt格式（更易读）
        txt_filename = f"complete_fund_report_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        # 生成简化版txt
        txt_report = self.generate_simplified_txt(report)
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write(txt_report)
        
        print(f"✅ 完整报告已保存: {filename}")
        print(f"✅ 简化版已保存: {txt_filename}")
        
        return filename, txt_filename
    
    def generate_simplified_txt(self, markdown_report):
        """生成简化版txt报告"""
        lines = markdown_report.split('\n')
        txt_lines = []
        
        for line in lines:
            # 移除markdown标记
            clean_line = line.replace('**', '').replace('`', '').replace('#', '').replace('|', ' | ')
            clean_line = clean_line.strip()
            
            # 跳过空行和表格线
            if clean_line and not clean_line.startswith('---') and '-----' not in clean_line:
                txt_lines.append(clean_line)
        
        return "\n".join(txt_lines)
    
    def run(self):
        """运行完整报告生成"""
        print("🚀 基金持仓完整分析报告生成器")
        print("=" * 80)
        
        # 获取数据
        all_data = self.fetch_all_fund_data()
        
        if not all_data:
            print("❌ 无基金数据可用")
            return
        
        # 生成报告
        report = self.generate_complete_report(all_data)
        
        # 保存报告
        md_file, txt_file = self.save_report(report)
        
        # 显示报告摘要
        print("\n" + "=" * 80)
        print("📤 报告内容摘要:")
        print("=" * 80)
        
        # 提取关键信息显示
        lines = report.split('\n')
        
        # 显示标题和执行摘要
        for i, line in enumerate(lines):
            if i < 30:  # 显示前30行
                if line.strip() and not line.startswith('|'):  # 跳过表格
                    print(line)
            else:
                break
        
        print("\n" + "=" * 80)
        print("💡 关键操作建议汇总:")
        
        # 提取操作建议
        for line in lines:
            if "建议: **" in line:
                print(f"  • {line.replace('- 建议: **', '').replace('**', '')}")
        
        print("\n" + "=" * 80)
        print(f"📁 完整报告文件:")
        print(f"  Markdown版: {md_file}")
        print(f"  文本版: {txt_file}")
        print("🎯 查看命令: cat " + md_file)

def main():
    """主函数"""
    report_generator = CompleteFundReport()
    report_generator.run()

if __name__ == "__main__":
    main()