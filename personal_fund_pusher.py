#!/usr/bin/env python3
"""
个人基金持仓推送系统
包含主包的自选基金 + 热门基金
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time

class PersonalFundPusher:
    """个人基金持仓推送器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        
        # ============================================
        # 主包的自选基金（需要你提供基金代码）
        # ============================================
        self.personal_funds = {
            # 格式: "基金代码": "基金名称"
            # 请在这里添加你的基金代码
            
            # 示例（请替换为你的实际持仓）：
            "000001": "华夏成长混合",
            "000002": "华夏大盘精选",
            "110022": "易方达消费行业",
            "161005": "富国天惠成长混合",
            "163402": "兴全趋势投资",
            "163406": "兴全合润混合",
            "519066": "汇添富蓝筹稳健",
            "519697": "交银优势行业",
            "519712": "交银阿尔法核心",
            "519736": "交银新成长",
        }
        
        # ============================================
        # 热门基金（作为参考）
        # ============================================
        self.popular_funds = {
            "161725": "招商中证白酒指数",
            "161028": "富国中证新能源汽车",
            "512000": "华宝券商ETF",
            "159928": "汇添富消费ETF",
            "510300": "沪深300ETF",
            "510500": "中证500ETF",
            "159915": "创业板ETF",
            "512480": "半导体ETF",
            "512660": "军工ETF",
            "512800": "银行ETF",
            "518880": "黄金ETF",
        }
        
        # 推送配置
        self.push_config = {
            "include_personal": True,      # 包含个人持仓
            "include_popular": True,       # 包含热门基金
            "max_funds_per_push": 20,      # 每次推送最多基金数
            "sort_by": "change",           # 排序方式: change|name|code
        }
    
    def add_personal_fund(self, fund_code: str, fund_name: str = None):
        """添加个人基金"""
        if not fund_name:
            # 尝试获取基金名称
            data = self.tracker.get_real_time_data(fund_code)
            fund_name = data.get('name', f"基金{fund_code}") if data else f"基金{fund_code}"
        
        self.personal_funds[fund_code] = fund_name
        print(f"✅ 添加个人基金: {fund_code} - {fund_name}")
    
    def remove_personal_fund(self, fund_code: str):
        """移除个人基金"""
        if fund_code in self.personal_funds:
            name = self.personal_funds.pop(fund_code)
            print(f"✅ 移除个人基金: {fund_code} - {name}")
        else:
            print(f"⚠️  基金 {fund_code} 不在个人基金列表中")
    
    def get_all_funds_to_monitor(self) -> dict:
        """获取所有需要监控的基金"""
        all_funds = {}
        
        if self.push_config["include_personal"]:
            all_funds.update(self.personal_funds)
        
        if self.push_config["include_popular"]:
            all_funds.update(self.popular_funds)
        
        # 限制数量
        if len(all_funds) > self.push_config["max_funds_per_push"]:
            # 优先保留个人基金
            personal_keys = list(self.personal_funds.keys())[:self.push_config["max_funds_per_push"]]
            popular_keys = list(self.popular_funds.keys())[:self.push_config["max_funds_per_push"] - len(personal_keys)]
            
            limited_funds = {}
            for code in personal_keys + popular_keys:
                if code in self.personal_funds:
                    limited_funds[code] = self.personal_funds[code]
                elif code in self.popular_funds:
                    limited_funds[code] = self.popular_funds[code]
            
            return limited_funds
        
        return all_funds
    
    def get_fund_data_batch(self) -> list:
        """批量获取基金数据"""
        funds_to_monitor = self.get_all_funds_to_monitor()
        
        print(f"📡 获取基金数据 ({len(funds_to_monitor)}只)...")
        print("=" * 60)
        
        results = []
        personal_results = []
        popular_results = []
        
        for code, name in funds_to_monitor.items():
            try:
                data = self.tracker.get_real_time_data(code)
                if data:
                    # 添加分类信息
                    if code in self.personal_funds:
                        data["category"] = "personal"
                        personal_results.append(data)
                    else:
                        data["category"] = "popular"
                        popular_results.append(data)
                    
                    results.append(data)
                    
                    # 显示进度
                    change = data.get('estimate_change', data.get('change_percent', 0))
                    icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                    real_marker = "🌟" if data["category"] == "personal" else "🔥"
                    source_marker = "🌐" if data.get('is_real') else "💾"
                    
                    print(f"  {real_marker}{source_marker}{icon} {data['name'][:15]:15} {change:+.2f}%")
                    
                # 避免请求过快
                time.sleep(0.3)
                
            except Exception as e:
                print(f"  ❌ {code}({name[:10]}) 获取失败: {e}")
        
        return results, personal_results, popular_results
    
    def generate_personal_push_message(self, results: list, personal_results: list, popular_results: list) -> str:
        """生成个人持仓推送消息"""
        if not results:
            return "📭 暂无基金数据"
        
        message = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 标题
        message.append(f"📈 **【个人基金持仓行情】** {now}")
        message.append("")
        
        # 持仓统计
        total_personal = len(personal_results)
        total_popular = len(popular_results)
        total_all = len(results)
        
        message.append(f"📊 **持仓统计**")
        message.append(f"• 个人持仓: {total_personal}只")
        message.append(f"• 热门参考: {total_popular}只")
        message.append(f"• 合计监控: {total_all}只")
        message.append("")
        
        # 个人持仓表现
        if personal_results:
            message.append("🌟 **个人持仓表现**")
            
            # 按涨跌幅排序
            sorted_personal = sorted(personal_results, key=lambda x: x.get('estimate_change', x.get('change_percent', 0)), reverse=True)
            
            # 持仓涨跌榜
            if len(sorted_personal) >= 3:
                message.append("🏆 **持仓涨幅TOP3**")
                for i, fund in enumerate(sorted_personal[:3]):
                    change = fund.get('estimate_change', fund.get('change_percent', 0))
                    change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                    message.append(f"{i+1}. **{fund['name']}** {change_str}")
                message.append("")
                
                message.append("📉 **持仓跌幅TOP3**")
                for i, fund in enumerate(sorted_personal[-3:]):
                    change = fund.get('estimate_change', fund.get('change_percent', 0))
                    change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                    message.append(f"{i+1}. **{fund['name']}** {change_str}")
                message.append("")
            
            # 持仓盈亏概览
            message.append("💰 **持仓盈亏概览**")
            
            up_count = sum(1 for r in personal_results if r.get('estimate_change', r.get('change_percent', 0)) > 0)
            down_count = sum(1 for r in personal_results if r.get('estimate_change', r.get('change_percent', 0)) < 0)
            flat_count = total_personal - up_count - down_count
            
            message.append(f"• 🟢 上涨: {up_count}只")
            message.append(f"• 🔴 下跌: {down_count}只")
            message.append(f"• ⚪ 平盘: {flat_count}只")
            
            # 平均涨跌幅
            if personal_results:
                avg_change = sum(r.get('estimate_change', r.get('change_percent', 0)) for r in personal_results) / total_personal
                avg_str = f"+{avg_change:.2f}%" if avg_change > 0 else f"{avg_change:.2f}%"
                message.append(f"• 📈 平均涨跌: {avg_str}")
            
            message.append("")
        
        # 热门基金参考
        if popular_results:
            message.append("🔥 **热门基金参考**")
            
            # 热门基金涨跌榜
            sorted_popular = sorted(popular_results, key=lambda x: abs(x.get('estimate_change', x.get('change_percent', 0))), reverse=True)[:5]
            
            for fund in sorted_popular:
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                if change > 1:
                    icon = "🟢📈"
                elif change < -1:
                    icon = "🔴📉"
                elif change > 0:
                    icon = "🟢"
                elif change < 0:
                    icon = "🔴"
                else:
                    icon = "⚪"
                
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                message.append(f"{icon} **{fund['name']}** {change_str}")
            
            message.append("")
        
        # 市场情绪与建议
        if personal_results:
            up_count = sum(1 for r in personal_results if r.get('estimate_change', r.get('change_percent', 0)) > 0)
            down_count = sum(1 for r in personal_results if r.get('estimate_change', r.get('change_percent', 0)) < 0)
            
            if up_count > down_count * 1.5:
                sentiment = "😊 持仓偏乐观"
                suggestion = "可考虑持有或逢低加仓"
            elif down_count > up_count * 1.5:
                sentiment = "😐 持仓偏谨慎"
                suggestion = "注意风险控制"
            else:
                sentiment = "😐 持仓震荡整理"
                suggestion = "保持观察，均衡配置"
            
            message.append(f"💡 **持仓情绪**: {sentiment}")
            message.append(f"💡 **操作建议**: {suggestion}")
            message.append("")
        
        # 数据说明
        real_count = sum(1 for r in results if r.get('is_real'))
        message.append(f"_📊 数据状态: {real_count}/{total_all} 只基金为实时数据_")
        
        if results:
            latest_time = max(r.get('update_time', '') for r in results)
            if latest_time:
                message.append(f"_⏰ 数据时间: {latest_time}_")
        
        return "\n".join(message)
    
    def save_personal_funds_config(self):
        """保存个人基金配置"""
        config_file = "personal_funds_config.json"
        import json
        
        config = {
            "personal_funds": self.personal_funds,
            "push_config": self.push_config,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 个人基金配置已保存: {config_file}")
    
    def load_personal_funds_config(self):
        """加载个人基金配置"""
        config_file = "personal_funds_config.json"
        import json
        import os
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                self.personal_funds = config.get("personal_funds", {})
                self.push_config = config.get("push_config", self.push_config)
                
                print(f"✅ 个人基金配置已加载: {len(self.personal_funds)} 只基金")
                return True
            except Exception as e:
                print(f"❌ 加载配置失败: {e}")
        
        return False
    
    def run_personal_push(self):
        """运行个人持仓推送"""
        print("🚀 个人基金持仓推送开始...")
        print("=" * 60)
        
        # 显示当前配置
        print(f"📋 当前配置:")
        print(f"   个人持仓: {len(self.personal_funds)} 只基金")
        print(f"   热门参考: {len(self.popular_funds)} 只基金")
        print("=" * 60)
        
        # 获取数据
        results, personal_results, popular_results = self.get_fund_data_batch()
        
        if not results:
            print("❌ 未获取到数据")
            return None
        
        # 生成推送消息
        push_message = self.generate_personal_push_message(results, personal_results, popular_results)
        
        # 保存推送内容
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"personal_push_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(push_message)
        
        print(f"✅ 推送内容已保存: {filename}")
        
        # 显示推送内容
        print("\n" + "=" * 60)
        print("📤 推送内容预览:")
        print("=" * 60)
        print(push_message)
        print("=" * 60)
        
        return push_message

def main():
    """主函数"""
    pusher = PersonalFundPusher()
    
    # 尝试加载配置
    pusher.load_personal_funds_config()
    
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "add":
            # 添加基金
            if len(sys.argv) >= 3:
                fund_code = sys.argv[2]
                fund_name = sys.argv[3] if len(sys.argv) >= 4 else None
                pusher.add_personal_fund(fund_code, fund_name)
                pusher.save_personal_funds_config()
            else:
                print("用法: python personal_fund_pusher.py add <基金代码> [基金名称]")
        
        elif sys.argv[1] == "remove":
            # 移除基金
            if len(sys.argv) >= 3:
                fund_code = sys.argv[2]
                pusher.remove_personal_fund(fund_code)
                pusher.save_personal_funds_config()
            else:
                print("用法: python personal_fund_pusher.py remove <基金代码>")
        
        elif sys.argv[1] == "list":
            # 列出基金
            print("🌟 个人持仓基金列表:")
            for code, name in pusher.personal_funds.items():
                print(f"  {code}: {name}")
            print(f"总计: {len(pusher.personal_funds)} 只基金")
        
        elif sys.argv[1] == "config":
            # 显示配置
            print("⚙️ 推送配置:")
            for key, value in pusher.push_config.items():
                print(f"  {key}: {value}")
        
        else:
            print("用法:")
            print("  python personal_fund_pusher.py             # 运行推送")
            print("  python personal_fund_pusher.py add <代码> [名称]  # 添加基金")
            print("  python personal_fund_pusher.py remove <代码>     # 移除基金")
            print("  python personal_fund_pusher.py list             # 列出基金")
            print("  python personal_fund_pusher.py config           # 显示配置")
    else:
        # 运行推送
        pusher.run_personal_push()
        
        # 保存配置
        pusher.save_personal_funds_config()
    
    print("\n🎯 后续操作:")
    print("  1. 添加你的基金持仓: python personal_fund_pusher.py add <基金代码>")
    print("  2. 设置定时推送任务")
    print("  3. 调整推送配置")

if __name__ == "__main__":
    main()