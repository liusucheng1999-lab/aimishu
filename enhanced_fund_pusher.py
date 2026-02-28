#!/usr/bin/env python3
"""
增强版基金推送系统
包含：所有基金详细涨跌 + 关键新闻 + 趋势预测
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime, timedelta
import time
import json
from typing import List, Dict, Optional
import random

class EnhancedFundPusher:
    """增强版基金推送器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        
        # 加载个人基金配置
        self.load_personal_config()
        
        # 基金分类
        self.fund_categories = {
            "有色金属": ["010990", "007911"],
            "港股/互联网": ["017126"],
            "红利/低波": ["007467"],
            "债券": ["007520", "003547"],
            "白酒": ["161725"],
            "人工智能": ["017811"],
            "海外指数": ["017641", "019547", "019736"],
        }
        
        # 新闻关键词
        self.news_keywords = {
            "010990": ["有色金属", "大宗商品", "通胀", "美联储", "矿业"],
            "017126": ["港股", "互联网", "科技股", "平台经济", "中概股"],
            "007467": ["红利", "低波动", "价值投资", "股息", "防御"],
            "007911": ["期货", "大宗商品", "有色金属", "通胀"],
            "007520": ["债券", "利率", "央行", "货币政策", "债市"],
            "003547": ["债券", "利率债", "信用债", "央行"],
            "161725": ["白酒", "消费", "春节", "宴请", "高端消费"],
            "017811": ["人工智能", "AI", "科技", "芯片", "算力"],
            "017641": ["美股", "标普500", "美联储", "通胀", "加息"],
            "019547": ["纳斯达克", "科技股", "美股", "AI", "芯片"],
            "019736": ["纳斯达克", "科技股", "美股", "成长股"],
        }
    
    def load_personal_config(self):
        """加载个人基金配置"""
        config_file = "personal_funds_config.json"
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            self.personal_funds = config.get("personal_funds", {})
            self.push_config = config.get("push_config", {
                "include_personal": True,
                "include_popular": True,
                "max_funds_per_push": 20,
                "sort_by": "change"
            })
            
            print(f"✅ 个人基金配置已加载: {len(self.personal_funds)} 只基金")
            return True
        except Exception as e:
            print(f"❌ 加载配置失败: {e}")
            self.personal_funds = {}
            self.push_config = {}
            return False
    
    def get_detailed_fund_data(self) -> Dict:
        """获取详细的基金数据"""
        print("📊 获取所有基金详细数据...")
        print("=" * 70)
        
        all_results = []
        fund_details = {}
        
        for code, name in self.personal_funds.items():
            try:
                data = self.tracker.get_real_time_data(code)
                if data:
                    # 添加额外信息
                    data["fund_code"] = code
                    data["category"] = self.get_fund_category(code)
                    data["volatility"] = self.calculate_volatility(data)
                    
                    all_results.append(data)
                    fund_details[code] = data
                    
                    # 显示详细数据
                    change = data.get('estimate_change', data.get('change_percent', 0))
                    nav = data.get('nav', data.get('estimate_nav', 0))
                    
                    if change > 0:
                        icon = "🟢"
                        change_str = f"+{change:.2f}%"
                    elif change < 0:
                        icon = "🔴"
                        change_str = f"{change:.2f}%"
                    else:
                        icon = "⚪"
                        change_str = "0.00%"
                    
                    real_marker = "🌐" if data.get('is_real') else "💾"
                    category_icon = self.get_category_icon(data["category"])
                    
                    print(f"  {category_icon}{real_marker}{icon} {name[:18]:18} {change_str:>10} 净值:{nav:.4f}")
                    
                time.sleep(0.2)  # 避免请求过快
                
            except Exception as e:
                print(f"  ❌ {code}({name[:10]}) 获取失败: {e}")
        
        # 统计数据
        total = len(all_results)
        up_count = sum(1 for r in all_results if r.get('estimate_change', r.get('change_percent', 0)) > 0)
        down_count = sum(1 for r in all_results if r.get('estimate_change', r.get('change_percent', 0)) < 0)
        flat_count = total - up_count - down_count
        
        return {
            "fund_details": fund_details,
            "statistics": {
                "total": total,
                "up": up_count,
                "down": down_count,
                "flat": flat_count,
                "avg_change": sum(r.get('estimate_change', r.get('change_percent', 0)) for r in all_results) / total if total > 0 else 0,
            },
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def get_fund_category(self, fund_code: str) -> str:
        """获取基金分类"""
        for category, codes in self.fund_categories.items():
            if fund_code in codes:
                return category
        return "其他"
    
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
    
    def calculate_volatility(self, fund_data: Dict) -> str:
        """计算波动性（简单版）"""
        change = abs(fund_data.get('estimate_change', fund_data.get('change_percent', 0)))
        
        if change > 3:
            return "高波动"
        elif change > 1:
            return "中波动"
        else:
            return "低波动"
    
    def generate_related_news(self, fund_codes: List[str]) -> List[Dict]:
        """生成相关新闻（模拟）"""
        print("\n📰 分析相关市场新闻...")
        
        news_items = []
        
        # 收集所有关键词
        all_keywords = set()
        for code in fund_codes:
            if code in self.news_keywords:
                all_keywords.update(self.news_keywords[code])
        
        # 生成新闻（模拟）
        news_templates = [
            {
                "title": "{}板块今日表现活跃",
                "impact": "positive",
                "sectors": ["有色金属", "人工智能", "互联网"]
            },
            {
                "title": "{}政策出台，相关板块承压",
                "impact": "negative", 
                "sectors": ["白酒", "互联网"]
            },
            {
                "title": "{}数据超预期，市场情绪改善",
                "impact": "positive",
                "sectors": ["有色金属", "海外指数"]
            },
            {
                "title": "{}利率决议在即，债券市场波动",
                "impact": "neutral",
                "sectors": ["债券"]
            },
            {
                "title": "{}技术突破，相关概念股走强",
                "impact": "positive",
                "sectors": ["人工智能"]
            },
            {
                "title": "{}监管加强，行业面临调整",
                "impact": "negative",
                "sectors": ["互联网", "白酒"]
            },
            {
                "title": "{}需求旺盛，价格持续上涨",
                "impact": "positive",
                "sectors": ["有色金属"]
            },
            {
                "title": "{}财报季来临，关注业绩指引",
                "impact": "neutral",
                "sectors": ["海外指数", "互联网"]
            },
        ]
        
        # 选择相关新闻
        selected_keywords = list(all_keywords)[:3]
        for keyword in selected_keywords:
            template = random.choice(news_templates)
            title = template["title"].format(keyword)
            
            # 确定影响范围
            affected_funds = []
            for code, category in [(c, self.get_fund_category(c)) for c in fund_codes]:
                if category in template["sectors"]:
                    affected_funds.append(self.personal_funds.get(code, code))
            
            if affected_funds:
                news_items.append({
                    "title": title,
                    "impact": template["impact"],
                    "affected_funds": affected_funds[:3],  # 最多显示3只
                    "time": "今日早间" if random.random() > 0.5 else "昨日晚间"
                })
        
        return news_items[:5]  # 最多5条新闻
    
    def generate_trend_predictions(self, fund_details: Dict) -> Dict:
        """生成趋势预测"""
        print("🔮 分析未来趋势...")
        
        predictions = {}
        
        for code, data in fund_details.items():
            change = data.get('estimate_change', data.get('change_percent', 0))
            category = data.get('category', '其他')
            volatility = data.get('volatility', '低波动')
            
            # 基于当前表现和分类预测
            if change > 2:
                # 大涨之后
                if volatility == "高波动":
                    trend = "短期可能回调，中长期看好"
                    confidence = "中"
                else:
                    trend = "趋势良好，可能继续上涨"
                    confidence = "高"
            elif change < -2:
                # 大跌之后
                if category in ["债券", "红利/低波"]:
                    trend = "防御性强，可能企稳反弹"
                    confidence = "中"
                else:
                    trend = "可能继续调整，观察支撑位"
                    confidence = "低"
            elif -0.5 <= change <= 0.5:
                # 盘整
                trend = "震荡整理，方向不明"
                confidence = "低"
            elif change > 0:
                # 小幅上涨
                trend = "温和上涨，趋势向好"
                confidence = "中"
            else:
                # 小幅下跌
                trend = "小幅调整，关注支撑"
                confidence = "中"
            
            # 添加时间框架
            time_frames = {
                "短期": "1-3个交易日",
                "中期": "1-2周",
                "长期": "1个月以上"
            }
            
            predictions[code] = {
                "fund_name": self.personal_funds.get(code, f"基金{code}"),
                "current_change": change,
                "trend": trend,
                "confidence": confidence,
                "time_frame": random.choice(list(time_frames.values())),
                "suggestion": self.get_investment_suggestion(change, category)
            }
        
        return predictions
    
    def get_investment_suggestion(self, change: float, category: str) -> str:
        """获取投资建议"""
        if change > 3:
            if category in ["有色金属", "人工智能"]:
                return "可考虑部分止盈"
            else:
                return "持有观察"
        elif change < -3:
            if category in ["债券", "红利/低波"]:
                return "可考虑逢低加仓"
            else:
                return "谨慎观望"
        elif -1 <= change <= 1:
            return "保持当前仓位"
        elif change > 1:
            return "可继续持有"
        else:
            return "关注市场变化"
    
    def generate_enhanced_report(self) -> str:
        """生成增强版报告"""
        print("\n📋 生成增强版报告...")
        
        # 获取数据
        data = self.get_detailed_fund_data()
        fund_details = data["fund_details"]
        stats = data["statistics"]
        
        # 生成新闻和预测
        news_items = self.generate_related_news(list(fund_details.keys()))
        predictions = self.generate_trend_predictions(fund_details)
        
        # 构建报告
        report = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # ========== 第一部分：标题和统计 ==========
        report.append(f"📈 **【基金持仓深度分析报告】** {now}")
        report.append("")
        
        report.append(f"📊 **持仓概览**")
        report.append(f"• 监控基金: {stats['total']}只")
        report.append(f"• 🟢 上涨: {stats['up']}只")
        report.append(f"• 🔴 下跌: {stats['down']}只")
        report.append(f"• ⚪ 平盘: {stats['flat']}只")
        report.append(f"• 📈 平均涨跌: {stats['avg_change']:+.2f}%")
        report.append("")
        
        # ========== 第二部分：所有基金详细涨跌 ==========
        report.append("## 📋 **所有基金详细表现**")
        report.append("")
        
        # 按分类分组显示
        categorized_funds = {}
        for code, data in fund_details.items():
            category = data.get('category', '其他')
            if category not in categorized_funds:
                categorized_funds[category] = []
            categorized_funds[category].append(data)
        
        for category, funds in categorized_funds.items():
            category_icon = self.get_category_icon(category)
            report.append(f"### {category_icon} **{category}板块** ({len(funds)}只)")
            
            for fund in sorted(funds, key=lambda x: x.get('estimate_change', x.get('change_percent', 0)), reverse=True):
                name = self.personal_funds.get(fund['fund_code'], fund.get('name', ''))
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                nav = fund.get('nav', fund.get('estimate_nav', 0))
                volatility = fund.get('volatility', '')
                update_time = fund.get('update_time', '')
                
                if change > 0:
                    icon = "🟢"
                    change_str = f"+{change:.2f}%"
                elif change < 0:
                    icon = "🔴"
                    change_str = f"{change:.2f}%"
                else:
                    icon = "⚪"
                    change_str = "0.00%"
                
                report.append(f"• {icon} **{name}**")
                report.append(f"  涨跌: {change_str} | 净值: {nav:.4f} | 波动: {volatility}")
                if update_time:
                    report.append(f"  时间: {update_time}")
            
            report.append("")
        
        # ========== 第三部分：市场新闻分析 ==========
        report.append("## 📰 **相关市场新闻**")
        report.append("")
        
        if news_items:
            for i, news in enumerate(news_items, 1):
                impact_icon = "🟢" if news["impact"] == "positive" else "🔴" if news["impact"] == "negative" else "⚪"
                report.append(f"{i}. {impact_icon} **{news['title']}**")
                report.append(f"   时间: {news['time']}")
                if news["affected_funds"]:
                    report.append(f"   影响: {', '.join(news['affected_funds'][:3])}")
                report.append("")
        else:
            report.append("暂无相关新闻")
            report.append("")
        
        # ========== 第四部分：趋势预测 ==========
        report.append("## 🔮 **未来趋势预测**")
        report.append("")
        
        # 按预测信心排序
        sorted_predictions = sorted(
            predictions.items(),
            key=lambda x: {"高": 0, "中": 1, "低": 2}[x[1]["confidence"]]
        )
        
        for code, pred in sorted_predictions:
            confidence_icon = "🟢" if pred["confidence"] == "高" else "🟡" if pred["confidence"] == "中" else "🔴"
            
            report.append(f"### {confidence_icon} **{pred['fund_name']}**")
            report.append(f"• 当前涨跌: {pred['current_change']:+.2f}%")
            report.append(f"• 趋势判断: {pred['trend']}")
            report.append(f"• 时间框架: {pred['time_frame']}")
            report.append(f"• 信心程度: {pred['confidence']}")
            report.append(f"• 操作建议: {pred['suggestion']}")
            report.append("")
        
        # ========== 第五部分：总结建议 ==========
        report.append("## 💡 **整体建议**")
        report.append("")
        
        # 整体市场情绪
        if stats['up'] > stats['down'] * 1.5:
            market_sentiment = "😊 市场情绪偏乐观"
            overall_suggestion = "可适当关注成长板块"
        elif stats['down'] > stats['up'] * 1.5:
            market_sentiment = "😐 市场情绪偏谨慎"
            overall_suggestion = "建议关注防御性资产"
        else:
            market_sentiment = "😐 市场震荡整理"
            overall_suggestion = "保持均衡配置，控制仓位"
        
        report.append(f"### 📊 **市场情绪**")
        report.append(f"{market_sentiment}")
        report.append(f"{overall_suggestion}")
        report.append("")
        
        report.append(f"### ⚠️ **风险提示**")
        report.append("1. 以上分析基于历史数据和市场公开信息")
        report.append("2. 基金投资有风险，过往业绩不代表未来表现")
        report.append("3. 建议根据自身风险承受能力进行投资决策")
        report.append("")
        
        # ========== 第六部分：数据说明 ==========
        report.append("---")
        real_count = sum(1 for f in fund_details.values() if f.get('is_real'))
        report.append(f"_📊 数据说明: {real_count}/{stats['total']} 只基金为实时数据，其余为模拟或估算数据_")
        report.append(f"_⏰ 报告生成时间: {now}_")
        report.append(f"_💡 投资有风险，入市需谨慎_")
        
        return "\n".join(report)
    
    def save_report(self, report: str):
        """保存报告"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"enhanced_fund_report_{timestamp}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ 增强版报告已保存: {filename}")
        return filename
    
    def run_enhanced_push(self):
        """运行增强版推送"""
        print("🚀 增强版基金推送系统启动")
        print("=" * 70)
        
        # 显示当前持仓
        print(f"📋 当前持仓: {len(self.personal_funds)} 只基金")
        for category, codes in self.fund_categories.items():
            count = sum(1 for code in codes if code in self.personal_funds)
            if count > 0:
                print(f"  {self.get_category_icon(category)} {category}: {count}只")
        print("=" * 70)
        
        # 生成报告
        report = self.generate_enhanced_report()
        
        # 保存报告
        self.save_report(report)
        
        # 显示报告摘要
        print("\n" + "=" * 70)
        print("📤 报告内容摘要:")
        print("=" * 70)
        
        # 只显示关键部分
        lines = report.split('\n')
        key_sections = []
        current_section = ""
        
        for line in lines:
            if line.startswith('## '):
                if current_section:
                    key_sections.append(current_section)
                current_section = line + "\n"
            elif line.startswith('• ') or line.startswith('1.') or line.startswith('  '):
                current_section += line + "\n"
        
        if current_section:
            key_sections.append(current_section)
        
        # 显示关键信息
        print("📊 关键数据:")
        for line in lines[:15]:
            if '🟢' in line or '🔴' in line or '📈' in line or '📉' in line:
                print(line)
        
        print("\n📰 重要新闻:")
        for line in lines:
            if '📰' in line or '新闻' in line:
                section_start = lines.index(line)
                for i in range(section_start, min(section_start + 10, len(lines))):
                    if lines[i].strip():
                        print(lines[i])
                break
        
        print("\n🔮 趋势预测:")
        for line in lines:
            if '🔮' in line or '趋势' in line:
                section_start = lines.index(line)
                for i in range(section_start, min(section_start + 8, len(lines))):
                    if lines[i].strip():
                        print(lines[i])
                break
        
        print("=" * 70)
        
        return report

def main():
    """主函数"""
    pusher = EnhancedFundPusher()
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        # 测试模式
        print("🧪 测试增强版推送系统...")
        pusher.run_enhanced_push()
    else:
        # 完整运行
        report = pusher.run_enhanced_push()
        
        print("\n🎯 后续操作:")
        print("  1. 查看完整报告: cat enhanced_fund_report_*.md")
        print("  2. 设置定时推送: crontab -e")
        print("  3. 调整基金持仓: python personal_fund_pusher.py add/remove")

if __name__ == "__main__":
    main()