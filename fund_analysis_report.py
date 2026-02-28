# 续接上文的 run_analysis 方法
    def run_analysis(self):
        """运行分析"""
        print("🚀 专业基金分析系统启动")
        print("=" * 80)
        
        # 生成报告
        report = self.generate_comprehensive_report()
        
        # 保存报告
        filename = self.save_report(report)
        
        # 显示报告摘要
        print("\n" + "=" * 80)
        print("📤 报告内容摘要:")
        print("=" * 80)
        
        # 显示关键部分
        lines = report.split('\n')
        
        # 显示标题和执行摘要
        print("\n".join(lines[:30]))
        
        print("\n" + "=" * 80)
        print("📊 关键分析要点:")
        
        # 提取关键分析
        key_points = []
        in_analysis_section = False
        for line in lines:
            if "## 🔍 **基金详细分析**" in line:
                in_analysis_section = True
            elif in_analysis_section and line.startswith("#### "):
                # 基金名称
                fund_name = line.replace("#### ", "").strip()
                key_points.append(f"\n{fund_name}")
            elif in_analysis_section and "**趋势预测**" in line:
                # 预测部分
                pass
            elif in_analysis_section and "• 短期" in line:
                key_points.append(f"  {line.strip()}")
            elif in_analysis_section and "• 中期" in line:
                key_points.append(f"  {line.strip()}")
            elif in_analysis_section and "• 长期" in line:
                key_points.append(f"  {line.strip()}")
            elif in_analysis_section and "**投资建议**" in line:
                key_points.append("  " + line.strip())
            elif in_analysis_section and line.startswith("  理由:"):
                key_points.append(f"  {line.strip()}")
        
        # 显示关键分析点
        for point in key_points[:20]:  # 只显示前20个关键点
            print(point)
        
        print("\n" + "=" * 80)
        print("💡 投资组合建议:")
        
        # 提取投资建议
        in_portfolio_section = False
        for line in lines:
            if "## 💰 **投资组合建议**" in line:
                in_portfolio_section = True
            elif in_portfolio_section and line.startswith("• "):
                print(line)
            elif in_portfolio_section and line.startswith("**⚠️") or line.startswith("**✅") or line.startswith("**🟡"):
                print(line)
            elif in_portfolio_section and line.startswith("1. **") or line.startswith("2. **") or line.startswith("3. **") or line.startswith("4. **"):
                print(line)
        
        print("\n" + "=" * 80)
        
        return report, filename

def main():
    """主函数"""
    analyzer = ProfessionalFundAnalyzer()
    
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        # 快速分析模式
        print("⚡ 快速分析模式...")
        
        # 获取数据
        data_result = analyzer.get_real_fund_data()
        real_data = data_result["real_data"]
        
        if not real_data:
            print("❌ 无真实数据可供分析")
            return
        
        # 快速摘要
        print("\n📊 快速分析摘要:")
        print("=" * 60)
        
        avg_change = sum(d["change"] for d in real_data.values()) / len(real_data)
        up_count = sum(1 for d in real_data.values() if d["change"] > 0)
        down_count = sum(1 for d in real_data.values() if d["change"] < 0)
        
        print(f"• 分析基金: {len(real_data)}只")
        print(f"• 平均涨跌: {avg_change:+.2f}%")
        print(f"• 上涨/下跌: {up_count}/{down_count}只")
        print("")
        
        # 各基金简要预测
        print("🔮 各基金简要预测:")
        for code, data in list(real_data.items())[:5]:  # 只显示前5只
            name = data["name"]
            change = data["change"]
            
            # 简单预测
            if change > 2:
                pred = "短期看涨，注意回调风险"
            elif change > 0:
                pred = "温和上涨，趋势向好"
            elif change < -2:
                pred = "短期调整，关注支撑"
            else:
                pred = "震荡整理，方向不明"
            
            icon = "🟢" if change > 0 else "🔴" if change < 0 else "⚪"
            change_str = f"+{change:.2f}%" if change > 0 else f"{change:.2f}%"
            print(f"  {icon} {name[:15]:15} {change_str:>10} → {pred}")
        
        if len(real_data) > 5:
            print(f"  ... 还有{len(real_data)-5}只基金")
        
    else:
        # 完整分析模式
        report, filename = analyzer.run_analysis()
        
        print(f"\n✅ 分析完成!")
        print(f"📁 完整报告已保存: {filename}")
        
        print("\n🎯 后续操作:")
        print(f"  1. 查看完整报告: cat {filename}")
        print("  2. 快速分析模式: python fund_analysis_report.py quick")
        print("  3. 设置定期分析: crontab -e")
        print("  4. 调整持仓基金: python personal_fund_pusher.py list")

if __name__ == "__main__":
    main()