#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
退休计算器 - 从微信小程序迁移的功能
包含：计算退休天数、查询星座财运、计算假期倒计时、计算发工资倒计时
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


class RetirementCalculator:
    """退休计算器类"""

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

        # 星座列表
        self.constellations = [
            "白羊座", "金牛座", "双子座", "巨蟹座", "狮子座", "处女座",
            "天秤座", "天蝎座", "射手座", "摩羯座", "水瓶座", "双鱼座"
        ]

    def calculate_retirement_date(self, birth_date: str, identity: str) -> str:
        """
        计算退休日期

        Args:
            birth_date: 出生日期，格式：'YYYY-MM'
            identity: 身份类型

        Returns:
            退休日期，格式：'YYYY-MM'
        """
        try:
            birth_year, birth_month = map(int, birth_date.split('-'))

            # 获取基础退休年龄和目标退休年龄
            base_age = self.base_retirement_age.get(identity, self.base_retirement_age['男性'])
            target_age = self.target_retirement_age.get(identity, self.target_retirement_age['男性'])
            delay_rate = self.delay_rate.get(identity, self.delay_rate['男性'])

            # 计算基础退休年龄的总月数
            base_retirement_months = base_age['years'] * 12 + base_age['months']

            # 计算最终退休年龄的总月数
            target_retirement_months = target_age['years'] * 12 + target_age['months']

            # 政策实施起始时间（假设从2025年开始）
            policy_start_year = 2025
            policy_start_month = 1

            # 计算出生日期到政策实施时间的月数差
            birth_total_months = birth_year * 12 + birth_month
            policy_start_total_months = policy_start_year * 12 + policy_start_month

            # 计算基础退休时间
            base_retirement_total_months = birth_total_months + base_retirement_months

            # 如果基础退休时间在政策实施前，则不受影响
            if base_retirement_total_months <= policy_start_total_months:
                final_retirement_months = base_retirement_months
            else:
                # 计算受政策影响的月数
                affected_months = base_retirement_total_months - policy_start_total_months

                # 计算延迟的月数
                delayed_months = int(affected_months * delay_rate)

                # 确保不超过目标退休年龄
                final_retirement_months = min(
                    base_retirement_months + delayed_months,
                    target_retirement_months
                )

            # 计算最终退休日期
            final_retirement_total_months = birth_total_months + final_retirement_months
            retirement_year = final_retirement_total_months // 12
            retirement_month = final_retirement_total_months % 12

            if retirement_month == 0:
                retirement_year -= 1
                retirement_month = 12

            return f"{retirement_year:04d}-{retirement_month:02d}"

        except Exception as e:
            print(f"计算退休日期时出错: {e}")
            return birth_date

    def calculate_days_to_retirement(self, retirement_date: str) -> int:
        """
        计算距离退休的天数

        Args:
            retirement_date: 退休日期，格式：'YYYY-MM'

        Returns:
            距离退休的天数
        """
        try:
            current_date = datetime.date.today()
            retirement_year, retirement_month = map(int, retirement_date.split('-'))
            retirement_date_obj = datetime.date(retirement_year, retirement_month, 1)

            diff = retirement_date_obj - current_date
            return max(0, diff.days)
        except Exception as e:
            print(f"计算退休天数时出错: {e}")
            return 0

    def calculate_constellation(self, birth_date: str) -> str:
        """
        根据出生日期计算星座

        Args:
            birth_date: 出生日期，格式：'YYYY-MM-DD'

        Returns:
            星座名称
        """
        try:
            if len(birth_date.split('-')) == 2:
                # 如果只有年月，默认为该月1号
                birth_date += '-01'

            date_obj = datetime.datetime.strptime(birth_date, '%Y-%m-%d')
            month = date_obj.month
            day = date_obj.day

            # 星座日期范围
            constellation_dates = [
                (3, 21, 4, 19, "白羊座"),  # 3/21 - 4/19
                (4, 20, 5, 20, "金牛座"),  # 4/20 - 5/20
                (5, 21, 6, 21, "双子座"),  # 5/21 - 6/21
                (6, 22, 7, 22, "巨蟹座"),  # 6/22 - 7/22
                (7, 23, 8, 22, "狮子座"),  # 7/23 - 8/22
                (8, 23, 9, 22, "处女座"),  # 8/23 - 9/22
                (9, 23, 10, 23, "天秤座"),  # 9/23 - 10/23
                (10, 24, 11, 22, "天蝎座"),  # 10/24 - 11/22
                (11, 23, 12, 21, "射手座"),  # 11/23 - 12/21
                (12, 22, 12, 31, "摩羯座"),  # 12/22 - 12/31
                (1, 1, 1, 19, "摩羯座"),  # 1/1 - 1/19
                (1, 20, 2, 18, "水瓶座"),  # 1/20 - 2/18
                (2, 19, 3, 20, "双鱼座")  # 2/19 - 3/20
            ]

            for start_month, start_day, end_month, end_day, constellation in constellation_dates:
                if (month == start_month and day >= start_day) or (month == end_month and day <= end_day):
                    return constellation

            return "摩羯座"  # 默认值
        except Exception as e:
            print(f"计算星座时出错: {e}")
            return "摩羯座"

    def get_constellation_fortune(self, constellation: str) -> Dict[str, str]:
        """
        AI生成星座财运（正向）

        Args:
            constellation: 星座名称

        Returns:
            包含财运信息的字典
        """
        try:
            # 尝试使用AI生成财运
            ai_fortune = self._generate_ai_fortune(constellation)
            if ai_fortune:
                return ai_fortune
            else:
                logger.warning(f"AI生成{constellation}财运失败，使用默认财运")
                return self._get_default_fortune()
        except Exception as e:
            logger.error(f"生成{constellation}财运时出错: {e}")
            return self._get_default_fortune()

    def _generate_ai_fortune(self, constellation: str) -> Optional[Dict[str, str]]:
        """
        使用AI生成正向的星座财运

        Args:
            constellation: 星座名称

        Returns:
            包含财运信息的字典，失败时返回None
        """
        try:
            api_key = os.environ.get('DASHSCOPE_API_KEY')
            if not api_key:
                logger.warning("未找到DASHSCOPE_API_KEY环境变量，使用默认财运")
                return None

            url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            # 生成正向财运的prompt
            prompt = f"""请为{constellation}生成今日正向的财运预测，要求：
1. 财运描述要积极正面，给人希望和信心
2. 内容丰富多样，20-35字左右
3. 可以从以下角度描述：
   - 投资理财：股票、基金、理财产品收益
   - 收入增长：工资、奖金、副业收入
   - 商业机会：合作、项目、商机
   - 意外之财：中奖、红包、意外收入
   - 财富积累：储蓄、资产增值
   - 消费运势：购物优惠、性价比高的商品
4. 语气要生动有趣，可以使用比喻和形象化表达
5. 同时生成一个符合星座特色的幸运颜色和吉利数字

请按以下JSON格式返回：
{{
  "fortune": "财运描述",
  "lucky_color": "幸运颜色",
  "lucky_number": "幸运数字"
}}

只返回JSON，不要其他内容："""

            data = {
                "model": "qwen-turbo",
                "input": {
                    "prompt": prompt
                },
                "parameters": {
                    "max_tokens": 150,
                    "temperature": 0.8,
                    "top_p": 0.9
                }
            }

            response = requests.post(url, headers=headers, json=data, timeout=15)

            if response.status_code == 200:
                result = response.json()
                if "output" in result and "text" in result["output"]:
                    ai_text = result["output"]["text"].strip()

                    # 尝试解析JSON
                    try:
                        # 清理可能的多余内容
                        if '{' in ai_text and '}' in ai_text:
                            start = ai_text.find('{')
                            end = ai_text.rfind('}') + 1
                            json_str = ai_text[start:end]

                            fortune_data = json.loads(json_str)

                            # 验证必要字段
                            if all(key in fortune_data for key in ['fortune', 'lucky_color', 'lucky_number']):
                                logger.info(f"AI成功生成{constellation}财运: {fortune_data['fortune']}")
                                return fortune_data
                            else:
                                logger.warning(f"AI返回的财运数据缺少必要字段: {fortune_data}")
                                return None
                    except json.JSONDecodeError as e:
                        logger.warning(f"解析AI返回的财运JSON失败: {e}, 原文: {ai_text}")
                        return None
                else:
                    logger.error(f"通义千问API返回格式错误: {result}")
                    return None
            else:
                logger.error(f"通义千问API调用失败，状态码: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"调用通义千问API生成财运时出错: {e}")
            return None

    def _get_default_fortune(self) -> Dict[str, str]:
        """获取默认的正向财运信息"""
        # 正向财运模板列表 - 更丰富多样的描述
        positive_fortunes = [
            # 投资理财类
            "今日财运亨通，投资理财如春风得意，收益可期",
            "财运上升如旭日东升，基金股票有望迎来小高峰",
            "金钱运势如鱼得水，理财产品选择眼光独到",
            "财运旺盛似锦上添花，投资决策明智果断",
            "今日偏财运佳，新兴投资领域或有意外收获",

            # 收入增长类
            "收入运势节节攀升，工资奖金双丰收在望",
            "财源广进如百川汇海，副业收入有望突破新高",
            "金钱运势稳中有进，薪资待遇提升指日可待",
            "财运顺风顺水，多元化收入渠道逐步建立",
            "今日财星闪耀，职场表现出色奖励丰厚",

            # 商业机会类
            "商机如雨后春笋，合作项目带来丰厚回报",
            "财运乘风破浪，商业嗅觉敏锐把握先机",
            "金钱运势如虎添翼，创业项目前景光明",
            "财运亨通四海，人脉资源转化为真金白银",
            "今日贵人运旺，商业合作谈判顺利成功",

            # 意外之财类
            "偏财运如天降甘露，意外惊喜不期而至",
            "财运福星高照，小额中奖或红包连连",
            "金钱运势喜从天降，意外收入让人惊喜",
            "财运如获至宝，生活中处处有小确幸",
            "今日横财运佳，购物返现优惠多多",

            # 财富积累类
            "财富积累如滴水穿石，储蓄计划稳步推进",
            "资产增值势头良好，长期规划见成效",
            "财运稳如泰山，理财组合配置日趋完善",
            "金钱运势厚积薄发，财富管理渐入佳境",
            "今日财运根基稳固，资产配置更加合理",

            # 消费运势类
            "消费运势精明过人，购物总能淘到性价比之王",
            "财运助力慧眼识珠，投资消费两不误",
            "金钱运势张弛有度，花钱花在刀刃上",
            "财运如春风化雨，消费理性收益最大化",
            "今日购物运爆棚，优质商品优惠价格双重享受"
        ]

        # 更丰富的幸运颜色
        lucky_colors = [
            "红色", "金色", "紫色", "绿色", "蓝色", "橙色", "粉色",
            "银色", "玫瑰金", "深蓝", "翡翠绿", "香槟金", "珊瑚粉", "薄荷绿"
        ]

        # 更多样的幸运数字
        lucky_numbers = [
            "1", "3", "6", "8", "9", "16", "18", "28", "38", "58",
            "68", "78", "88", "98", "168", "188", "288", "388", "588", "888"
        ]

        return {
            'fortune': random.choice(positive_fortunes),
            'lucky_color': random.choice(lucky_colors),
            'lucky_number': random.choice(lucky_numbers)
        }

    def _get_default_holiday(self) -> Dict[str, any]:
        """获取默认的假期信息"""
        current_date = datetime.date.today()

        # 预设一些常见假期
        holidays = [
            ('元旦', '2025-01-01'),
            ('春节', '2025-01-29'),
            ('清明节', '2025-04-05'),
            ('劳动节', '2025-05-01'),
            ('端午节', '2025-05-31'),
            ('中秋节', '2025-10-06'),
            ('国庆节', '2025-10-01')
        ]

        # 找到下一个假期
        for name, date_str in holidays:
            holiday_date = datetime.datetime.strptime(date_str, '%Y-%m-%d').date()
            if holiday_date > current_date:
                days_to_holiday = (holiday_date - current_date).days
                return {
                    'name': name,
                    'date': date_str,
                    'rest': days_to_holiday
                }

        # 如果今年没有假期了，返回明年元旦
        next_year = current_date.year + 1
        new_year = datetime.date(next_year, 1, 1)
        days_to_holiday = (new_year - current_date).days

        return {
            'name': '元旦',
            'date': f'{next_year}-01-01',
            'rest': days_to_holiday
        }

    def calculate_days_to_weekend(self) -> int:
        """
        计算距离周末的天数

        Returns:
            距离周末的天数
        """
        try:
            current_date = datetime.date.today()
            # 获取当前是星期几（0=周一，6=周日）
            weekday = current_date.weekday()

            # 计算距离周六的天数
            days_to_weekend = 5 - weekday  # 5表示周六

            if days_to_weekend < 0:
                days_to_weekend = 0  # 如果已经是周末，返回0

            return days_to_weekend
        except Exception as e:
            print(f"计算周末倒计时时出错: {e}")
            return 0

    def calculate_days_to_payday(self, payday: int) -> int:
        """
        计算距离发工资的天数

        Args:
            payday: 每月发工资的日期（1-31）

        Returns:
            距离发工资的天数
        """
        try:
            current_date = datetime.date.today()
            current_year = current_date.year
            current_month = current_date.month
            current_day = current_date.day

            # 计算本月发工资日期
            try:
                payday_this_month = datetime.date(current_year, current_month, payday)
            except ValueError:
                # 如果本月没有这一天（如2月30日），则使用本月最后一天
                import calendar
                last_day = calendar.monthrange(current_year, current_month)[1]
                payday_this_month = datetime.date(current_year, current_month, min(payday, last_day))

            if current_date <= payday_this_month:
                # 如果还没到本月发工资日期
                diff = payday_this_month - current_date
                return diff.days
            else:
                # 如果已经过了本月发工资日期，计算下月的
                next_month = current_month + 1
                next_year = current_year
                if next_month > 12:
                    next_month = 1
                    next_year += 1

                try:
                    payday_next_month = datetime.date(next_year, next_month, payday)
                except ValueError:
                    import calendar
                    last_day = calendar.monthrange(next_year, next_month)[1]
                    payday_next_month = datetime.date(next_year, next_month, min(payday, last_day))

                diff = payday_next_month - current_date
                return diff.days
        except Exception as e:
            print(f"计算发工资倒计时时出错: {e}")
            return 0

    def get_next_holiday(self) -> Optional[Dict[str, any]]:
        """
        获取下一个假期信息

        Returns:
            包含假期信息的字典，如果获取失败则返回None
        """
        try:
            current_date = datetime.date.today().strftime('%Y-%m-%d')

            # 尝试多个API源
            api_urls = [
                f"https://timor.tech/api/holiday/next/{current_date}",
                f"http://timor.tech/api/holiday/next/{current_date}"  # 备用HTTP
            ]

            for api_url in api_urls:
                try:
                    # 添加SSL验证禁用和更多请求头
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }

                    response = requests.get(
                        api_url,
                        timeout=5,
                        headers=headers,
                        verify=False  # 禁用SSL验证
                    )

                    if response.status_code == 200:
                        data = response.json()
                        holiday = data.get('holiday')
                        if holiday:
                            # 计算距离假期的天数
                            holiday_date = datetime.datetime.strptime(holiday['date'], '%Y-%m-%d').date()
                            current_date_obj = datetime.date.today()
                            days_to_holiday = (holiday_date - current_date_obj).days

                            return {
                                'name': holiday['name'],
                                'date': holiday['date'],
                                'rest': max(0, days_to_holiday)
                            }

                except requests.exceptions.RequestException as req_e:
                    print(f"API请求失败 ({api_url}): {req_e}")
                    continue

            # 如果所有API都失败，返回预设的假期信息
            return self._get_default_holiday()

        except Exception as e:
            print(f"获取假期信息时出错: {e}")
            return self._get_default_holiday()


def main():
    """主函数，演示各个功能"""
    calculator = RetirementCalculator()

    # 示例数据
    birth_date = "1989-12"
    identity = "男性"
    payday = 25

    print("=== 退休计算器功能演示 ===")
    print()

    # 1. 计算退休日期
    retirement_date = calculator.calculate_retirement_date(birth_date, identity)
    print(f"1. 退休日期计算：")
    print(f"   出生日期: {birth_date}")
    print(f"   身份: {identity}")
    print(f"   预计退休日期: {retirement_date}")
    print()

    # 2. 计算距离退休天数
    days_to_retirement = calculator.calculate_days_to_retirement(retirement_date)
    print(f"2. 距离退休天数: {days_to_retirement} 天")
    print()

    # 3. 计算星座
    constellation = calculator.calculate_constellation(birth_date + "-15")
    print(f"3. 星座计算: {constellation}")
    print()

    # 4. 查询星座财运
    fortune = calculator.get_constellation_fortune(constellation)
    print(f"4. 星座财运:")
    print(f"   今日财运: {fortune['fortune']}")
    print(f"   幸运颜色: {fortune['lucky_color']}")
    print(f"   幸运数字: {fortune['lucky_number']}")
    print()

    # 5. 计算周末倒计时
    days_to_weekend = calculator.calculate_days_to_weekend()
    print(f"5. 距离周末: {days_to_weekend} 天")
    print()

    # 6. 计算发工资倒计时
    days_to_payday = calculator.calculate_days_to_payday(payday)
    print(f"6. 距离发工资: {days_to_payday} 天 (每月{payday}号发工资)")
    print()

    # 7. 获取下一个假期
    next_holiday = calculator.get_next_holiday()
    if next_holiday:
        print(f"7. 下一个假期:")
        print(f"   假期名称: {next_holiday['name']}")
        print(f"   假期日期: {next_holiday['date']}")
        print(f"   距离假期: {next_holiday['rest']} 天")
    else:
        print(f"7. 暂无假期信息")


if __name__ == "__main__":
    main()