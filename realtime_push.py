#!/usr/bin/env python3
"""
实时基金行情推送
获取实时数据并生成推送消息
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from real_fund_tracker import RealFundTracker
from datetime import datetime
import time

class RealtimeFundPusher:
    """实时基金行情推送器"""
    
    def __init__(self):
        self.tracker = RealFundTracker()
        
        # 重点关注基金（可以自定义）
        self.focus_funds = [
            "161725",  # 白酒
            "161028",  # 新能源
            "512000",  # 券商ETF
            "512880",  # 券商ETF2
            "159928",  # 消费ETF
            "510300",  # 沪深300
            "510500",  # 中证500
            "159915",  # 创业板
            "512480",  # 半导体
            "512660",  # 军工
            "512800",  # 银行
            "518880",  # 黄金
        ]
    
    def get_realtime_data_batch(self) -> list:
        """批量获取实时数据"""
        print("📡 获取实时基金数据...")
        
        results = []
        for code in self.focus_funds:
            try:
                data = self.tracker.get_real_time_data(code)
                if data:
                    results.append(data)
                    
                    # 显示进度
                    change = data.get('estimate_change', data.get('change_percent', 0))
                    icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
                    real_marker = "🌐" if data.get('is_real') else "💾"
                    print(f"  {real_marker}{icon} {data['name'][:15]:15} {change:+.2f}%")
                    
                # 避免请求过快
                time.sleep(0.5)
                
            except Exception as e:
                print(f"  ❌ {code} 获取失败: {e}")
        
        return results
    
    def generate_push_message(self, results: list) -> str:
        """生成推送消息"""
        if not results:
            return "📭 暂无实时数据"
        
        message = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 标题
        message.append(f"📈 **【实时基金行情速递】** {now}")
        message.append("")
        
        # 实时统计
        total = len(results)
        real_count = sum(1 for r in results if r.get('is_real'))
        
        up_count = sum(1 for r in results if r.get('estimate_change', r.get('change_percent', 0)) > 0)
        down_count = sum(1 for r in results if r.get('estimate_change', r.get('change_percent', 0)) < 0)
        flat_count = total - up_count - down_count
        
        message.append(f"📊 **实时统计**")
        message.append(f"• 监控基金: {total}只")
        message.append(f"• 实时数据: {real_count}只")
        message.append(f"• 🟢 上涨: {up_count}只")
        message.append(f"• 🔴 下跌: {down_count}只")
        message.append(f"• ⚪ 平盘: {flat_count}只")
        message.append("")
        
        # 实时涨跌榜
        sorted_results = sorted(results, key=lambda x: x.get('estimate_change', x.get('change_percent', 0)), reverse=True)
        
        if sorted_results:
            message.append("🏆 **实时涨幅TOP3**")
            for i, fund in enumerate(sorted_results[:3]):
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                real_marker = "🌐" if fund.get('is_real') else "💾"
                message.append(f"{i+1}. {real_marker} **{fund['name']}** {change_str}")
            message.append("")
            
            message.append("📉 **实时跌幅TOP3**")
            for i, fund in enumerate(sorted_results[-3:]):
                change = fund.get('estimate_change', fund.get('change_percent', 0))
                change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
                real_marker = "🌐" if fund.get('is_real') else "💾"
                message.append(f"{i+1}. {real_marker} **{fund['name']}** {change_str}")
            message.append("")
        
        # 重点关注基金
        message.append("🔥 **重点关注基金**")
        
        # 按涨跌幅绝对值排序，显示波动最大的
        volatile_funds = sorted(results, key=lambda x: abs(x.get('estimate_change', x.get('change_percent', 0))), reverse=True)[:5]
        
        for fund in volatile_funds:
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
            real_marker = "🌐" if fund.get('is_real') else "💾"
            message.append(f"{icon}{real_marker} **{fund['name']}** {change_str}")
        
        message.append("")
        
        # 市场情绪
        if up_count > down_count * 1.5:
            sentiment = "😊 偏乐观"
        elif down_count > up_count * 1.5:
            sentiment = "😐 偏谨慎"
        else:
            sentiment = "😐 震荡整理"
        
        message.append(f"💡 **市场情绪**: {sentiment}")
        
        # 数据状态
        if real_count < len(self.focus_funds):
            message.append(f"_📊 数据状态: {real_count}/{len(self.focus_funds)} 只基金为实时数据_")
        
        message.append(f"_⏰ 数据时间: {sorted_results[0].get('update_time', 'N/A') if sorted_results else 'N/A'}_")
        
        return "\n".join(message)
    
    def save_push_content(self, content: str):
        """保存推送内容"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"realtime_push_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 推送内容已保存: {filename}")
        return filename
    
    def run_once(self):
        """运行一次推送"""
        print("🚀 开始实时基金行情推送...")
        print("=" * 60)
        
        # 获取数据
        results = self.get_realtime_data_batch()
        
        if not results:
            print("❌ 未获取到数据")
            return None
        
        # 生成推送消息
        push_message = self.generate_push_message(results)
        
        # 保存内容
        self.save_push_content(push_message)
        
        # 显示推送内容
        print("\n" + "=" * 60)
        print("📤 推送内容:")
        print("=" * 60)
        print(push_message)
        print("=" * 60)
        
        return push_message
    
    def run_continuously(self, interval_minutes: int = 5, max_runs: int = None):
        """
        持续运行推送
        
        Args:
            interval_minutes: 间隔分钟数
            max_runs: 最大运行次数，None表示无限
        """
        import time
        
        print(f"🔄 开始持续推送，每{interval_minutes}分钟一次")
        if max_runs:
            print(f"   最多运行 {max_runs} 次")
        print("=" * 60)
        
        run_count = 0
        
        try:
            while True:
                run_count += 1
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                print(f"\n🔄 第{run_count}次推送 ({current_time})")
                print("-" * 60)
                
                # 运行一次推送
                self.run_once()
                
                # 检查是否达到最大次数
                if max_runs and run_count >= max_runs:
                    print(f"\n✅ 已完成 {max_runs} 次推送")
                    break
                
                # 等待下一次
                if interval_minutes > 0:
                    print(f"\n⏰ 等待 {interval_minutes} 分钟...")
                    time.sleep(interval_minutes * 60)
                else:
                    break
        
        except KeyboardInterrupt:
            print("\n\n⏹️ 推送已停止")
        
        print(f"\n✅ 推送完成，共运行 {run_count} 次")

def main():
    """主函数"""
    pusher = RealtimeFundPusher()
    
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "continuous":
            interval = int(sys.argv[2]) if len(sys.argv) > 2 else 5
            max_runs = int(sys.argv[3]) if len(sys.argv) > 3 else None
            pusher.run_continuously(interval_minutes=interval, max_runs=max_runs)
        elif sys.argv[1] == "test":
            # 测试模式，只运行一次
            pusher.run_once()
        else:
            print("用法:")
            print("  python realtime_push.py           # 运行一次")
            print("  python realtime_push.py test      # 测试模式")
            print("  python realtime_push.py continuous [间隔分钟] [最大次数]")
    else:
        # 默认运行一次
        pusher.run_once()
    
    print("\n🎯 后续操作:")
    print("  1. 设置定时任务自动推送")
    print("  2. 调整关注基金列表")
    print("  3. 优化数据获取策略")

if __name__ == "__main__":
    main()