
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博热搜排行榜获取脚本
"""

import requests
import json
import time
import logging
from typing import List, Dict, Optional
import re

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WeiboHotSearch:
    """微博热搜排行榜类"""

    def __init__(self, dashscope_api_key=None):
        """初始化"""
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://s.weibo.com/top/summary'
        }
        self.session.headers.update(self.headers)

        # 通义千问API密钥
        self.dashscope_api_key = dashscope_api_key or self._get_api_key_from_env()

    def _get_api_key_from_env(self):
        """从环境变量获取API密钥"""
        import os
        return os.environ.get('DASHSCOPE_API_KEY')

    def is_positive_sentiment_by_qwen(self, keyword: str) -> bool:
        """
        使用通义千问判断热搜词是否为正向情感

        Args:
            keyword (str): 热搜关键词

        Returns:
            bool: True表示正向，False表示负面
        """
        try:
            # 如果没有API密钥，使用简单判断
            if not self.dashscope_api_key:
                logger.warning("未配置DashScope API密钥，使用简单规则判断情感")
                return self._simple_sentiment_judgment(keyword)

            # 构造提示词
            prompt = f"""
            请判断以下微博热搜词的情感倾向：

            热搜词：{keyword}

            请回答"正向"或"负面"，并简要说明理由。
            只需要回答"正向"或"负面"即可，不需要其他内容。
            """

            # 调用通义千问API
            response = self._call_qwen_api(prompt)

            if response:
                # 解析结果
                result_text = response.lower().strip()
                if "正向" in result_text or "正面" in result_text:
                    logger.info(f"通义千问判断 '{keyword}' 为正向情感")
                    return True
                elif "负面" in result_text or "负面" in result_text:
                    logger.info(f"通义千问判断 '{keyword}' 为负面情感")
                    return False
                else:
                    # 无法判断时使用默认规则
                    logger.warning(f"通义千问无法明确判断 '{keyword}' 的情感倾向，使用默认规则")
                    return self._simple_sentiment_judgment(keyword)
            else:
                # API调用失败时使用默认规则
                logger.warning(f"通义千问API调用失败，使用默认规则判断 '{keyword}' 的情感")
                return self._simple_sentiment_judgment(keyword)

        except Exception as e:
            logger.error(f"使用通义千问判断情感时出错: {e}")
            # 出错时使用简单判断
            return self._simple_sentiment_judgment(keyword)

    def _call_qwen_api(self, prompt: str) -> Optional[str]:
        """
        调用通义千问API

        Args:
            prompt (str): 提示词

        Returns:
            str: API返回的结果文本
        """
        try:
            url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

            headers = {
                "Authorization": f"Bearer {self.dashscope_api_key}",
                "Content-Type": "application/json"
            }

            data = {
                "model": "qwen-turbo",
                "input": {
                    "prompt": prompt
                },
                "parameters": {
                    "max_tokens": 100,
                    "temperature": 0.1,  # 使用较低的温度以获得更确定的结果
                    "top_p": 0.8
                }
            }

            response = requests.post(url, headers=headers, json=data, timeout=10)

            if response.status_code == 200:
                result = response.json()
                if "output" in result and "text" in result["output"]:
                    return result["output"]["text"]
                else:
                    logger.error(f"通义千问API返回格式错误: {result}")
                    return None
            else:
                logger.error(f"通义千问API调用失败，状态码: {response.status_code}, 响应: {response.text}")
                return None

        except Exception as e:
            logger.error(f"调用通义千问API时出错: {e}")
            return None

    def _simple_sentiment_judgment(self, keyword: str) -> bool:
        """
        简单的情感判断规则（备用方案）

        Args:
            keyword (str): 热搜关键词

        Returns:
            bool: True表示正向，False表示负面
        """
        # 转换为小写进行匹配
        keyword_lower = keyword.lower()

        # 明显的负面关键词
        negative_keywords = [
            '死亡', '事故', '灾难', '悲剧', '自杀', '犯罪', '腐败', '丑闻',
            '负面', '危机', '冲突', '战争', '恐怖', '暴力', '泄露', '造假',
            '欺诈', '违法', '违规', '处罚', '倒闭', '破产', '失业', '裁员',
            '疫情', '疾病', '感染', '确诊', '悲剧', '不幸', '恶劣', '严重',
            '重大', '紧急', '危险', '威胁', '恐慌', '担忧', '焦虑', '愤怒',
            '不满', '抗议', '罢工', '对立', '分裂', '争议', '纠纷', '诉讼'
        ]

        # 检查是否包含明显的负面关键词
        for negative_word in negative_keywords:
            if negative_word in keyword_lower:
                # 但也需要考虑一些特殊情况，比如"战胜疫情"是正向的
                positive_exceptions = [
                    '战胜', '克服', '解决', '成功', '胜利', '好转', '改善', '恢复',
                    '救援', '帮助', '支援', '团结', '合作', '进步', '发展', '创新'
                ]

                # 如果包含正面例外词，则仍可能是正向的
                for exception in positive_exceptions:
                    if exception in keyword_lower:
                        return True

                # 否则判断为负面
                return False

        # 默认认为是正面或中性的（保留）
        return True

    def get_positive_hot_search_keywords_with_hash(self) -> Optional[List[str]]:
        """
        获取正向微博热搜关键词列表（带#号）

        Returns:
            List[str]: 正向热搜关键词列表，每个关键词前后都带有#号
        """
        # 获取所有热搜关键词
        all_keywords = self.get_hot_search_keywords()

        if all_keywords:
            # 过滤出正向关键词
            positive_keywords = []
            for keyword in all_keywords:
                if self.is_positive_sentiment_by_qwen(keyword):
                    positive_keywords.append(keyword)
                else:
                    logger.info(f"过滤掉负面热搜词: {keyword}")

            # 为每个正向关键词添加#号
            hashed_positive_keywords = [f"#{keyword}#" for keyword in positive_keywords]
            return hashed_positive_keywords
        else:
            return None

    def get_hot_search_keywords_with_hash(self) -> Optional[List[str]]:
        """
        获取微博热搜关键词列表（带#号）

        Returns:
            List[str]: 热搜关键词列表，每个关键词前后都带有#号
        """
        keywords = self.get_hot_search_keywords()

        if keywords:
            # 为每个关键词添加#号
            hashed_keywords = [f"#{keyword}#" for keyword in keywords]
            return hashed_keywords
        else:
            return None

    def get_hot_search_keywords(self) -> Optional[List[str]]:
        """
        获取微博热搜关键词列表（仅关键词，无热度值和标识）

        Returns:
            List[str]: 热搜关键词列表
        """
        hot_list = self.get_hot_search_realtime()

        if not hot_list:
            # 如果实时热搜获取失败，尝试其他方法
            logger.info("实时热搜获取失败，尝试其他方法...")
            hot_list = self.get_hot_search_top()

        if hot_list:
            # 只提取关键词，去除热度值和标识
            keywords = [item.get('keyword', '') for item in hot_list if item.get('keyword', '')]
            # 去除"新"、"热"等标识词（如果在关键词末尾）
            cleaned_keywords = []
            for keyword in keywords:
                # 去除末尾的标识词
                cleaned_keyword = re.sub(r'\s*(新|热|荐|沸|爆|直播)$', '', keyword).strip()
                if cleaned_keyword:
                    cleaned_keywords.append(cleaned_keyword)
            return cleaned_keywords
        else:
            logger.error("获取热搜数据失败")
            return None

    def get_hot_search_realtime(self) -> Optional[List[Dict]]:
        """
        获取微博实时热搜榜

        Returns:
            List[Dict]: 热搜列表，每个元素包含排名、关键词、热度等信息
        """
        try:
            # 微博热搜API
            url = "https://weibo.com/ajax/side/hotSearch"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get('ok') != 1:
                logger.error("API返回错误")
                return None

            # 解析热搜数据
            hot_search_data = data.get('data', {})
            realtime_data = hot_search_data.get('realtime', [])

            hot_list = []
            for index, item in enumerate(realtime_data[:20]):  # 取前20条
                hot_item = {
                    'rank': index + 1,
                    'keyword': item.get('word', ''),
                    'hot_score': item.get('num', 0),
                    'label': item.get('label_name', ''),
                    'icon': item.get('icon_desc', ''),
                    'url': f"https://s.weibo.com/weibo?q={item.get('word', '')}"
                }
                hot_list.append(hot_item)

            return hot_list

        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求错误: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            logger.error(f"获取热搜榜时发生错误: {e}")
            return None

    def get_hot_search_top(self) -> Optional[List[Dict]]:
        """
        获取微博热搜榜Top数据

        Returns:
            List[Dict]: 热搜列表
        """
        try:
            # 另一个可能的热搜API
            url = "https://weibo.com/ajax/statuses/hotTopics"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            data = response.json()

            if data.get('ok') != 1:
                logger.warning("热搜Top API返回错误，尝试备用方法")
                return self._get_hot_search_fallback()

            # 解析数据
            topics_data = data.get('data', {}).get('topics', [])

            hot_list = []
            for index, item in enumerate(topics_data[:20]):  # 取前20条
                hot_item = {
                    'rank': index + 1,
                    'keyword': item.get('topic', ''),
                    'hot_score': item.get('readCount', 0),
                    'url': item.get('url', '')
                }
                hot_list.append(hot_item)

            return hot_list

        except requests.exceptions.RequestException as e:
            logger.error(f"网络请求错误: {e}")
            return self._get_hot_search_fallback()
        except Exception as e:
            logger.error(f"获取热搜榜时发生错误: {e}")
            return self._get_hot_search_fallback()

    def _get_hot_search_fallback(self) -> Optional[List[Dict]]:
        """
        备用方法获取热搜数据

        Returns:
            List[Dict]: 热搜列表
        """
        try:
            # 通过网页抓取方式获取
            url = "https://s.weibo.com/top/summary"

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            # 使用正则表达式提取热搜数据
            # 这是一种备用方案，可能需要根据实际页面结构调整
            content = response.text

            # 尝试提取热搜关键词
            pattern = r'<td class="td-02">\s*<a href="[^"]*"[^>]*>([^<]+)</a>'
            matches = re.findall(pattern, content)

            hot_list = []
            for index, keyword in enumerate(matches[:20]):  # 取前20条
                hot_item = {
                    'rank': index + 1,
                    'keyword': keyword.strip(),
                    'url': f"https://s.weibo.com/weibo?q={keyword.strip()}"
                }
                hot_list.append(hot_item)

            if hot_list:
                logger.info("使用备用方法成功获取热搜数据")
                return hot_list
            else:
                logger.warning("备用方法也未能获取到热搜数据")
                return None

        except Exception as e:
            logger.error(f"备用方法获取热搜数据失败: {e}")
            return None

    def get_hot_search_comments_users(self, keyword: str, max_users: int = 20) -> List[str]:
        """
        获取热搜关键词相关微博的评论用户
        
        Args:
            keyword: 热搜关键词
            max_users: 最大用户数量
            
        Returns:
            List[str]: 评论用户昵称列表
        """
        try:
            # 搜索相关微博
            search_url = "https://m.weibo.cn/api/container/getIndex"
            params = {
                'containerid': f'100103type=1&q={keyword}',
                'page_type': 'searchall'
            }
            
            response = self.session.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data.get('ok') != 1:
                logger.warning(f"搜索微博失败: {keyword}")
                return []
            
            cards = data.get('data', {}).get('cards', [])
            users = set()
            
            # 从微博卡片中提取用户信息
            for card in cards[:8]:  # 增加处理的微博数量
                if card.get('card_type') == 9:  # 微博卡片
                    mblog = card.get('mblog', {})
                    if mblog:
                        # 获取微博作者（但要验证质量）
                        user_info = mblog.get('user', {})
                        if user_info and user_info.get('screen_name'):
                            author_name = user_info['screen_name']
                            if self._validate_user_quality(author_name):
                                users.add(author_name)
                        
                        # 从微博正文中提取@用户
                        self._extract_comment_users_from_text(mblog.get('text', ''), users)
                        
                        # 如果有转发内容，也从中提取用户
                        retweeted_status = mblog.get('retweeted_status')
                        if retweeted_status:
                            # 转发原作者
                            orig_user = retweeted_status.get('user', {})
                            if orig_user and orig_user.get('screen_name'):
                                orig_name = orig_user['screen_name']
                                if self._validate_user_quality(orig_name):
                                    users.add(orig_name)
                            
                            # 转发内容中的@用户
                            self._extract_comment_users_from_text(retweeted_status.get('text', ''), users)
            
            # 使用AI过滤官方账号，只保留普通用户
            all_users = list(users)
            if all_users:
                filtered_users = self._filter_official_accounts(all_users)
                logger.info(f"从热搜'{keyword}'中提取到{len(all_users)}个用户，过滤后剩余{len(filtered_users)}个普通用户")
                return filtered_users[:max_users]
            else:
                # 如果没有提取到用户，返回空列表
                logger.warning(f"未能从热搜'{keyword}'中提取到任何用户")
                return []
            
        except Exception as e:
            logger.error(f"获取热搜评论用户失败: {e}")
            return []
    
    def _extract_comment_users_from_text(self, text: str, users: set):
        """
        从微博文本中提取@用户
        
        Args:
            text: 微博文本
            users: 用户集合
        """
        # 改进的@用户提取正则表达式
        # 支持中文、英文、数字、下划线、连字符、点号
        at_pattern = r'@([\u4e00-\u9fa5a-zA-Z0-9_.-]+)'
        matches = re.findall(at_pattern, text)
        
        for match in matches:
            # 清理用户名（去除末尾的标点符号）
            cleaned_user = re.sub(r'[.。，,：:；;！!？?]+$', '', match)
            
            # 基本质量检查
            if self._validate_user_quality(cleaned_user):
                users.add(cleaned_user)
        
        # 同时尝试提取回复格式的用户名
        reply_pattern = r'回复@([\u4e00-\u9fa5a-zA-Z0-9_.-]+)'
        reply_matches = re.findall(reply_pattern, text)
        
        for match in reply_matches:
            cleaned_user = re.sub(r'[.。，,：:；;！!？?]+$', '', match)
            if self._validate_user_quality(cleaned_user):
                users.add(cleaned_user)
    
    def _filter_official_accounts(self, users: List[str]) -> List[str]:
        """
        利用大模型过滤官方账号，只保留普通用户
        
        Args:
            users: 用户名列表
            
        Returns:
            List[str]: 过滤后的普通用户列表
        """
        if not users:
            return []
            
        try:
            # 构建更详细的prompt让AI判断哪些是普通用户
            users_text = "、".join(users)
            prompt = f"""
请仔细分析以下微博用户名列表，准确识别出哪些是真实的普通个人用户。

用户名列表：{users_text}

详细判断标准：
【普通个人用户特征】：
- 个人昵称、网名、真实姓名
- 包含个人爱好、性格特征的名字
- 带有数字、符号的个性化昵称
- 地域+个人特征的组合
- 明显的个人化表达

【需要排除的账号类型】：
- 官方账号：含"官方"、"官微"、"客服"等
- 媒体账号：新闻、日报、晚报、电视台、广播、频道、资讯、传媒等
- 机构账号：政府、企业、学校、医院、银行等机构名
- 品牌账号：知名品牌、产品名称
- 营销账号：明显的营销、推广性质账号
- 功能账号：热搜、榜单、数据等功能性账号
- 过于简单：纯数字、单个字符、明显随机字符串

请严格按照标准筛选，只返回确定是普通个人用户的名字，用逗号分隔。如果没有符合条件的普通用户，返回"无"。
"""
            
            response = self._call_qwen_api(prompt)
            if response and response.strip() != "无":
                # 解析AI返回的用户名
                filtered_users = [user.strip() for user in response.split(',') if user.strip()]
                # 确保返回的用户名都在原始列表中，并进行二次验证
                valid_users = []
                for user in filtered_users:
                    if user in users and self._validate_user_quality(user):
                        valid_users.append(user)
                
                logger.info(f"AI过滤结果：从{len(users)}个用户中筛选出{len(valid_users)}个普通用户")
                return valid_users
            else:
                logger.warning("AI过滤失败，使用简单规则过滤")
                return self._simple_filter_official_accounts(users)
                
        except Exception as e:
            logger.error(f"AI过滤官方账号失败: {e}")
            return self._simple_filter_official_accounts(users)
    
    def _simple_filter_official_accounts(self, users: List[str]) -> List[str]:
        """
        简单规则过滤官方账号
        
        Args:
            users: 用户名列表
            
        Returns:
            List[str]: 过滤后的用户列表
        """
        # 扩展的官方账号关键词
        official_keywords = [
            # 官方相关
            '官方', '官微', '客服', '认证', '蓝V',
            # 媒体相关
            '新闻', '日报', '晚报', '早报', '时报', '电视台', '广播', '媒体', '网', 
            '频道', '资讯', '报社', '传媒', '集团', '出版', '杂志', '周刊',
            # 知名媒体
            '人民', '央视', '新华', '中国', '国际', '环球', '财经', '澎湃',
            '界面', '观察者', '第一财经', 'BBC', 'CNN',
            # 平台相关
            '头条', '热搜', '微博', '抖音', '快手', '小红书', '知乎', 'B站',
            # 机构相关
            '政府', '法院', '检察院', '公安', '消防', '交警', '银行', '保险',
            '医院', '大学', '学院', '研究所', '基金会', '协会',
            # 商业相关
            '公司', '企业', '品牌', '旗舰店', '专卖店', '4S店', '科技',
            '投资', '地产', '房产', '汽车', '手机', '数码',
            # 功能账号
            '榜单', '排行', '数据', '统计', '分析', '测评', '评测',
            '推荐', '精选', '合集', '专题', '直播', '主播'
        ]
        
        filtered_users = []
        for user in users:
            if self._validate_user_quality(user):
                # 检查是否包含官方关键词
                is_official = any(keyword in user for keyword in official_keywords)
                if not is_official:
                    filtered_users.append(user)
        
        return filtered_users
    
    def _validate_user_quality(self, user: str) -> bool:
        """
        验证用户名质量
        
        Args:
            user: 用户名
            
        Returns:
            bool: 是否为高质量用户名
        """
        if not user or len(user.strip()) == 0:
            return False
            
        user = user.strip()
        
        # 长度检查
        if len(user) <= 1 or len(user) > 15:
            return False
            
        # 纯数字检查
        if user.isdigit():
            return False
            
        # 纯符号检查
        if all(not c.isalnum() and not '\u4e00' <= c <= '\u9fff' for c in user):
            return False
            
        # 重复字符检查（如：aaaaaa, 111111）
        if len(set(user)) <= 2 and len(user) > 4:
            return False
            
        # 明显的测试账号
        test_patterns = ['test', 'demo', 'example', '测试', '演示', '样例']
        if any(pattern in user.lower() for pattern in test_patterns):
            return False
            
        # 过多特殊字符
        special_char_count = sum(1 for c in user if not c.isalnum() and not '\u4e00' <= c <= '\u9fff')
        if special_char_count > len(user) // 2:
            return False
            
        return True
    
    def _generate_simulated_users(self, keyword: str, count: int) -> List[str]:
        """
        基于关键词生成模拟用户名
        
        Args:
            keyword: 关键词
            count: 生成数量
            
        Returns:
            List[str]: 模拟用户名列表
        """
        import random
        
        # 用户名前缀
        prefixes = [
            "热心网友", "吃瓜群众", "路过的", "关注", "支持", "围观", 
            "默默关注", "来看看", "路人甲", "好奇宝宝", "热搜观察员"
        ]
        
        # 用户名后缀
        suffixes = [
            "小可爱", "呀", "哦", "呢", "吖", "酱", "子", "儿", 
            "2024", "88", "99", "520", "666", "888"
        ]
        
        # 情感词汇
        emotions = [
            "开心", "快乐", "幸福", "甜美", "可爱", "温暖", "阳光", 
            "正能量", "小确幸", "美好", "治愈", "暖心"
        ]
        
        users = []
        for i in range(count):
            # 随机生成用户名
            user_type = random.choice(['prefix_suffix', 'emotion_suffix', 'keyword_related'])
            
            if user_type == 'prefix_suffix':
                username = random.choice(prefixes) + random.choice(suffixes)
            elif user_type == 'emotion_suffix':
                username = random.choice(emotions) + random.choice(suffixes)
            else:  # keyword_related
                # 基于关键词生成相关用户名
                clean_keyword = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9]', '', keyword)[:3]
                username = f"{clean_keyword}爱好者{random.choice(suffixes)}"
            
            users.append(username)
        
        return users

    def format_hot_search_content(self, hot_list: List[Dict], max_items: int = 10) -> str:
        """
        格式化热搜内容为微博文本

        Args:
            hot_list (List[Dict]): 热搜列表
            max_items (int): 最大显示条数

        Returns:
            str: 格式化后的微博内容
        """
        if not hot_list:
            return "暂无热搜数据"

        content_lines = []
        content_lines.append("#微博热搜# #热点话题#")
        content_lines.append("")
        content_lines.append("🔥 微博实时热搜榜 Top🔥")
        content_lines.append("")

        for item in hot_list[:max_items]:
            rank = item.get('rank', 0)
            keyword = item.get('keyword', '')
            hot_score = item.get('hot_score', 0)
            label = item.get('label', '')

            # 格式化热度
            if hot_score > 0:
                if hot_score >= 1000000:
                    hot_text = f"{hot_score / 1000000:.1f}亿"
                elif hot_score >= 10000:
                    hot_text = f"{hot_score / 10000:.1f}万"
                else:
                    hot_text = str(hot_score)
            else:
                hot_text = ""

            # 添加标签
            label_text = f" [{label}]" if label else ""

            line = f"{rank:2d}. {keyword}{label_text} {hot_text}"
            content_lines.append(line)

        content_lines.append("")
        content_lines.append("🌐 数据来源：微博热搜榜")
        content_lines.append(f"🕒 更新时间：{time.strftime('%Y-%m-%d %H:%M:%S')}")
        content_lines.append("📌 热点追踪，掌握时事动态！")

        return "\n".join(content_lines)


def main():
    """主函数"""
    logger.info("开始获取微博热搜榜...")

    # 创建热搜获取器（需要配置DashScope API密钥）
    dashscope_api_key = None
    try:
        import os
        dashscope_api_key = os.environ.get('DASHSCOPE_API_KEY')
        if not dashscope_api_key:
            print("提示：如需使用通义千问判断热搜词情感，请设置环境变量 DASHSCOPE_API_KEY")
    except:
        pass

    hot_search = WeiboHotSearch(dashscope_api_key)

    # 获取正向热搜关键词（带#号）
    logger.info("正在获取正向热搜关键词（带#号）...")
    positive_hashed_keywords = hot_search.get_positive_hot_search_keywords_with_hash()

    if positive_hashed_keywords:
        logger.info(f"成功获取到 {len(positive_hashed_keywords)} 个正向热搜关键词")

        # 打印正向热搜关键词
        print("\n" + "=" * 50)
        print("正向微博热搜关键词 Top（带#号）")
        print("=" * 50)
        for i, keyword in enumerate(positive_hashed_keywords[:20], 1):
            print(f"{i:2d}. {keyword}")

        return positive_hashed_keywords
    else:
        logger.error("获取正向热搜关键词失败")
        return None


def get_positive_hot_search_list_with_hash(dashscope_api_key=None) -> Optional[List[str]]:
    """
    简单接口：获取正向微博热搜关键词列表（带#号）

    Args:
        dashscope_api_key (str): DashScope API密钥

    Returns:
        List[str]: 正向热搜关键词列表，每个关键词前后都带有#号
    """
    hot_search = WeiboHotSearch(dashscope_api_key)
    return hot_search.get_positive_hot_search_keywords_with_hash()


def get_hot_search_list_with_hash() -> Optional[List[str]]:
    """
    简单接口：获取微博热搜关键词列表（带#号）

    Returns:
        List[str]: 热搜关键词列表，每个关键词前后都带有#号
    """
    hot_search = WeiboHotSearch()
    return hot_search.get_hot_search_keywords_with_hash()


def get_hot_search_list() -> Optional[List[str]]:
    """
    简单接口：获取微博热搜关键词列表（不带#号）

    Returns:
        List[str]: 热搜关键词列表
    """
    hot_search = WeiboHotSearch()
    return hot_search.get_hot_search_keywords()


if __name__ == "__main__":
    main()