#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
财运生成器
负责生成星座财运、计算退休时间、节假日倒计时等功能
"""

import datetime
import requests
import json
import os
import random
from typing import Dict, Optional, Tuple
import urllib3
import logging

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置日志
logger = logging.getLogger(__name__)


class FortuneGenerator:
    """财运生成器类"""

    def __init__(self):
        # 身份选项
        self.IDENTITY_OPTIONS = ["男性", "女性(55岁)", "女性(50岁)"]

        # 基础退休年龄（政策实施前）
        self.base_retirement_age = {
            '男性': {'years': 60, 'months': 0},
            '女性(55岁)': {'years': 55, 'months': 0},
            '女性(50岁)': {'years': 50, 'months': 0}
        }

        # 目标退休年龄（政策完全实施后）
        self.target_retirement_age = {
            '男性': {'years': 63, 'months': 0},
            '女性(55岁)': {'years': 58, 'months': 0},
            '女性(50岁)': {'years': 55, 'months': 0}
        }

        # 延迟比例（每多少个月延迟1个月）
        self.delay_rate = {
            '男性': 1 / 4,  # 每4个月延迟1个月
            '女性(55岁)': 1 / 4,  # 每4个月延迟1个月
            '女性(50岁)': 1 / 2  # 每2个月延迟1个月
        }

        # 政策开始实施时间
        self.policy_start_date = datetime.date(2025, 1, 1)

        # 星座日期范围
        self.constellation_dates = {
            "水瓶座": [(1, 20), (2, 18)],
            "双鱼座": [(2, 19), (3, 20)],
            "白羊座": [(3, 21), (4, 19)],
            "金牛座": [(4, 20), (5, 20)],
            "双子座": [(5, 21), (6, 21)],
            "巨蟹座": [(6, 22), (7, 22)],
            "狮子座": [(7, 23), (8, 22)],
            "处女座": [(8, 23), (9, 22)],
            "天秤座": [(9, 23), (10, 23)],
            "天蝎座": [(10, 24), (11, 22)],
            "射手座": [(11, 23), (12, 21)],
            "摩羯座": [(12, 22), (1, 19)]
        }

    def calculate_retirement_date(self, birth_date: str, identity: str) -> str:
        """
        计算退休日期
        
        Args:
            birth_date: 出生日期，格式为 "YYYY-MM"
            identity: 身份类型
            
        Returns:
            退休日期字符串，格式为 "YYYY-MM"
        """
        try:
            # 解析出生日期
            birth_year, birth_month = map(int, birth_date.split('-'))
            birth_date_obj = datetime.date(birth_year, birth_month, 1)
            
            # 获取基础退休年龄
            base_age = self.base_retirement_age[identity]
            
            # 计算基础退休日期
            base_retirement_date = datetime.date(
                birth_year + base_age['years'],
                birth_month + base_age['months'],
                1
            )
            
            # 如果基础退休日期在政策实施前，则不延迟
            if base_retirement_date < self.policy_start_date:
                return base_retirement_date.strftime("%Y-%m")
            
            # 计算延迟月数
            months_after_policy = (
                (base_retirement_date.year - self.policy_start_date.year) * 12 +
                (base_retirement_date.month - self.policy_start_date.month)
            )
            
            # 计算延迟的月数
            delay_months = int(months_after_policy * self.delay_rate[identity])
            
            # 计算最终退休日期
            final_retirement_month = base_retirement_date.month + delay_months
            final_retirement_year = base_retirement_date.year
            
            # 处理月份溢出
            while final_retirement_month > 12:
                final_retirement_month -= 12
                final_retirement_year += 1
            
            # 检查是否超过目标退休年龄
            target_age = self.target_retirement_age[identity]
            target_retirement_date = datetime.date(
                birth_year + target_age['years'],
                birth_month + target_age['months'],
                1
            )
            
            final_retirement_date = datetime.date(
                final_retirement_year,
                final_retirement_month,
                1
            )
            
            # 如果超过目标退休年龄，则使用目标退休年龄
            if final_retirement_date > target_retirement_date:
                final_retirement_date = target_retirement_date
            
            return final_retirement_date.strftime("%Y-%m")
            
        except Exception as e:
            logger.error(f"计算退休日期时出错: {e}")
            # 返回默认值
            return "2052-12"

    def calculate_days_to_retirement(self, retirement_date: str) -> int:
        """
        计算距离退休的天数
        
        Args:
            retirement_date: 退休日期，格式为 "YYYY-MM"
            
        Returns:
            距离退休的天数
        """
        try:
            # 解析退休日期
            retirement_year, retirement_month = map(int, retirement_date.split('-'))
            retirement_date_obj = datetime.date(retirement_year, retirement_month, 1)
            
            # 计算天数差
            today = datetime.date.today()
            days_diff = (retirement_date_obj - today).days
            
            return max(0, days_diff)  # 确保不返回负数
            
        except Exception as e:
            logger.error(f"计算退休天数时出错: {e}")
            return 0

    def calculate_constellation(self, birth_date: str) -> str:
        """
        根据出生日期计算星座
        
        Args:
            birth_date: 出生日期，格式为 "YYYY-MM" 或 "MM-DD"
            
        Returns:
            星座名称
        """
        try:
            # 处理不同的日期格式
            if '-' in birth_date:
                parts = birth_date.split('-')
                if len(parts) == 2:
                    if len(parts[0]) == 4:  # YYYY-MM 格式
                        month = int(parts[1])
                        day = 15  # 使用月中作为默认日期
                    else:  # MM-DD 格式
                        month = int(parts[0])
                        day = int(parts[1])
                elif len(parts) == 3:  # YYYY-MM-DD 格式
                    month = int(parts[1])
                    day = int(parts[2])
                else:
                    raise ValueError("无效的日期格式")
            else:
                raise ValueError("无效的日期格式")
            
            # 查找对应的星座
            for constellation, date_ranges in self.constellation_dates.items():
                for start_date, end_date in [date_ranges] if len(date_ranges) == 2 else [date_ranges]:
                    start_month, start_day = start_date
                    end_month, end_day = end_date
                    
                    # 处理跨年的星座（如摩羯座）
                    if start_month > end_month:
                        if (month == start_month and day >= start_day) or \
                           (month == end_month and day <= end_day):
                            return constellation
                    else:
                        if (month == start_month and day >= start_day) or \
                           (month == end_month and day <= end_day) or \
                           (start_month < month < end_month):
                            return constellation
            
            # 如果没有找到匹配的星座，返回默认值
            return "射手座"
            
        except Exception as e:
            logger.error(f"计算星座时出错: {e}")
            return "射手座"

    def get_constellation_fortune(self, constellation: str) -> Dict[str, str]:
        """
        获取星座财运
        
        Args:
            constellation: 星座名称
            
        Returns:
            包含财运、幸运颜色、幸运数字的字典
        """
        # 首先尝试AI生成
        ai_fortune = self._generate_ai_fortune(constellation)
        if ai_fortune:
            logger.info(f"AI成功生成{constellation}财运: {ai_fortune['fortune'][:20]}...")
            return ai_fortune
        
        # AI生成失败，使用默认财运
        logger.warning(f"AI生成{constellation}财运失败，使用默认财运")
        return self._get_default_fortune()

    def _generate_ai_fortune(self, constellation: str) -> Optional[Dict[str, str]]:
        """
        使用AI生成财运
        
        Args:
            constellation: 星座名称
            
        Returns:
            财运字典或None
        """
        api_key = os.environ.get('DASHSCOPE_API_KEY')
        if not api_key:
            logger.warning("未找到DASHSCOPE_API_KEY环境变量，无法使用AI生成财运")
            return None
        
        try:
            import dashscope
            from dashscope import Generation
            
            dashscope.api_key = api_key
            
            prompt = f"""
请为{constellation}生成今日财运描述，要求：
1. 字数控制在40-60字之间
2. 内容积极正向，充满希望
3. 涵盖以下财运角度中的3-4个：投资理财、收入增长、商业机会、意外之财、财富积累、消费运势
4. 使用生动有趣的比喻或修辞手法
5. 体现{constellation}的星座特色
6. 同时提供一个幸运颜色和一个幸运数字

请按以下JSON格式返回：
{{
    "fortune": "财运描述文本",
    "lucky_color": "幸运颜色",
    "lucky_number": "幸运数字"
}}
"""
            
            response = Generation.call(
                model='qwen-turbo',
                prompt=prompt,
                max_tokens=200,
                temperature=0.8
            )
            
            if response.status_code == 200:
                content = response.output.text.strip()
                # 尝试解析JSON
                try:
                    # 提取JSON部分
                    json_start = content.find('{')
                    json_end = content.rfind('}') + 1
                    if json_start != -1 and json_end != -1:
                        json_str = content[json_start:json_end]
                        result = json.loads(json_str)
                        
                        # 验证必要字段
                        if all(key in result for key in ['fortune', 'lucky_color', 'lucky_number']):
                            return {
                                'fortune': result['fortune'],
                                'lucky_color': result['lucky_color'],
                                'lucky_number': str(result['lucky_number'])
                            }
                except json.JSONDecodeError:
                    pass
                
                logger.warning(f"AI返回格式不正确: {content}")
            else:
                logger.error(f"AI API调用失败: {response.status_code}")
                
        except Exception as e:
            logger.error(f"AI生成财运时出错: {e}")
        
        return None

    def _get_default_fortune(self) -> Dict[str, str]:
        """
        获取默认财运模板
        
        Returns:
            默认财运字典
        """
        # 丰富的财运模板，按类型分类
        fortune_templates = {
            "投资理财": [
                "投资运势如春风得意，理财决策明智果断，资产配置恰到好处，收益稳步攀升。",
                "理财眼光独到如鹰眼，投资时机把握精准，财富增值如滚雪球般稳健。",
                "投资嗅觉敏锐如猎犬，理财策略运筹帷幄，资金流动如行云流水般顺畅。",
                "理财智慧如明灯指路，投资选择精准如神射手，财富积累稳如泰山。",
                "投资运势旺如朝阳，理财规划井井有条，收益增长如春笋破土。"
            ],
            "收入增长": [
                "收入增长如芝麻开花节节高，工作表现出色获得认可，薪资待遇水涨船高。",
                "事业发展如鱼得水，收入来源多元化，财富积累如滚雪球般迅速。",
                "工作能力备受赞赏，收入提升指日可待，财运亨通如春风拂面。",
                "职场表现如明星闪耀，收入增长势如破竹，财富之路越走越宽广。",
                "工作成果丰硕如秋收，收入水平稳步提升，财运如虹贯长空。"
            ],
            "商业机会": [
                "商机如雨后春笋般涌现，合作伙伴诚意满满，生意兴隆如火如荼。",
                "商业嗅觉敏锐如雷达，机会把握精准如神算，生意红火如夏日骄阳。",
                "商业运势如东风助力，合作机会接踵而至，财源广进如百川汇海。",
                "生意眼光独到如慧眼，商机捕捉迅速如闪电，财富增长如潮水涌来。",
                "商业智慧如明镜高悬，机会识别准确如GPS，财运亨通如顺风行船。"
            ],
            "意外之财": [
                "意外惊喜如天降甘露，偏财运势旺如烈火，小财不断如涓涓细流。",
                "横财运势如彩虹绚烂，意外收获如珍珠满盘，财运惊喜连连不断。",
                "偏财如春雨润物无声，意外之财如礼物般降临，财运惊喜如花朵绽放。",
                "意外财运如流星划过，偏财收获如宝藏出土，财富惊喜如烟花绽放。",
                "横财运势如金光闪闪，意外收入如甘露降临，财运惊喜如彩蝶飞舞。"
            ],
            "财富积累": [
                "财富积累如滴水穿石，储蓄计划执行如钟表般精准，资产增值稳如磐石。",
                "财富管理如园丁护花，资产配置合理如棋局布阵，积累速度如高铁飞驰。",
                "财富增长如树木年轮，储蓄习惯良好如日课，资产保值如金库坚固。",
                "财富规划如建筑师设计，积累过程如登山步步高，资产增值如复利魔法。",
                "财富积累如蜜蜂采蜜，储蓄策略明智如智者，资产增长如春潮涌动。"
            ],
            "消费运势": [
                "消费眼光如火眼金睛，购物决策明智如贤者，花钱如流水般合理。",
                "消费运势如春风和煦，购买时机把握如神算，花费控制如缰绳在手。",
                "消费智慧如明灯照路，购物选择精准如射手，花钱如艺术般优雅。",
                "消费运势如彩虹绚烂，购买决策如棋手落子，花费规划如音乐般和谐。",
                "消费眼光如鹰眼锐利，购物时机如潮汐准时，花钱如舞蹈般优美。"
            ]
        }
        
        # 随机选择财运类型和具体内容
        fortune_type = random.choice(list(fortune_templates.keys()))
        fortune_text = random.choice(fortune_templates[fortune_type])
        
        # 丰富的幸运颜色列表
        lucky_colors = [
            "金色", "红色", "绿色", "蓝色", "紫色", "橙色", "粉色", "银色",
            "玫瑰金", "天蓝色", "薄荷绿", "珊瑚粉", "香槟色", "深蓝色", "翡翠绿",
            "樱花粉", "柠檬黄", "薰衣草紫", "海洋蓝", "森林绿", "日落橙", "星空紫"
        ]
        
        # 丰富的幸运数字组合
        lucky_numbers = [
            "8", "6", "9", "3", "7", "2", "5", "1", "4",
            "18", "28", "38", "68", "88", "98", "16", "26", "36",
            "19", "29", "39", "69", "89", "99", "13", "23", "33",
            "17", "27", "37", "67", "87", "97", "12", "22", "32",
            "15", "25", "35", "65", "85", "95", "11", "21", "31",
            "168", "188", "268", "288", "368", "388", "568", "588",
            "668", "688", "768", "788", "868", "888", "968", "988"
        ]
        
        return {
            'fortune': fortune_text,
            'lucky_color': random.choice(lucky_colors),
            'lucky_number': random.choice(lucky_numbers)
        }

    def calculate_days_to_weekend(self) -> int:
        """
        计算距离周末的天数
        
        Returns:
            距离周末的天数
        """
        today = datetime.date.today()
        # 0=Monday, 1=Tuesday, ..., 6=Sunday
        weekday = today.weekday()
        
        if weekday == 5:  # Saturday
            return 0
        elif weekday == 6:  # Sunday
            return 0
        else:
            # 计算到下个周六的天数
            days_to_saturday = 5 - weekday
            return days_to_saturday

    def calculate_days_to_payday(self, payday: int) -> int:
        """
        计算距离发工资的天数
        
        Args:
            payday: 发工资日期（每月的第几天）
            
        Returns:
            距离发工资的天数
        """
        today = datetime.date.today()
        current_month = today.month
        current_year = today.year
        current_day = today.day
        
        # 如果今天就是发工资日
        if current_day == payday:
            return 0
        
        # 如果这个月的发工资日还没到
        if current_day < payday:
            payday_this_month = datetime.date(current_year, current_month, payday)
            return (payday_this_month - today).days
        
        # 如果这个月的发工资日已经过了，计算下个月的
        if current_month == 12:
            next_month = 1
            next_year = current_year + 1
        else:
            next_month = current_month + 1
            next_year = current_year
        
        try:
            payday_next_month = datetime.date(next_year, next_month, payday)
            return (payday_next_month - today).days
        except ValueError:
            # 处理月份天数不足的情况（如2月30日）
            # 使用该月的最后一天
            import calendar
            last_day = calendar.monthrange(next_year, next_month)[1]
            payday_next_month = datetime.date(next_year, next_month, min(payday, last_day))
            return (payday_next_month - today).days

    def get_next_holiday(self) -> Optional[Dict[str, any]]:
        """
        获取下一个节假日信息
        
        Returns:
            节假日信息字典或None
        """
        today = datetime.date.today()
        current_year = today.year
        
        # 2024年节假日列表
        holidays_2024 = [
            {"name": "元旦", "date": datetime.date(2024, 1, 1), "days": 1},
            {"name": "春节", "date": datetime.date(2024, 2, 10), "days": 8},
            {"name": "清明节", "date": datetime.date(2024, 4, 4), "days": 3},
            {"name": "劳动节", "date": datetime.date(2024, 5, 1), "days": 5},
            {"name": "端午节", "date": datetime.date(2024, 6, 10), "days": 3},
            {"name": "中秋节", "date": datetime.date(2024, 9, 15), "days": 3},
            {"name": "国庆节", "date": datetime.date(2024, 10, 1), "days": 7}
        ]
        
        # 2025年节假日列表
        holidays_2025 = [
            {"name": "元旦", "date": datetime.date(2025, 1, 1), "days": 1},
            {"name": "春节", "date": datetime.date(2025, 1, 28), "days": 8},
            {"name": "清明节", "date": datetime.date(2025, 4, 5), "days": 3},
            {"name": "劳动节", "date": datetime.date(2025, 5, 1), "days": 5},
            {"name": "端午节", "date": datetime.date(2025, 5, 31), "days": 3},
            {"name": "中秋节", "date": datetime.date(2025, 10, 6), "days": 3},
            {"name": "国庆节", "date": datetime.date(2025, 10, 1), "days": 7}
        ]
        
        # 合并节假日列表
        all_holidays = holidays_2024 + holidays_2025
        
        # 找到下一个节假日
        upcoming_holidays = [h for h in all_holidays if h["date"] > today]
        
        if upcoming_holidays:
            next_holiday = min(upcoming_holidays, key=lambda x: x["date"])
            days_until = (next_holiday["date"] - today).days
            
            return {
                "name": next_holiday["name"],
                "date": next_holiday["date"].strftime("%Y-%m-%d"),
                "days_until": days_until,
                "holiday_days": next_holiday["days"]
            }
        
        return None


def main():
    """测试函数"""
    generator = FortuneGenerator()
    
    # 测试退休计算
    print("=== 退休计算测试 ===")
    birth_date = "1989-12"
    identity = "男性"
    retirement_date = generator.calculate_retirement_date(birth_date, identity)
    days_to_retirement = generator.calculate_days_to_retirement(retirement_date)
    print(f"出生日期: {birth_date}")
    print(f"身份: {identity}")
    print(f"退休日期: {retirement_date}")
    print(f"距离退休: {days_to_retirement} 天")
    
    # 测试星座计算
    print("\n=== 星座计算测试 ===")
    constellation = generator.calculate_constellation(birth_date)
    print(f"星座: {constellation}")
    
    # 测试财运生成
    print("\n=== 财运生成测试 ===")
    fortune = generator.get_constellation_fortune(constellation)
    print(f"财运: {fortune['fortune']}")
    print(f"幸运颜色: {fortune['lucky_color']}")
    print(f"幸运数字: {fortune['lucky_number']}")
    
    # 测试倒计时功能
    print("\n=== 倒计时功能测试 ===")
    days_to_weekend = generator.calculate_days_to_weekend()
    days_to_payday = generator.calculate_days_to_payday(25)
    next_holiday = generator.get_next_holiday()
    
    print(f"距离周末: {days_to_weekend} 天")
    print(f"距离发工资: {days_to_payday} 天")
    if next_holiday:
        print(f"下一个节假日: {next_holiday['name']} ({next_holiday['date']})，还有 {next_holiday['days_until']} 天")


if __name__ == "__main__":
    main()