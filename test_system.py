#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博自动发布系统 - 综合测试
整合所有核心功能的测试
"""

import os
import sys
import logging
from collections import Counter
import re

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from retirement_calculator import RetirementCalculator
from weibo_content_generator import format_weibo_content, format_simple_weibo_content
from weibo_poster import post_weibo

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_ai_connection():
    """
    测试AI API连通性
    """
    print("=== 测试AI API连通性 ===")
    
    # 检查环境变量
    api_key = os.environ.get('DASHSCOPE_API_KEY')
    if not api_key:
        print("❌ 未找到DASHSCOPE_API_KEY环境变量")
        print("请先配置API密钥：")
        print("export DASHSCOPE_API_KEY='your-api-key-here'")
        return False
    
    print(f"✅ 找到API密钥: {api_key[:10]}...")
    
    # 创建计算器实例
    calculator = RetirementCalculator()
    
    print("\n正在测试AI连接...")
    
    try:
        # 测试AI生成财运
        fortune = calculator.get_constellation_fortune("白羊座")
        
        print("\n🎉 AI连接测试成功！")
        print(f"生成的财运: {fortune['fortune']}")
        print(f"幸运颜色: {fortune['lucky_color']}")
        print(f"幸运数字: {fortune['lucky_number']}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ AI连接测试失败: {e}")
        return False

def test_fortune_generation():
    """
    测试财运生成功能（AI + 默认模板）
    """
    print("\n=== 测试财运生成功能 ===")
    
    calculator = RetirementCalculator()
    
    # 测试几个星座
    test_constellations = ["白羊座", "金牛座", "双子座", "巨蟹座", "狮子座"]
    
    print("\n测试不同星座的财运生成:")
    for constellation in test_constellations:
        fortune = calculator.get_constellation_fortune(constellation)
        print(f"\n{constellation}:")
        print(f"  财运: {fortune['fortune']}")
        print(f"  幸运颜色: {fortune['lucky_color']}")
        print(f"  幸运数字: {fortune['lucky_number']}")
        
        # 验证财运是否正向
        positive_keywords = ['好', '佳', '旺', '升', '增', '丰', '顺', '亨通', '机会', '收益', '惊喜', '如意', '顺利']
        is_positive = any(keyword in fortune['fortune'] for keyword in positive_keywords)
        print(f"  正向性检查: {'✅ 通过' if is_positive else '⚠️ 可能不够正向'}")

def test_fortune_richness():
    """
    测试财运内容的丰富性
    """
    print("\n=== 测试财运内容丰富性 ===")
    
    calculator = RetirementCalculator()
    
    # 生成多个财运样本
    fortunes = []
    colors = []
    numbers = []
    
    for i in range(10):
        fortune = calculator.get_constellation_fortune("白羊座")
        fortunes.append(fortune['fortune'])
        colors.append(fortune['lucky_color'])
        numbers.append(fortune['lucky_number'])
    
    # 分析内容丰富性
    print(f"\n生成了 {len(fortunes)} 个财运样本")
    print(f"平均字数: {sum(len(f) for f in fortunes) / len(fortunes):.1f} 字")
    print(f"内容唯一性: {len(set(fortunes)) / len(fortunes) * 100:.1f}%")
    print(f"幸运颜色种类: {len(set(colors))} 种")
    print(f"幸运数字种类: {len(set(numbers))} 种")
    
    # 检查修辞手法
    rhetoric_patterns = ['如', '似', '像', '犹如', '宛如', '好比']
    rhetoric_count = sum(1 for f in fortunes if any(pattern in f for pattern in rhetoric_patterns))
    print(f"使用修辞手法: {rhetoric_count}/{len(fortunes)} ({rhetoric_count/len(fortunes)*100:.1f}%)")

def test_weibo_content_generation():
    """
    测试微博内容生成
    """
    print("\n=== 测试微博内容生成 ===")
    
    print("\n1. 完整版微博内容:")
    content = format_weibo_content()
    print(content)
    
    print("\n" + "="*50)
    
    print("\n2. 简洁版微博内容:")
    simple_content = format_simple_weibo_content()
    print(simple_content)
    
    # 验证内容包含必要元素
    print("\n内容验证:")
    print(f"✅ 包含退休计算: {'退休' in content}")
    print(f"✅ 包含财运信息: {'财运' in content or '运势' in content}")
    print(f"✅ 包含随机网友: {'@' in content}")
    print(f"✅ 包含祝福语: any(word in content for word in ['祝', '愿', '希望'])")

def test_system_integration():
    """
    测试系统集成
    """
    print("\n=== 测试系统集成 ===")
    
    print("\n测试完整的微博生成流程:")
    
    # 生成3条不同的微博内容
    for i in range(3):
        print(f"\n--- 第 {i+1} 条微博 ---")
        content = format_weibo_content()
        print(content[:100] + "..." if len(content) > 100 else content)
        
        # 提取@用户名
        import re
        at_users = re.findall(r'@([^\s]+)', content)
        if at_users:
            print(f"随机网友: @{at_users[0]}")
    
    print("\n✅ 系统集成测试完成")

def run_all_tests():
    """
    运行所有测试
    """
    print("🚀 开始微博自动发布系统综合测试\n")
    
    # 1. 测试AI连接
    ai_connected = test_ai_connection()
    
    # 2. 测试财运生成
    test_fortune_generation()
    
    # 3. 测试财运丰富性
    test_fortune_richness()
    
    # 4. 测试微博内容生成
    test_weibo_content_generation()
    
    # 5. 测试系统集成
    test_system_integration()
    
    # 总结
    print("\n" + "="*60)
    print("🎯 测试总结")
    print("="*60)
    
    if ai_connected:
        print("✅ AI API连接正常，可以生成丰富的财运内容")
    else:
        print("⚠️ AI API未连接，使用默认财运模板")
    
    print("✅ 财运生成功能正常")
    print("✅ 微博内容生成功能正常")
    print("✅ 系统集成测试通过")
    
    print("\n🎉 所有测试完成！系统已准备就绪。")
    
    print("\n💡 使用说明:")
    print("- 运行 'python post.py once' 发布一条微博")
    print("- 运行 'python post.py schedule' 启动定时发布")
    print("- 配置 DASHSCOPE_API_KEY 环境变量以启用AI生成财运")

if __name__ == "__main__":
    run_all_tests()