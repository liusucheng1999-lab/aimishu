#!/usr/bin/env python3
"""
止盈策略计算器
根据涨幅、风险偏好、市场环境计算最佳止盈比例
"""
import math

class ProfitTakingCalculator:
    """止盈计算器"""
    
    def __init__(self):
        # 风险偏好等级
        self.risk_profiles = {
            "保守型": {
                "target_return": 0.10,  # 10%目标收益
                "max_loss": 0.05,       # 最大承受5%亏损
                "take_profit_ratio": 0.3,  # 达到目标后止盈30%
                "description": "低风险承受，稳健操作"
            },
            "稳健型": {
                "target_return": 0.15,  # 15%目标收益
                "max_loss": 0.08,       # 最大承受8%亏损
                "take_profit_ratio": 0.4,  # 达到目标后止盈40%
                "description": "中等风险，平衡收益与风险"
            },
            "激进型": {
                "target_return": 0.20,  # 20%目标收益
                "max_loss": 0.12,       # 最大承受12%亏损
                "take_profit_ratio": 0.5,  # 达到目标后止盈50%
                "description": "高风险承受，追求高收益"
            }
        }
        
        # 基金类型影响因子
        self.fund_factors = {
            "高风险科技": 1.2,   # 波动大，止盈比例可适当提高
            "周期行业": 1.1,     # 周期性波动
            "消费蓝筹": 1.0,     # 基准
            "低波红利": 0.9,     # 波动小，可长期持有
            "债券基金": 0.8,     # 稳健型，少止盈
            "货币基金": 0.7,     # 几乎不需要止盈
        }
        
        # 市场环境因子
        self.market_factors = {
            "牛市": 0.8,      # 牛市可少止盈，让利润奔跑
            "震荡市": 1.0,    # 基准
            "熊市": 1.2,      # 熊市应多止盈，落袋为安
            "反弹市": 1.1,    # 反弹行情，及时止盈
        }
    
    def calculate_profit_taking(self, 
                               current_gain: float,      # 当前涨幅（如5.5%输入0.055）
                               position_size: float,     # 持仓金额（如2000元）
                               risk_profile: str = "稳健型",
                               fund_type: str = "消费蓝筹",
                               market_condition: str = "震荡市",
                               hold_period_days: int = 30) -> dict:
        """
        计算止盈比例和金额
        
        Args:
            current_gain: 当前涨幅（小数，如5.5%输入0.055）
            position_size: 持仓金额（元）
            risk_profile: 风险偏好（保守型/稳健型/激进型）
            fund_type: 基金类型
            market_condition: 市场环境
            hold_period_days: 持有天数
        
        Returns:
            止盈建议字典
        """
        # 获取配置
        profile = self.risk_profiles.get(risk_profile, self.risk_profiles["稳健型"])
        fund_factor = self.fund_factors.get(fund_type, 1.0)
        market_factor = self.market_factors.get(market_condition, 1.0)
        
        # 当前盈利金额
        current_profit = position_size * current_gain
        
        # 基础止盈比例
        base_ratio = profile["take_profit_ratio"]
        
        # 调整因子
        # 1. 涨幅越大，止盈比例越高
        gain_factor = min(1.0 + current_gain * 5, 1.5)  # 涨幅每增加10%，止盈比例增加5%
        
        # 2. 持有时间越长，止盈比例可适当降低
        time_factor = 1.0
        if hold_period_days > 180:  # 持有超过半年
            time_factor = 0.9
        elif hold_period_days < 30:  # 持有不足一个月
            time_factor = 1.1
        
        # 3. 基金类型和市场环境因子
        type_factor = fund_factor
        market_f = market_factor
        
        # 计算最终止盈比例
        final_ratio = base_ratio * gain_factor * time_factor * type_factor * market_f
        final_ratio = max(0.1, min(0.8, final_ratio))  # 限制在10%-80%之间
        
        # 计算止盈金额
        take_profit_amount = position_size * final_ratio
        take_profit_profit = current_profit * final_ratio
        
        # 剩余持仓
        remaining_position = position_size - take_profit_amount
        
        # 生成建议
        suggestions = []
        
        if current_gain >= profile["target_return"]:
            suggestions.append(f"✅ 已达到目标收益率{profile['target_return']*100:.1f}%，建议执行止盈")
        else:
            suggestions.append(f"🟡 未达目标收益率{profile['target_return']*100:.1f}%，可考虑部分止盈")
        
        if current_gain > 0.1:  # 涨幅超过10%
            suggestions.append("📈 涨幅较大，建议锁定部分利润")
        
        if fund_type in ["高风险科技", "周期行业"]:
            suggestions.append("⚠️ 该基金波动较大，建议及时止盈")
        
        if market_condition == "熊市":
            suggestions.append("🐻 熊市环境，建议落袋为安")
        elif market_condition == "牛市":
            suggestions.append("🐂 牛市环境，可让利润奔跑，少止盈")
        
        return {
            "当前涨幅": f"{current_gain*100:.2f}%",
            "持仓金额": f"{position_size:.2f}元",
            "当前盈利": f"{current_profit:.2f}元",
            "风险偏好": risk_profile,
            "基金类型": fund_type,
            "市场环境": market_condition,
            "持有天数": hold_period_days,
            "推荐止盈比例": f"{final_ratio*100:.1f}%",
            "止盈金额": f"{take_profit_amount:.2f}元",
            "锁定利润": f"{take_profit_profit:.2f}元",
            "剩余持仓": f"{remaining_position:.2f}元",
            "剩余比例": f"{(1-final_ratio)*100:.1f}%",
            "操作建议": suggestions,
            "详细说明": self.generate_explanation(current_gain, final_ratio, profile, fund_type)
        }
    
    def generate_explanation(self, gain, ratio, profile, fund_type):
        """生成详细说明"""
        explanations = []
        
        explanations.append(f"**止盈策略分析**:")
        explanations.append(f"1. 基于{profile['description']}配置")
        explanations.append(f"2. 当前涨幅{gain*100:.1f}% {'超过' if gain >= profile['target_return'] else '未达到'}目标收益率{profile['target_return']*100:.1f}%")
        
        if ratio > 0.5:
            explanations.append(f"3. 建议止盈比例较高({ratio*100:.1f}%)，原因:")
            if gain > 0.1:
                explanations.append("   • 涨幅较大，锁定利润")
            if fund_type in ["高风险科技", "周期行业"]:
                explanations.append("   • 基金波动性大，风险较高")
        elif ratio < 0.3:
            explanations.append(f"3. 建议止盈比例较低({ratio*100:.1f}%)，原因:")
            if gain < 0.05:
                explanations.append("   • 涨幅较小，可继续持有")
            if fund_type in ["债券基金", "低波红利"]:
                explanations.append("   • 基金稳健，适合长期持有")
        else:
            explanations.append(f"3. 建议止盈比例适中({ratio*100:.1f}%)，平衡收益与风险")
        
        explanations.append(f"4. 止盈后保留{(1-ratio)*100:.1f}%仓位，继续参与后续行情")
        
        return "\n".join(explanations)
    
    def show_all_scenarios(self, current_gain=0.055, position_size=2000):
        """显示所有场景"""
        print("🧮 止盈策略计算器 - 多场景分析")
        print("=" * 70)
        print(f"假设条件: 涨幅{current_gain*100:.1f}%，持仓{position_size}元")
        print("=" * 70)
        
        scenarios = [
            ("保守型", "低波红利", "震荡市", 60),
            ("稳健型", "消费蓝筹", "震荡市", 90),
            ("激进型", "高风险科技", "牛市", 30),
            ("稳健型", "周期行业", "熊市", 120),
            ("保守型", "债券基金", "震荡市", 180),
        ]
        
        for risk, fund_type, market, days in scenarios:
            result = self.calculate_profit_taking(
                current_gain, position_size, risk, fund_type, market, days
            )
            
            print(f"\n📊 场景: {risk} | {fund_type} | {market} | 持有{days}天")
            print(f"   止盈比例: {result['推荐止盈比例']}")
            print(f"   止盈金额: {result['止盈金额']}")
            print(f"   锁定利润: {result['锁定利润']}")
            print(f"   剩余持仓: {result['剩余持仓']}")
        
        print("\n" + "=" * 70)
        print("💡 通用建议:")
        print("1. 涨幅<5%: 建议持有观察")
        print("2. 涨幅5-10%: 止盈20-40%")
        print("3. 涨幅10-20%: 止盈30-50%")
        print("4. 涨幅>20%: 止盈50-70%")

def main():
    """主函数"""
    calculator = ProfitTakingCalculator()
    
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "scenarios":
            # 显示多场景分析
            calculator.show_all_scenarios()
        else:
            # 自定义计算
            try:
                gain = float(sys.argv[1]) / 100  # 输入百分比转小数
                amount = float(sys.argv[2]) if len(sys.argv) > 2 else 2000
                risk = sys.argv[3] if len(sys.argv) > 3 else "稳健型"
                fund_type = sys.argv[4] if len(sys.argv) > 4 else "消费蓝筹"
                market = sys.argv[5] if len(sys.argv) > 5 else "震荡市"
                days = int(sys.argv[6]) if len(sys.argv) > 6 else 30
                
                result = calculator.calculate_profit_taking(
                    gain, amount, risk, fund_type, market, days
                )
                
                print("🧮 止盈策略计算结果")
                print("=" * 60)
                for key, value in result.items():
                    if key == "操作建议":
                        print(f"\n💡 {key}:")
                        for suggestion in value:
                            print(f"  • {suggestion}")
                    elif key == "详细说明":
                        print(f"\n📝 {key}:")
                        for line in value.split('\n'):
                            print(f"  {line}")
                    else:
                        print(f"{key}: {value}")
                
            except Exception as e:
                print(f"❌ 参数错误: {e}")
                print("用法: python profit_taking_calculator.py <涨幅%> [持仓金额] [风险偏好] [基金类型] [市场环境] [持有天数]")
                print("示例: python profit_taking_calculator.py 5.5 2000 稳健型 消费蓝筹 震荡市 30")
    else:
        # 默认计算：涨幅5.5%，持仓2000元
        print("🧮 止盈策略计算器")
        print("=" * 60)
        
        result = calculator.calculate_profit_taking(
            current_gain=0.055,      # 5.5%
            position_size=2000,      # 2000元
            risk_profile="稳健型",
            fund_type="消费蓝筹",
            market_condition="震荡市",
            hold_period_days=30
        )
        
        print(f"📊 基础信息:")
        print(f"  当前涨幅: {result['当前涨幅']}")
        print(f"  持仓金额: {result['持仓金额']}")
        print(f"  当前盈利: {result['当前盈利']}")
        print(f"  风险偏好: {result['风险偏好']}")
        print(f"  基金类型: {result['基金类型']}")
        print(f"  市场环境: {result['市场环境']}")
        print(f"  持有天数: {result['持有天数']}天")
        
        print(f"\n🎯 止盈建议:")
        print(f"  推荐止盈比例: {result['推荐止盈比例']}")
        print(f"  止盈金额: {result['止盈金额']}")
        print(f"  锁定利润: {result['锁定利润']}")
        print(f"  剩余持仓: {result['剩余持仓']} ({result['剩余比例']})")
        
        print(f"\n💡 操作建议:")
        for suggestion in result['操作建议']:
            print(f"  • {suggestion}")
        
        print(f"\n📝 详细说明:")
        for line in result['详细说明'].split('\n'):
            print(f"  {line}")
        
        print("\n" + "=" * 60)
        print("🔧 其他用法:")
        print("  多场景分析: python profit_taking_calculator.py scenarios")
        print("  自定义计算: python profit_taking_calculator.py 5.5 2000 稳健型 消费蓝筹 震荡市 30")

if __name__ == "__main__":
    main()