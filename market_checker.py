#!/usr/bin/env python3
"""
市场状态检查器
检查今天是否是交易日，各市场开市状态
"""
from datetime import datetime, date
import json

class MarketChecker:
    """市场状态检查器"""
    
    def __init__(self):
        self.today = datetime.now()
        self.year = self.today.year
        self.month = self.today.month
        self.day = self.today.day
        self.weekday = self.today.weekday()  # 0=周一, 6=周日
        
        # 2026年A股休市安排（模拟）
        self.a_share_holidays_2026 = [
            "2026-01-01",  # 元旦
            "2026-01-02",  # 元旦调休
            "2026-01-03",  # 元旦调休
            "2026-02-17",  # 春节
            "2026-02-18",  # 春节
            "2026-02-19",  # 春节
            "2026-02-20",  # 春节
            "2026-02-21",  # 春节
            "2026-04-04",  # 清明节
            "2026-05-01",  # 劳动节
            "2026-06-08",  # 端午节
            "2026-10-01",  # 国庆节
            "2026-10-02",  # 国庆节
            "2026-10-03",  # 国庆节
            "2026-10-04",  # 国庆节
            "2026-10-05",  # 国庆节
            "2026-10-06",  # 国庆节
            "2026-10-07",  # 国庆节
        ]
        
        # 港股休市日（周六、周日+部分节假日）
        # 美股休市日（周六、周日+部分节假日）
    
    def is_trading_day(self, market="A股"):
        """检查是否是交易日"""
        today_str = self.today.strftime("%Y-%m-%d")
        
        # 基础检查：周末
        if self.weekday in [5, 6]:  # 周六、周日
            return False, f"{market}周末休市"
        
        # 检查节假日
        if market == "A股":
            if today_str in self.a_share_holidays_2026:
                return False, f"A股节假日休市 ({today_str})"
        
        # 正常交易日
        return True, f"{market}正常开市"
    
    def get_market_status(self):
        """获取各市场状态"""
        status = {
            "当前时间": self.today.strftime("%Y-%m-%d %H:%M:%S"),
            "星期": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][self.weekday],
            "市场状态": {}
        }
        
        # A股市场
        a_trading, a_reason = self.is_trading_day("A股")
        status["市场状态"]["A股"] = {
            "是否开市": "开市" if a_trading else "休市",
            "状态说明": a_reason,
            "交易时间": "09:30-11:30, 13:00-15:00" if a_trading else "休市",
            "数据状态": "实时交易数据" if a_trading else "昨日收盘数据",
        }
        
        # 港股市场
        hk_trading = self.weekday not in [5, 6]  # 港股周六、周日休市
        hk_reason = "港股周末休市" if self.weekday in [5, 6] else "港股正常开市"
        status["市场状态"]["港股"] = {
            "是否开市": "开市" if hk_trading else "休市",
            "状态说明": hk_reason,
            "交易时间": "09:30-12:00, 13:00-16:00" if hk_trading else "休市",
            "数据状态": "实时交易数据" if hk_trading else "昨日收盘数据",
        }
        
        # 美股市场（考虑时差）
        us_trading = self.weekday not in [5, 6]  # 美股周六、周日休市
        # 美股交易时间对应北京时间 21:30-04:00（次日）
        current_hour = self.today.hour
        if us_trading:
            if 21 <= current_hour <= 23 or 0 <= current_hour <= 4:
                us_time_status = "美股交易时段"
            else:
                us_time_status = "美股闭市（北京时间非交易时段）"
        else:
            us_time_status = "美股周末休市"
        
        status["市场状态"]["美股"] = {
            "是否开市": "开市" if us_trading else "休市",
            "状态说明": us_time_status,
            "交易时间": "21:30-04:00（北京时间）" if us_trading else "休市",
            "数据状态": "实时交易数据" if us_trading and (21 <= current_hour <= 23 or 0 <= current_hour <= 4) else "昨日收盘数据",
        }
        
        # QDII基金
        status["市场状态"]["QDII基金"] = {
            "净值更新": "T+1日更新（海外市场收盘后）",
            "当前数据": "昨日净值或估算净值",
            "说明": "QDII基金净值有延迟，非实时",
        }
        
        # 债券基金
        status["市场状态"]["债券基金"] = {
            "净值更新": "每日更新一次",
            "当前数据": "昨日净值",
            "说明": "债券基金净值每日更新一次",
        }
        
        return status
    
    def check_fund_data_status(self, fund_code):
        """检查特定基金的数据状态"""
        fund_type = self.get_fund_type(fund_code)
        today_str = self.today.strftime("%Y-%m-%d")
        
        result = {
            "基金代码": fund_code,
            "检查时间": self.today.strftime("%Y-%m-%d %H:%M:%S"),
            "基金类型": fund_type,
        }
        
        if fund_type == "A股基金":
            is_trading, reason = self.is_trading_day("A股")
            result["市场状态"] = "开市" if is_trading else "休市"
            result["数据状态"] = "实时交易数据" if is_trading else "昨日收盘数据"
            result["说明"] = reason
            result["数据时效性"] = "实时" if is_trading else "T-1日"
            
        elif fund_type == "港股基金":
            is_trading = self.weekday not in [5, 6]
            result["市场状态"] = "开市" if is_trading else "休市"
            result["数据状态"] = "实时交易数据" if is_trading else "昨日收盘数据"
            result["说明"] = "港股周末休市" if self.weekday in [5, 6] else "港股正常开市"
            result["数据时效性"] = "实时" if is_trading else "T-1日"
            
        elif fund_type == "QDII基金":
            result["市场状态"] = "依赖海外市场"
            result["数据状态"] = "T+1日净值或估算净值"
            result["说明"] = "QDII基金净值有延迟，非实时数据"
            result["数据时效性"] = "T+1日（有延迟）"
            
        elif fund_type == "债券基金":
            result["市场状态"] = "净值每日更新"
            result["数据状态"] = "昨日净值"
            result["说明"] = "债券基金净值每日更新一次"
            result["数据时效性"] = "T-1日"
            
        else:
            result["市场状态"] = "未知"
            result["数据状态"] = "需具体分析"
            result["说明"] = "基金类型未知"
            result["数据时效性"] = "未知"
        
        return result
    
    def get_fund_type(self, fund_code):
        """根据基金代码判断基金类型"""
        # A股基金
        a_share_codes = ["010990", "007467", "007520", "003547", "161725", "017811"]
        
        # 港股基金
        hk_codes = ["017126"]
        
        # QDII基金
        qdii_codes = ["017641", "019547", "019736"]
        
        # 商品期货基金
        commodity_codes = ["007911"]
        
        if fund_code in a_share_codes:
            return "A股基金"
        elif fund_code in hk_codes:
            return "港股基金"
        elif fund_code in qdii_codes:
            return "QDII基金"
        elif fund_code in commodity_codes:
            return "商品期货基金"
        else:
            return "其他基金"
    
    def generate_market_report(self):
        """生成市场状态报告"""
        status = self.get_market_status()
        
        report = []
        report.append("# 📊 **市场状态检查报告**")
        report.append(f"**报告时间**: {status['当前时间']}")
        report.append(f"**星期**: {status['星期']}")
        report.append("")
        
        report.append("## 🏛️ **各市场开市状态**")
        report.append("")
        
        for market, info in status["市场状态"].items():
            report.append(f"### {market}")
            report.append(f"- **是否开市**: {info['是否开市']}")
            report.append(f"- **状态说明**: {info['状态说明']}")
            report.append(f"- **交易时间**: {info['交易时间']}")
            report.append(f"- **数据状态**: {info['数据状态']}")
            report.append("")
        
        report.append("## ⚠️ **数据真实性说明**")
        report.append("")
        
        # 检查今日是否是交易日
        is_a_trading, a_reason = self.is_trading_day("A股")
        
        if not is_a_trading:
            report.append("### 🔴 **重要提醒**")
            report.append(f"今天是**{status['星期']}**，{a_reason}")
            report.append("")
            report.append("**当前显示的数据是**:")
            report.append("1. **A股基金**: 昨日收盘数据（非实时）")
            report.append("2. **港股基金**: 昨日收盘数据（非实时）")
            report.append("3. **QDII基金**: 前日净值或估算值（有延迟）")
            report.append("4. **债券基金**: 昨日净值")
            report.append("")
            report.append("**请勿将昨日数据误认为是今日实时涨跌！**")
        else:
            report.append("### 🟢 **正常交易日**")
            report.append("今天是正常交易日，数据为实时交易数据")
            report.append("")
        
        report.append("## 🔍 **您的持仓基金数据状态**")
        report.append("")
        
        # 检查持仓基金
        try:
            with open("personal_funds_config.json", 'r', encoding='utf-8') as f:
                config = json.load(f)
            holdings = config.get("personal_funds", {})
            
            report.append("| 基金代码 | 基金名称 | 类型 | 市场状态 | 数据状态 | 时效性 |")
            report.append("|----------|----------|------|----------|----------|--------|")
            
            for code, name in holdings.items():
                fund_status = self.check_fund_data_status(code)
                
                # 简化显示
                display_name = name[:10] + "..." if len(name) > 10 else name
                
                report.append(f"| `{code}` | {display_name} | {fund_status['基金类型']} | {fund_status['市场状态']} | {fund_status['数据状态']} | {fund_status['数据时效性']} |")
            
            report.append("")
            
        except Exception as e:
            report.append(f"持仓配置加载失败: {e}")
            report.append("")
        
        report.append("## 💡 **使用建议**")
        report.append("")
        report.append("1. **交易日**: 数据为实时，可参考操作")
        report.append("2. **休市日**: 数据为历史，仅供分析参考")
        report.append("3. **QDII基金**: 净值有T+1日延迟，非实时")
        report.append("4. **投资决策**: 请结合最新市场信息")
        report.append("")
        
        report.append("---")
        report.append(f"**报告生成**: {status['当前时间']}")
        report.append("**检查系统**: 市场状态检查器 v1.0")
        
        return "\n".join(report)

def main():
    """主函数"""
    checker = MarketChecker()
    
    print("🔍 市场状态检查系统")
    print("=" * 70)
    
    report = checker.generate_market_report()
    
    # 显示报告
    print(report)
    
    # 保存报告
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"market_status_report_{timestamp}.md"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ 市场状态报告已保存: {filename}")

if __name__ == "__main__":
    main()