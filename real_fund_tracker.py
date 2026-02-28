#!/usr/bin/env python3
"""
实时基金行情跟踪器
使用东方财富API获取实时数据
"""
import requests
import json
import re
from datetime import datetime
import time
from typing import Dict, List, Optional, Tuple
# 移除了pandas依赖，使用纯Python实现

class RealFundTracker:
    """实时基金行情跟踪器"""
    
    def __init__(self):
        # 热门基金列表（代码和名称）
        self.fund_list = {
            # 行业指数基金
            "161725": "招商中证白酒指数(LOF)A",
            "161028": "富国中证新能源汽车指数(LOF)A",
            "501010": "汇添富中证主要消费ETF联接A",
            "512000": "华宝中证全指证券公司ETF",
            "512880": "国泰中证全指证券公司ETF",
            "512800": "华宝中证银行ETF",
            "512660": "国泰中证军工ETF",
            "512480": "国联安中证全指半导体ETF",
            "515000": "华宝中证科技龙头ETF",
            "159928": "汇添富中证主要消费ETF",
            
            # 行业ETF
            "159939": "广发中证全指信息技术ETF",
            "159938": "广发中证全指医药卫生ETF",
            "159933": "国投瑞银沪深300金融地产ETF",
            "159981": "建信易盛能源化工期货ETF",
            "159944": "广发中证全指原材料ETF",
            "159953": "广发中证全指工业ETF",
            "159936": "广发中证全指可选消费ETF",
            "159942": "华润元大中创100ETF",
            "159956": "建信创业板ETF",
            
            # 宽基指数
            "510300": "华泰柏瑞沪深300ETF",
            "510500": "南方中证500ETF",
            "510050": "华夏上证50ETF",
            "159915": "易方达创业板ETF",
            "159919": "嘉实沪深300ETF",
            
            # 商品基金
            "518880": "华安黄金ETF",
            "159937": "博时黄金ETF",
            "161116": "易方达黄金主题",
        }
        
        # API配置
        self.api_endpoints = {
            "eastmoney": "http://fundgz.1234567.com.cn/js/{code}.js",
            "sina": "http://hq.sinajs.cn/list=of_{code}",
            "tencent": "http://qt.gtimg.cn/q=of{code}",
        }
        
        # 缓存数据（避免频繁请求）
        self.cache = {}
        self.cache_timeout = 60  # 缓存60秒
    
    def get_real_time_data_eastmoney(self, fund_code: str) -> Optional[Dict]:
        """
        使用东方财富API获取实时数据
        API: http://fundgz.1234567.com.cn/js/161725.js
        返回JSONP格式: jsonpgz({...})
        """
        try:
            url = self.api_endpoints["eastmoney"].format(code=fund_code)
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                content = response.text
                
                # 解析JSONP格式
                if content.startswith("jsonpgz(") and content.endswith(");"):
                    json_str = content[8:-2]
                    data = json.loads(json_str)
                    
                    # 解析数据
                    return {
                        "fund_code": fund_code,
                        "name": data.get("name", ""),
                        "nav": float(data.get("dwjz", 0)),  # 单位净值
                        "estimate_nav": float(data.get("gsz", 0)),  # 估算净值
                        "estimate_change": float(data.get("gszzl", 0)),  # 估算涨跌幅
                        "update_time": data.get("gztime", ""),
                        "source": "eastmoney",
                        "is_real": True
                    }
            return None
            
        except Exception as e:
            print(f"东方财富API请求失败 {fund_code}: {e}")
            return None
    
    def get_real_time_data_sina(self, fund_code: str) -> Optional[Dict]:
        """
        使用新浪财经API获取实时数据
        API: http://hq.sinajs.cn/list=of_161725
        返回CSV格式
        """
        try:
            url = self.api_endpoints["sina"].format(code=fund_code)
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                content = response.text
                
                # 新浪返回格式: var hq_str_of_161725="基金名称,净值,涨跌,涨幅,时间,...";
                if "var hq_str_of_" in content:
                    # 提取数据部分
                    match = re.search(r'="(.*?)"', content)
                    if match:
                        data_str = match.group(1)
                        parts = data_str.split(",")
                        
                        if len(parts) >= 5:
                            return {
                                "fund_code": fund_code,
                                "name": parts[0],
                                "nav": float(parts[1]) if parts[1] else 0,
                                "change": float(parts[2]) if parts[2] else 0,
                                "change_percent": float(parts[3]) if parts[3] else 0,
                                "update_time": parts[4],
                                "source": "sina",
                                "is_real": True
                            }
            return None
            
        except Exception as e:
            print(f"新浪财经API请求失败 {fund_code}: {e}")
            return None
    
    def get_real_time_data(self, fund_code: str, retry: int = 2) -> Optional[Dict]:
        """
        获取实时数据（多源尝试）
        """
        # 检查缓存
        cache_key = f"{fund_code}_{int(time.time() / self.cache_timeout)}"
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # 尝试多个数据源
        data = None
        sources = ["eastmoney", "sina"]  # 按优先级尝试
        
        for source in sources:
            if source == "eastmoney":
                data = self.get_real_time_data_eastmoney(fund_code)
            elif source == "sina":
                data = self.get_real_time_data_sina(fund_code)
            
            if data:
                break
        
        # 如果都没有获取到，使用模拟数据作为fallback
        if not data:
            data = self.get_mock_data(fund_code)
        
        # 缓存数据
        if data:
            self.cache[cache_key] = data
        
        return data
    
    def get_mock_data(self, fund_code: str) -> Dict:
        """模拟数据（备用）"""
        import random
        
        name = self.fund_list.get(fund_code, f"基金{fund_code}")
        
        # 模拟实时涨跌（-5% 到 +5%）
        change_percent = round(random.uniform(-5, 5), 2)
        
        # 模拟净值
        base_nav = random.uniform(1.0, 3.0)
        nav = round(base_nav * (1 + change_percent / 100), 4)
        
        return {
            "fund_code": fund_code,
            "name": name,
            "nav": nav,
            "estimate_nav": nav,
            "estimate_change": change_percent,
            "change_percent": change_percent,
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": "mock",
            "is_real": False
        }
    
    def monitor_funds(self, fund_codes: List[str] = None, interval: int = 10) -> List[Dict]:
        """
        监控多个基金的实时行情
        
        Args:
            fund_codes: 基金代码列表，如果为None则监控所有
            interval: 更新间隔（秒）
            
        Returns:
            基金数据列表
        """
        if fund_codes is None:
            fund_codes = list(self.fund_list.keys())[:10]  # 默认监控前10个
        
        print(f"📊 开始监控 {len(fund_codes)} 只基金（每{interval}秒更新）...")
        print("=" * 70)
        
        results = []
        for code in fund_codes:
            data = self.get_real_time_data(code)
            if data:
                results.append(data)
                
                # 显示实时行情
                name_display = data['name'][:10] if len(data['name']) > 10 else data['name']
                change = data.get('estimate_change', data.get('change_percent', 0))
                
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
                print(f"{real_marker}{icon} {name_display:15} {change_str:>10} {data.get('update_time', 'N/A')}")
        
        return results
    
    def get_top_performers(self, results: List[Dict], top_n: int = 5) -> Tuple[List[Dict], List[Dict]]:
        """获取表现最好和最差的基金"""
        if not results:
            return [], []
        
        # 按涨跌幅排序
        sorted_results = sorted(results, key=lambda x: x.get('estimate_change', x.get('change_percent', 0)), reverse=True)
        
        top_gainers = sorted_results[:top_n]
        top_losers = sorted_results[-top_n:]
        
        return top_gainers, top_losers
    
    def generate_realtime_report(self, results: List[Dict]) -> str:
        """生成实时行情报告"""
        if not results:
            return "暂无数据"
        
        report = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 标题
        report.append(f"📈 **【实时基金行情】** {now}")
        report.append("")
        
        # 统计
        total = len(results)
        real_count = sum(1 for r in results if r.get('is_real'))
        mock_count = total - real_count
        
        up_count = sum(1 for r in results if r.get('estimate_change', r.get('change_percent', 0)) > 0)
        down_count = sum(1 for r in results if r.get('estimate_change', r.get('change_percent', 0)) < 0)
        flat_count = total - up_count - down_count
        
        report.append(f"📊 **监控统计**")
        report.append(f"• 基金数量: {total}只")
        report.append(f"• 实时数据: {real_count}只 | 模拟数据: {mock_count}只")
        report.append(f"• 🟢 上涨: {up_count}只 | 🔴 下跌: {down_count}只 | ⚪ 平盘: {flat_count}只")
        report.append("")
        
        # 实时涨跌榜
        top_gainers, top_losers = self.get_top_performers(results, 3)
        
        if top_gainers:
            report.append("🏆 **实时涨幅榜**")
            for i, fund in enumerate(top_gainers):
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                real_marker = "🌐" if fund.get('is_real') else "💾"
                report.append(f"{i+1}. {real_marker} **{fund['name']}** {change_str}")
            report.append("")
        
        if top_losers:
            report.append("📉 **实时跌幅榜**")
            for i, fund in enumerate(top_losers):
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                real_marker = "🌐" if fund.get('is_real') else "💾"
                report.append(f"{i+1}. {real_marker} **{fund['name']}** {change_str}")
            report.append("")
        
        # 热门基金实时表现
        report.append("🔥 **热门基金实时**")
        hot_funds = [f for f in results if f['fund_code'] in ["161725", "161028", "512000", "512880", "159928"]]
        
        for fund in hot_funds:
            change = fund.get('estimate_change', fund.get('change_percent', 0))
            if change > 1:
                icon = "🟢"
            elif change < -1:
                icon = "🔴"
            else:
                icon = "⚪"
            
            change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
            real_marker = "🌐" if fund.get('is_real') else "💾"
            report.append(f"{icon}{real_marker} **{fund['name']}** {change_str}")
        
        report.append("")
        
        # 数据来源说明
        if mock_count > 0:
            report.append("_💡 提示: 部分基金使用模拟数据，实时数据需要配置API密钥_")
        
        report.append(f"_⏰ 更新时间: {now}_")
        
        return "\n".join(report)
    
    def continuous_monitoring(self, interval: int = 30, duration: int = 300):
        """
        持续监控（用于测试）
        
        Args:
            interval: 更新间隔（秒）
            duration: 监控持续时间（秒）
        """
        import time
        
        print(f"🔄 开始持续监控，每{interval}秒更新，持续{duration}秒...")
        print("=" * 70)
        
        start_time = time.time()
        update_count = 0
        
        try:
            while time.time() - start_time < duration:
                update_count += 1
                print(f"\n🔄 第{update_count}次更新 {datetime.now().strftime('%H:%M:%S')}")
                print("-" * 70)
                
                # 获取数据
                results = self.monitor_funds(interval=interval)
                
                # 生成报告
                report = self.generate_realtime_report(results)
                
                # 保存报告
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                with open(f"realtime_report_{timestamp}.txt", "w", encoding="utf-8") as f:
                    f.write(report)
                
                # 等待下一次更新
                if time.time() - start_time < duration:
                    time.sleep(interval)
        
        except KeyboardInterrupt:
            print("\n\n⏹️ 监控已停止")
        
        total_time = time.time() - start_time
        print(f"\n✅ 监控完成")
        print(f"   总时长: {total_time:.0f}秒")
        print(f"   更新次数: {update_count}次")
        print(f"   报告文件: realtime_report_*.txt")

def main():
    """主函数"""
    print("🚀 实时基金行情跟踪器")
    print("=" * 70)
    
    tracker = RealFundTracker()
    
    # 测试实时数据
    print("🔍 测试实时数据获取...")
    
    # 测试几个热门基金
    test_codes = ["161725", "161028", "512000", "512880", "159928", "510300"]
    
    results = []
    for code in test_codes:
        data = tracker.get_real_time_data(code)
        if data:
            results.append(data)
            
            # 显示结果
            change = data.get('estimate_change', data.get('change_percent', 0))
            real_marker = "🌐" if data.get('is_real') else "💾"
            
            if change > 0:
                icon = "🟢"
                change_str = f"+{change:.2f}%"
            elif change < 0:
                icon = "🔴"
                change_str = f"{change:.2f}%"
            else:
                icon = "⚪"
                change_str = "0.00%"
            
            print(f"{real_marker}{icon} {data['name'][:20]:20} {change_str:>10} {data.get('update_time', 'N/A')}")
    
    # 生成报告
    if results:
        print("\n" + "=" * 70)
        report = tracker.generate_realtime_report(results)
        print(report)
        
        # 保存报告
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        with open(f"realtime_fund_report_{timestamp}.txt", "w", encoding="utf-8") as f:
            f.write(report)
        print(f"✅ 报告已保存: realtime_fund_report_{timestamp}.txt")
    
    print("\n🎯 使用说明:")
    print("   1. 监控所有基金: tracker.monitor_funds()")
    print("   2. 持续监控: tracker.continuous_monitoring(interval=30, duration=300)")
    print("   3. 获取单个基金: tracker.get_real_time_data('161725')")
    print("\n⚠️  注意: 免费API有频率限制，建议间隔30秒以上")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "monitor":
        tracker = RealFundTracker()
        tracker.continuous_monitoring(interval=30, duration=300)
    else:
        main()