# -*- coding: utf-8 -*-
"""
微博内容生成模块

本模块负责生成微博内容，包括：
1. 调用AI API生成随机用户名
2. 从热搜评论中获取真实用户
3. 格式化微博内容（完整版和简洁版）
4. 管理祝福语和用户名库

Author: 微博自动发布系统
Date: 2024
"""

import datetime
import random
import requests
import os
import time
import logging
from retirement_calculator import RetirementCalculator
from config import (
    LUCKY_USERS, 
    BLESSING_MESSAGES, 
    USERNAME_GENERATION_PROMPTS,
    AI_CONFIG,
    WEIBO_TEMPLATES,
    EMOJI_CONFIG,
    USERNAME_VALIDATION
)

# 配置日志记录器
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _call_qwen_api_for_username() -> str:
    """
    调用通义千问API生成随机网友用户名（原版本，保持兼容性）
    
    Returns:
        str: 生成的用户名，失败时返回None
    """
    return _call_qwen_api_for_username_enhanced()


def _call_qwen_api_for_username_enhanced() -> str:
    """
    调用通义千问API生成随机网友用户名（增强版）
    
    使用配置文件中的提示词模板和AI参数，生成多样化的正能量用户名。
    包含严格的用户名验证和清理逻辑。
    
    Returns:
        str: 生成的用户名，失败时返回None
        
    Raises:
        Exception: API调用异常时记录日志并返回None
    """
    try:
        # 检查API密钥
        api_key = os.environ.get('DASHSCOPE_API_KEY')
        if not api_key:
            logger.warning("未找到DASHSCOPE_API_KEY环境变量，使用备用方案")
            return random.choice(LUCKY_USERS)

        # 通义千问API端点
        url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

        # 设置请求头
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        # 从配置文件随机选择提示词模板，增加生成多样性
        prompt = random.choice(USERNAME_GENERATION_PROMPTS)

        # 从配置文件获取AI参数，随机调整增加多样性
        ai_config = AI_CONFIG["qwen"]
        temperature = random.uniform(*ai_config["temperature_range"])
        top_p = random.uniform(*ai_config["top_p_range"])

        # 构建API请求数据
        data = {
            "model": ai_config["model"],
            "input": {
                "prompt": prompt
            },
            "parameters": {
                "max_tokens": ai_config["max_tokens"],
                "temperature": temperature,
                "top_p": top_p
            }
        }

        # 发送API请求
        response = requests.post(url, headers=headers, json=data, timeout=ai_config["timeout"])

        if response.status_code == 200:
            result = response.json()
            if "output" in result and "text" in result["output"]:
                username = result["output"]["text"].strip()
                
                # 清理生成的用户名，移除不需要的内容
                username = username.split('\n')[0].split('。')[0].split('，')[0].strip()
                
                # 移除各种可能的引号和标点符号
                for char in USERNAME_VALIDATION["forbidden_chars"]:
                    username = username.strip(char)

                # 验证用户名质量
                min_len = USERNAME_VALIDATION["min_length"]
                max_len = USERNAME_VALIDATION["max_length"]
                forbidden_chars = USERNAME_VALIDATION["forbidden_chars"]
                
                if (min_len <= len(username) <= max_len and 
                    not any(char in username for char in forbidden_chars)):
                    logger.info(f"AI成功生成用户名: {username}")
                    return username
                else:
                    logger.warning(f"生成的用户名不符合要求: {username}")
                    return None
            else:
                logger.error(f"通义千问API返回格式错误: {result}")
                return None
        else:
            logger.error(f"通义千问API调用失败，状态码: {response.status_code}")
            return None

    except Exception as e:
        logger.error(f"调用通义千问API生成用户名时出错: {e}")
        return None


def get_random_lucky_user(hot_search_keyword: str = None) -> str:
    """
    获取随机幸运网友用户名（仅从热搜评论用户中抓取）
    
    本函数专门从微博热搜的评论中抓取真实用户，用于@好运接力。
    不再使用本地用户名库，确保@的都是真实活跃用户。
    
    Args:
        hot_search_keyword (str, optional): 热搜关键词，用于获取相关评论用户
        
    Returns:
        str: 随机选择的用户名，失败时返回None
        
    Note:
        - 使用时间戳和进程ID作为随机种子，确保真随机性
        - 只有提供热搜关键词时才会尝试获取用户
        - 获取失败时会记录相应的警告或错误日志
    """
    # 使用时间戳和进程ID作为随机种子，确保真随机性
    random.seed(int(time.time() * 1000) % 1000000 + os.getpid())

    # 如果提供了热搜关键词，尝试从热搜评论中获取用户
    if hot_search_keyword:
        try:
            # 动态导入微博热搜模块，避免循环导入
            from weibo_hot_search import WeiboHotSearch
            hot_search = WeiboHotSearch()
            
            # 获取热搜评论用户列表（最多10个）
            comment_users = hot_search.get_hot_search_comments_users(hot_search_keyword, max_users=10)

            if comment_users:
                # 随机选择一个用户
                selected_user = random.choice(comment_users)
                logger.info(f"从热搜'{hot_search_keyword}'评论中获取用户: {selected_user}")
                return selected_user
            else:
                logger.warning(f"未能从热搜'{hot_search_keyword}'获取到评论用户")
                return None
        except Exception as e:
            logger.error(f"从热搜评论获取用户失败: {e}")
            return None

    # 如果没有热搜关键词，返回None
    logger.warning("未提供热搜关键词，无法获取用户")
    return None


def get_random_blessing() -> str:
    """
    随机获取一个祝福语
    
    从配置文件中的祝福语列表中随机选择一条，用于@网友时的祝福。
    所有祝福语都是正能量的，传递温暖和好运。
    
    Returns:
        str: 随机选择的祝福语
        
    Example:
        >>> blessing = get_random_blessing()
        >>> print(blessing)  # 可能输出："祝你今天也有好运气！"
    """
    return random.choice(BLESSING_MESSAGES)


def format_weibo_content(birth_date="1989-12", identity="男性", payday=25, hot_search_keyword=None) -> str:
    """
    格式化完整版微博内容
    
    生成包含退休倒计时、周末倒计时、发工资倒计时、星座财运等信息的完整微博内容。
    支持@热搜评论用户进行好运接力，传递正能量。

    Args:
        birth_date (str): 出生日期，格式：'YYYY-MM'，默认'1989-12'
        identity (str): 身份类型（男性/女性），用于计算退休日期，默认'男性'
        payday (int): 每月发工资日期（1-31），默认25号
        hot_search_keyword (str, optional): 热搜关键词，用于获取评论用户

    Returns:
        str: 格式化后的完整微博内容
        
    Example:
        >>> content = format_weibo_content("1990-05", "女性", 15, "春节")
        >>> print(content)
        # 输出包含倒计时信息和@用户的完整微博内容
    """
    # 初始化退休计算器
    calculator = RetirementCalculator()

    # 计算各种倒计时信息
    retirement_date = calculator.calculate_retirement_date(birth_date, identity)
    days_to_retirement = calculator.calculate_days_to_retirement(retirement_date)
    days_to_weekend = calculator.calculate_days_to_weekend()
    days_to_payday = calculator.calculate_days_to_payday(payday)

    # 计算星座和财运信息
    constellation = calculator.calculate_constellation(birth_date + "-15")
    fortune = calculator.get_constellation_fortune(constellation)

    # 从配置文件获取表情符号和模板
    emoji = EMOJI_CONFIG
    template = WEIBO_TEMPLATES["full"]

    # 构建微博内容列表
    content = []

    # 添加各种倒计时信息（使用配置文件中的表情符号）
    content.append(f"{emoji['retirement']} 退休倒计时：{days_to_retirement}天 ({retirement_date})")
    content.append(f"{emoji['weekend']} 周末倒计时：{days_to_weekend}天")
    content.append(f"{emoji['payday']} 发工资倒计时：{days_to_payday}天")
    content.append(f"{emoji['fortune']} {constellation}财运：{fortune['fortune']}")
    content.append("")  # 空行分隔
    
    # 添加话题标签和链接（使用配置文件中的模板）
    content.append(f"{template['hashtags']}{template['link']}")
    content.append("")  # 空行分隔

    # 尝试@热搜评论用户进行好运接力
    lucky_user = get_random_lucky_user(hot_search_keyword=hot_search_keyword)
    if lucky_user:
        blessing = get_random_blessing()
        content.append(f"{template['lucky_relay_prefix']} @{lucky_user} {blessing}")
    else:
        logger.info("未能获取到热搜用户，跳过@用户环节")

    return "\n".join(content)


def format_simple_weibo_content(birth_date="1989-12", identity="男性", payday=25, hot_search_keyword=None) -> str:
    """
    格式化简洁版微博内容
    
    生成精简版的微博内容，包含核心的倒计时信息，但格式更紧凑。
    相比完整版，去掉了退休具体日期，使用更简洁的好运接力格式。

    Args:
        birth_date (str): 出生日期，格式：'YYYY-MM'，默认'1989-12'
        identity (str): 身份类型（男性/女性），用于计算退休日期，默认'男性'
        payday (int): 每月发工资日期（1-31），默认25号
        hot_search_keyword (str, optional): 热搜关键词，用于获取评论用户

    Returns:
        str: 格式化后的简洁微博内容
        
    Example:
        >>> content = format_simple_weibo_content("1985-03", "女性", 10)
        >>> print(content)
        # 输出简洁版的微博内容，不包含退休具体日期
    """
    # 初始化退休计算器
    calculator = RetirementCalculator()

    # 计算各种倒计时信息
    retirement_date = calculator.calculate_retirement_date(birth_date, identity)
    days_to_retirement = calculator.calculate_days_to_retirement(retirement_date)
    days_to_weekend = calculator.calculate_days_to_weekend()
    days_to_payday = calculator.calculate_days_to_payday(payday)

    # 计算星座和财运信息
    constellation = calculator.calculate_constellation(birth_date + "-15")
    fortune = calculator.get_constellation_fortune(constellation)

    # 从配置文件获取表情符号和模板
    emoji = EMOJI_CONFIG
    template = WEIBO_TEMPLATES["simple"]

    # 构建简洁版微博内容列表
    content = []

    # 添加倒计时信息（简洁版不显示退休具体日期）
    content.append(f"⏱️ 退休倒计时：{days_to_retirement}天")
    content.append(f"{emoji['weekend']} 周末倒计时：{days_to_weekend}天")
    content.append(f"{emoji['payday']} 发工资倒计时：{days_to_payday}天")
    content.append(f"{emoji['fortune']} {constellation}财运：{fortune['fortune']}")
    content.append("")  # 空行分隔
    
    # 添加话题标签和链接（使用配置文件中的模板）
    content.append(f"{template['hashtags']}{template['link']}")
    content.append("")  # 空行分隔

    # 尝试@热搜评论用户进行好运接力（简洁版格式）
    lucky_user = get_random_lucky_user(hot_search_keyword=hot_search_keyword)
    if lucky_user:
        blessing = get_random_blessing()
        content.append(f"{template['lucky_relay_prefix']} @{lucky_user} {blessing}")
    else:
        logger.info("未能获取到热搜用户，跳过@用户环节")

    return "\n".join(content)


# 主程序入口 - 用于测试和演示
if __name__ == "__main__":
    """
    主程序入口，用于测试微博内容生成功能
    
    运行此脚本将生成并显示完整版和简洁版的微博内容示例。
    可以用于验证配置文件是否正确加载，以及内容生成是否正常。
    """
    print("=" * 60)
    print("微博内容生成模块测试")
    print("=" * 60)
    
    try:
        # 生成完整版微博内容
        print("\n🔄 正在生成完整版微博内容...")
        weibo_content = format_weibo_content()
        print("\n=== 完整版微博内容 ===")
        print(weibo_content)
        print("\n" + "=" * 50)

        # 生成简洁版微博内容
        print("\n🔄 正在生成简洁版微博内容...")
        simple_content = format_simple_weibo_content()
        print("\n=== 简洁版微博内容 ===")
        print(simple_content)
        print("\n" + "=" * 50)
        
        # 测试AI用户名生成（如果配置了API密钥）
        print("\n🔄 测试AI用户名生成功能...")
        ai_username = _call_qwen_api_for_username_enhanced()
        if ai_username:
            print(f"✅ AI生成用户名: {ai_username}")
        else:
            print("⚠️ AI用户名生成失败，将使用备用用户名库")
            
        # 测试祝福语获取
        print("\n🔄 测试祝福语获取功能...")
        blessing = get_random_blessing()
        print(f"✅ 随机祝福语: {blessing}")
        
        print("\n" + "=" * 60)
        print("✅ 所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        logger.error(f"主程序测试失败: {e}")
        print("\n请检查配置文件和依赖模块是否正确安装。")
