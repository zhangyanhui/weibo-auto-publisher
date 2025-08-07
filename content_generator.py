#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
内容生成器
负责生成微博内容、管理随机用户和祝福语
"""

import datetime
import random
import requests
import os
import time
import logging
from fortune_generator import FortuneGenerator

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContentGenerator:
    """内容生成器类"""
    
    def __init__(self):
        self.fortune_generator = FortuneGenerator()
        
        # 扩展的随机用户名库
        self.lucky_users = [
            "幸运星小王", "好运连连张三", "财运亨通李四", "开心果小美", "阳光小天使",
            "正能量满满", "幸福小确幸", "好运不断", "笑容满面", "元气满满小可爱",
            "好运加持", "幸运女神眷顾", "财源滚滚来", "好事成双", "福星高照",
            "心想事成小仙女", "万事如意", "好运当头", "幸运锦鲤", "开运小达人",
            "甜甜圈女孩", "彩虹小精灵", "星光闪闪", "蜜桃小公主", "阳光向日葵",
            "快乐小鸟", "幸福泡泡", "甜心小熊", "梦想追逐者", "温暖小太阳",
            "可爱多多", "幸运四叶草", "开心小蜜蜂", "甜蜜小草莓", "闪亮小星星",
            "温柔小月亮", "活力小橙子", "清新小薄荷", "甜美小樱桃", "阳光小柠檬",
            "幸福小花朵", "快乐小鱼儿", "温暖小火炉", "甜心小布丁", "开心果果酱",
            "幸运小天使", "正能量小太阳", "甜甜小蛋糕", "快乐小彩虹", "温柔小白云",
            "幸福小蝴蝶", "开心小兔子", "甜美小猫咪", "阳光小向日葵", "快乐小鸟儿",
            "温暖小火花", "甜心小糖果", "幸运小星辰", "正能量小光芒", "开心小花园",
            "甜甜小蜜糖", "快乐小音符", "温柔小羽毛", "幸福小气球", "阳光小微笑",
            "甜美小棉花糖", "开心小铃铛", "温暖小拥抱", "幸运小魔法", "正能量小火苗",
            "快乐小跳跳", "甜心小奶茶", "阳光小暖流", "温柔小清风", "幸福小甜心",
            "开心小泡泡", "甜甜小马卡龙", "快乐小精灵", "温暖小毛球", "幸运小宝贝",
            "正能量小火箭", "阳光小温度", "甜美小天使", "开心小糖豆", "温柔小棉被",
            "幸福小甜甜", "快乐小跳豆", "甜心小布偶", "阳光小能量", "温暖小怀抱",
            "幸运小魅力", "正能量小光束", "开心小甜筒", "甜甜小果冻", "快乐小音乐盒",
            "温柔小绒球", "幸福小甜饼", "阳光小温馨", "甜美小公举", "开心小跳跳糖"
        ]
        
        # 随机祝福语列表
        self.blessing_messages = [
            "祝你今天也有好运气！",
            "愿你每天都充满正能量！",
            "希望好运一直伴随着你！",
            "祝你工作顺利，心情愉快！",
            "愿你的每一天都闪闪发光！",
            "祝你财运亨通，万事如意！",
            "希望你今天收获满满的快乐！",
            "愿好运如影随形跟着你！",
            "祝你笑口常开，好运连连！",
            "希望你的生活甜甜蜜蜜！",
            "愿你心想事成，梦想成真！",
            "祝你每天都有小确幸！",
            "希望你被温柔以待！",
            "愿你前程似锦，未来可期！",
            "祝你健康快乐每一天！"
        ]

    def _call_qwen_api_for_username(self) -> str:
        """
        调用通义千问API生成随机用户名
        
        Returns:
            生成的用户名或空字符串
        """
        api_key = os.environ.get('DASHSCOPE_API_KEY')
        if not api_key:
            return ""
        
        try:
            import dashscope
            from dashscope import Generation
            
            dashscope.api_key = api_key
            
            prompt = """
请生成一个可爱、正能量的微博用户名，要求：
1. 长度在4-8个字符之间
2. 包含积极正面的词汇
3. 适合作为微博昵称
4. 不要包含特殊符号
5. 风格可爱或励志

只返回用户名，不要其他内容。
"""
            
            response = Generation.call(
                model='qwen-turbo',
                prompt=prompt,
                max_tokens=50,
                temperature=0.9
            )
            
            if response.status_code == 200:
                username = response.output.text.strip()
                # 简单验证用户名
                if 4 <= len(username) <= 8 and username.replace(' ', '').isalnum():
                    return username
            
        except Exception as e:
            logger.warning(f"AI生成用户名失败: {e}")
        
        return ""

    def get_random_lucky_user(self, hot_search_keyword: str = None) -> str:
        """
        获取随机幸运用户
        
        Args:
            hot_search_keyword: 热搜关键词（用于从热搜评论中获取用户）
            
        Returns:
            用户名
        """
        # 如果提供了热搜关键词，尝试从热搜评论中获取用户
        if hot_search_keyword:
            try:
                from weibo_hot_search import WeiboHotSearch
                hot_search = WeiboHotSearch()
                users = hot_search.get_hot_search_comments_users(hot_search_keyword, max_users=10)
                if users:
                    logger.info(f"从热搜'{hot_search_keyword}'获取到{len(users)}个用户")
                    return random.choice(users)
            except Exception as e:
                logger.warning(f"从热搜获取用户失败: {e}")
        else:
            logger.warning("未提供热搜关键词，无法获取用户")
        
        # 尝试AI生成用户名
        ai_username = self._call_qwen_api_for_username()
        if ai_username:
            logger.info(f"AI生成用户名: {ai_username}")
            return ai_username
        
        # 回退到预设用户名列表
        logger.info("使用预设用户名列表")
        return random.choice(self.lucky_users)

    def get_random_blessing(self) -> str:
        """
        获取随机祝福语
        
        Returns:
            祝福语
        """
        return random.choice(self.blessing_messages)

    def generate_full_content(self, birth_date="1989-12", identity="男性", payday=25, hot_search_keyword=None) -> str:
        """
        生成完整版微博内容
        
        Args:
            birth_date: 出生日期
            identity: 身份
            payday: 发工资日期
            hot_search_keyword: 热搜关键词
            
        Returns:
            完整的微博内容
        """
        try:
            # 计算退休信息
            retirement_date = self.fortune_generator.calculate_retirement_date(birth_date, identity)
            days_to_retirement = self.fortune_generator.calculate_days_to_retirement(retirement_date)
            
            # 计算星座
            constellation = self.fortune_generator.calculate_constellation(birth_date)
            
            # 获取财运
            fortune_info = self.fortune_generator.get_constellation_fortune(constellation)
            
            # 计算各种倒计时
            days_to_weekend = self.fortune_generator.calculate_days_to_weekend()
            days_to_payday = self.fortune_generator.calculate_days_to_payday(payday)
            
            # 获取下一个节假日
            next_holiday = self.fortune_generator.get_next_holiday()
            
            # 构建基础内容
            content_parts = []
            
            # 退休倒计时
            content_parts.append(f"⏰ 退休倒计时：{days_to_retirement}天 ({retirement_date})")
            
            # 周末倒计时
            if days_to_weekend == 0:
                content_parts.append("🎉 今天就是周末啦！")
            else:
                content_parts.append(f"📆 周末倒计时：{days_to_weekend}天")
            
            # 发工资倒计时
            if days_to_payday == 0:
                content_parts.append("💰 今天发工资！")
            else:
                content_parts.append(f"💰 发工资倒计时：{days_to_payday}天")
            
            # 节假日倒计时（可选）
            if next_holiday and next_holiday['days_until'] <= 30:
                content_parts.append(f"🎊 {next_holiday['name']}倒计时：{next_holiday['days_until']}天")
            
            # 财运信息
            content_parts.append(f"🔮 {constellation}财运：{fortune_info['fortune']}")
            content_parts.append(f"🍀 幸运颜色：{fortune_info['lucky_color']}")
            content_parts.append(f"🎲 幸运数字：{fortune_info['lucky_number']}")
            
            # 获取随机用户和祝福语
            try:
                lucky_user = self.get_random_lucky_user(hot_search_keyword)
                blessing = self.get_random_blessing()
                
                # 添加@用户和祝福语
                content_parts.append(f"\n@{lucky_user} {blessing}")
                content_parts.append("\n#好运接力# #财运亨通# #正能量#")
            except Exception as e:
                logger.warning(f"获取随机用户失败: {e}")
                logger.info("未能获取到热搜用户，跳过@用户环节")
                content_parts.append("\n#好运接力# #财运亨通# #正能量#")
            
            return "\n".join(content_parts)
            
        except Exception as e:
            logger.error(f"生成微博内容时出错: {e}")
            return self._get_fallback_content()

    def generate_simple_content(self, birth_date="1989-12", identity="男性", payday=25, hot_search_keyword=None) -> str:
        """
        生成简洁版微博内容
        
        Args:
            birth_date: 出生日期
            identity: 身份
            payday: 发工资日期
            hot_search_keyword: 热搜关键词
            
        Returns:
            简洁的微博内容
        """
        try:
            # 计算退休信息
            retirement_date = self.fortune_generator.calculate_retirement_date(birth_date, identity)
            days_to_retirement = self.fortune_generator.calculate_days_to_retirement(retirement_date)
            
            # 计算星座和财运
            constellation = self.fortune_generator.calculate_constellation(birth_date)
            fortune_info = self.fortune_generator.get_constellation_fortune(constellation)
            
            # 计算倒计时
            days_to_weekend = self.fortune_generator.calculate_days_to_weekend()
            days_to_payday = self.fortune_generator.calculate_days_to_payday(payday)
            
            # 构建简洁内容
            content_parts = []
            
            # 核心信息
            content_parts.append(f"⏰ 退休倒计时：{days_to_retirement}天")
            content_parts.append(f"📅 周末倒计时：{days_to_weekend}天")
            content_parts.append(f"💰 发工资倒计时：{days_to_payday}天")
            
            # 财运信息（简化）
            content_parts.append(f"🔮 {constellation}今日财运：{fortune_info['fortune'][:30]}...")
            
            # 获取随机用户和祝福语
            try:
                lucky_user = self.get_random_lucky_user(hot_search_keyword)
                blessing = self.get_random_blessing()
                content_parts.append(f"\n@{lucky_user} {blessing}")
            except Exception as e:
                logger.warning(f"获取随机用户失败: {e}")
            
            content_parts.append("\n#退休倒计时# #好运连连#")
            
            return "\n".join(content_parts)
            
        except Exception as e:
            logger.error(f"生成简洁微博内容时出错: {e}")
            return self._get_fallback_content(simple=True)

    def _get_fallback_content(self, simple=False) -> str:
        """
        获取备用内容
        
        Args:
            simple: 是否为简洁版
            
        Returns:
            备用内容
        """
        if simple:
            return (
                "⏰ 退休倒计时：未知天数\n"
                "📅 周末倒计时：计算中...\n"
                "💰 发工资倒计时：计算中...\n"
                "🔮 今日财运：好运连连，财源广进！\n\n"
                "#退休倒计时# #好运连连#"
            )
        else:
            return (
                "⏰ 退休倒计时：未知天数\n"
                "📆 周末倒计时：计算中...\n"
                "💰 发工资倒计时：计算中...\n"
                "🔮 今日财运：好运连连，财源广进，万事如意！\n"
                "🍀 幸运颜色：金色\n"
                "🎲 幸运数字：8\n\n"
                "#好运接力# #财运亨通# #正能量#"
            )

    def generate_custom_content(self, template: str, **kwargs) -> str:
        """
        根据自定义模板生成内容
        
        Args:
            template: 内容模板
            **kwargs: 模板参数
            
        Returns:
            生成的内容
        """
        try:
            # 获取基础数据
            birth_date = kwargs.get('birth_date', '1989-12')
            identity = kwargs.get('identity', '男性')
            payday = kwargs.get('payday', 25)
            
            # 计算各种信息
            retirement_date = self.fortune_generator.calculate_retirement_date(birth_date, identity)
            days_to_retirement = self.fortune_generator.calculate_days_to_retirement(retirement_date)
            constellation = self.fortune_generator.calculate_constellation(birth_date)
            fortune_info = self.fortune_generator.get_constellation_fortune(constellation)
            days_to_weekend = self.fortune_generator.calculate_days_to_weekend()
            days_to_payday = self.fortune_generator.calculate_days_to_payday(payday)
            
            # 准备模板变量
            template_vars = {
                'days_to_retirement': days_to_retirement,
                'retirement_date': retirement_date,
                'constellation': constellation,
                'fortune': fortune_info['fortune'],
                'lucky_color': fortune_info['lucky_color'],
                'lucky_number': fortune_info['lucky_number'],
                'days_to_weekend': days_to_weekend,
                'days_to_payday': days_to_payday,
                'lucky_user': self.get_random_lucky_user(),
                'blessing': self.get_random_blessing()
            }
            
            # 更新模板变量
            template_vars.update(kwargs)
            
            # 格式化模板
            return template.format(**template_vars)
            
        except Exception as e:
            logger.error(f"生成自定义内容时出错: {e}")
            return template


def main():
    """测试函数"""
    generator = ContentGenerator()
    
    print("=== 完整版微博内容 ===")
    full_content = generator.generate_full_content()
    print(full_content)
    
    print("\n" + "="*50 + "\n")
    
    print("=== 简洁版微博内容 ===")
    simple_content = generator.generate_simple_content()
    print(simple_content)
    
    print("\n" + "="*50 + "\n")
    
    print("=== 自定义模板内容 ===")
    custom_template = (
        "🎯 今日目标达成倒计时\n"
        "⏰ 退休还有 {days_to_retirement} 天\n"
        "🔮 {constellation}运势：{fortune}\n"
        "💫 @{lucky_user} {blessing}"
    )
    custom_content = generator.generate_custom_content(custom_template)
    print(custom_content)


if __name__ == "__main__":
    main()