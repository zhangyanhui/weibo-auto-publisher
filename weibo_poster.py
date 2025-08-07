import requests
import re
import json
import time
import random
import datetime
import os
import mimetypes
import hashlib
from time import time as timestamp
from weibo_hot_search import WeiboHotSearch
from weibo_content_generator import format_weibo_content, format_simple_weibo_content, get_random_lucky_user, get_random_blessing


def calculate_file_md5(file_path):
    """
    计算文件的MD5哈希值

    Args:
        file_path (str): 文件路径

    Returns:
        str: 文件的MD5哈希值
    """
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def check_cookie_validity(cookie_str):
    """
    检查Cookie是否有效

    Args:
        cookie_str (str): Cookie字符串

    Returns:
        bool: Cookie是否有效
    """
    # 从Cookie中提取SUB值
    sub_match = re.search(r'SUB=([^;]+)', cookie_str)
    if not sub_match:
        print("警告：Cookie中没有SUB字段，可能已失效")
        return False

    # 从Cookie中提取过期时间
    alf_match = re.search(r'ALF=([^;]+)', cookie_str)
    if alf_match:
        try:
            # ALF通常是时间戳
            expiry_timestamp = int(alf_match.group(1).split('_')[-1])
            current_timestamp = int(time.time())

            # 如果过期时间小于当前时间，则Cookie已过期
            if expiry_timestamp < current_timestamp:
                print(f"警告：Cookie已过期，过期时间：{datetime.datetime.fromtimestamp(expiry_timestamp)}")
                return False

            # 如果过期时间在24小时内，提示即将过期
            if expiry_timestamp - current_timestamp < 86400:  # 24小时 = 86400秒
                print(f"警告：Cookie即将在24小时内过期，过期时间：{datetime.datetime.fromtimestamp(expiry_timestamp)}")
        except (ValueError, IndexError):
            print("警告：无法解析Cookie过期时间")

    return True


def post_weibo_with_hot_search_batch(content_type="full"):
    """
    为每个热搜关键词单独发布一条微博

    Args:
        content_type (str): 内容类型，"full"为完整版，"simple"为简洁版

    Returns:
        list: 发布结果列表
    """
    results = []
    try:
        print("正在获取微博热搜榜...")
        hot_search = WeiboHotSearch()
        hot_keywords = hot_search.get_positive_hot_search_keywords_with_hash()

        if hot_keywords and len(hot_keywords) > 0:
            # 取前5个热搜关键词
            top_hot_keywords = hot_keywords[:5]
            print(f"获取到 {len(top_hot_keywords)} 个正向热搜关键词")

            for i, keyword in enumerate(top_hot_keywords, 1):
                try:
                    # 为每条微博生成不同的随机用户和祝福语，传递热搜关键词以从评论中抓取用户
                    # 去掉关键词的#号，只传递纯关键词
                    clean_keyword = keyword.strip('#')
                    lucky_user = get_random_lucky_user(hot_search_keyword=clean_keyword)
                    if lucky_user:
                        print(f"为第 {i} 条微博生成随机用户: {lucky_user}（来源：热搜'{clean_keyword}'评论）")
                    else:
                        print(f"第 {i} 条微博未能从热搜'{clean_keyword}'获取到用户，将跳过@用户环节")

                    # 为每条微博重新生成内容，确保每条微博都有不同的随机网友
                    if content_type == "full":
                        base_content = format_weibo_content(hot_search_keyword=clean_keyword)
                    else:
                        base_content = format_simple_weibo_content(hot_search_keyword=clean_keyword)

                    # 为每个热搜关键词生成单独的微博内容
                    weibo_content = f"{keyword}\n\n{base_content}"
                    print(f"正在发布第 {i} 条微博，热搜关键词: {keyword}")

                    # 发布微博
                    result = post_weibo(weibo_content)
                    results.append({
                        'keyword': keyword,
                        'result': result,
                        'success': result and result.get('ok') == 1
                    })

                    if result and result.get('ok') == 1:
                        print(f"✅ 第 {i} 条微博发布成功")
                    else:
                        print(f"❌ 第 {i} 条微博发布失败")

                    # 发布间隔，避免频率过快
                    if i < len(top_hot_keywords):
                        print("等待30秒后发布下一条...")
                        time.sleep(30)

                except Exception as e:
                    print(f"发布第 {i} 条微博时出错: {str(e)}")
                    results.append({
                        'keyword': keyword,
                        'result': None,
                        'success': False,
                        'error': str(e)
                    })
        else:
            print("未获取到热搜关键词")

    except Exception as e:
        print(f"获取热搜榜时出错: {str(e)}")

    return results


def post_weibo(content):
    """
    发布单条微博内容

    Args:
        content (str): 微博文字内容

    Returns:
        dict: 发布结果，失败返回None
    """

    # 请求URL
    url = "https://weibo.com/ajax/statuses/update"

    # Cookie信息 - 请在运行前更新Cookie
    cookie_str = "PC_TOKEN=bb158d88fe; XSRF-TOKEN=M_FN0-kPnKnRahJmb534S6NC; SCF=Ak0EDU6vY1LVtshMiWQ-49zyR8rYIYGq4zsd2iLod1S_Z2y2_1wmO7wpeURl063XAxVCnF53h_oI73DISkATOW4.; SUB=_2A25Flq99DeRhGeBO7VMQ8SfKyD2IHXVm7a61rDV8PUNbmtANLW7CkW9NRfaQEQrILsEZxB9dg1uqJUiH9B7nklpV; SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WhHGlGUFSMf1KezRUg8uHK15JpX5KzhUgL.Foq7So2peK.ce022dJLoIERLxK-LBo5L12qLxK-LBo5L12qLxK-LBo5L12qLxKML1h2LBo5LxKML1h2LBoWs; ALF=02_1757047853; WBPSESS=fJV-Jsny4LK18_OdYNfMWyd1T5Ljd9dyG_ifxUli4yWqjyzTm6tRtk9DyTRTlSmesM6xWipwK8qaLnZQYzC8jkpTB6hCb_evlepXlg_QJdIqZI6WPckZA_B7qmDCjECMbOC4ipCjBsE2bmITuHS9gA=="

    # 检查Cookie是否有效
    if not check_cookie_validity(cookie_str):
        print("Cookie无效或已过期，请更新Cookie后重试")
        return None

    # 从Cookie中提取XSRF-TOKEN
    xsrf_token_match = re.search(r'XSRF-TOKEN=([^;]+)', cookie_str)
    if not xsrf_token_match:
        print("无法从Cookie中提取XSRF-TOKEN")
        return None
    xsrf_token = xsrf_token_match.group(1)

    # 请求头信息（添加X-XSRF-TOKEN）
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-encoding": "gzip, deflate, br, zstd",
        "accept-language": "zh-CN,zh;q=0.9,en-US;q=0.8,en;q=0.7,zh-TW;q=0.6",
        "client-version": "v2.47.98",
        "content-type": "application/x-www-form-urlencoded",
        "cookie": cookie_str,
        "origin": "https://weibo.com",
        "priority": "u=1, i",
        "referer": "https://weibo.com/",
        "sec-ch-ua": "\"Not)A;Brand\";v=\"8\", \"Chromium\";v=\"138\", \"Google Chrome\";v=\"138\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "server-version": "v2025.08.05.4",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36",
        "x-requested-with": "XMLHttpRequest",
        "X-XSRF-TOKEN": xsrf_token
    }

    # 如果有图片，先上传图片
    # pic_ids = []
    # upload_failed = False
    # if image_paths:
    #     for image_path in image_paths:
    #         # 尝试多次上传图片
    #         for attempt in range(max_retries):
    #             print(f"尝试上传图片 {image_path}，第 {attempt + 1}/{max_retries} 次尝试")
    #             pic_id = upload_image(image_path, headers, 1)  # 单次尝试，由外层循环控制重试
    #             if pic_id:
    #                 pic_ids.append(pic_id)
    #                 print(f"成功上传图片 {image_path}，ID: {pic_id}")
    #                 break
    #             else:
    #                 print(f"第 {attempt + 1} 次上传失败，{'将重试' if attempt < max_retries - 1 else '已达最大重试次数'}")
    #                 # 添加延迟避免请求过快
    #                 if attempt < max_retries - 1:
    #                     delay = random.uniform(1.0, 3.0)
    #                     print(f"等待 {delay:.2f} 秒后重试...")
    #                     time.sleep(delay)

    #         # 如果所有尝试都失败
    #         if not pic_id:
    #             upload_failed = True
    #             print(f"警告：图片 {image_path} 上传失败，将继续处理其他图片")

    #         # 添加延迟避免请求过快
    #         time.sleep(random.uniform(0.5, 1.5))

    #     # 如果所有图片都上传失败，提示用户
    #     if not pic_ids and upload_failed:
    #         print("警告：所有图片上传失败，将发布纯文本微博")
    #     elif upload_failed:
    #         print("警告：部分图片上传失败，将使用成功上传的图片发布微博")

    # 从Cookie中提取st参数
    st_match = re.search(r'WBPSESS=([^;]+)', cookie_str)
    st_param = ""
    if st_match:
        # 使用WBPSESS的前8个字符作为st参数
        st_param = st_match.group(1)[:8]
    else:
        print("警告：无法从Cookie中提取st参数，使用默认值")
        st_param = "fJV-Jsny"

    # 请求参数
    data = {
        "content": content,
        "st": st_param
    }

    # 如果有图片，添加图片信息
    # if pic_ids:
    #     data["pic_ids"] = json.dumps(pic_ids)

    try:
        response = requests.post(url, headers=headers, data=data)
        result = response.json()
        print(result)

        if result.get("ok") == 1:
            print("微博发布成功！")
            return result
        else:
            print(f"发布失败: {result.get('msg', '未知错误')}")
            return None

    except Exception as e:
        print(f"请求发生错误: {str(e)}")
        return None


def upload_image(image_path, headers, max_retries=3):
    """
    上传图片到微博服务器

    Args:
        image_path (str): 图片文件路径
        headers (dict): 请求头信息
        max_retries (int): 最大重试次数

    Returns:
        str: 图片ID，上传失败返回None
    """
    # 图片上传URL - 使用更可靠的接口
    upload_url = "https://weibo.com/ajax/statuses/uploadPic"
    # 备用上传URL
    backup_upload_url = "https://picupload.weibo.com/interface/upload.php"

    # 检测图片MIME类型
    mime_type, _ = mimetypes.guess_type(image_path)
    if not mime_type:
        # 默认为JPEG
        mime_type = "image/jpeg"
    print(f"检测到图片类型: {mime_type}")

    # 检查文件是否存在
    if not os.path.exists(image_path):
        print(f"错误：图片文件不存在: {image_path}")
        return None

    # 检查文件大小
    file_size = os.path.getsize(image_path) / 1024 / 1024  # 转换为MB
    if file_size > 20:  # 微博图片上传限制通常为20MB
        print(f"警告：图片文件过大 ({file_size:.2f}MB)，可能超过微博上传限制")

    # 上传图片需要的参数
    upload_params = {
        "file_source": "1",
        "cs": "2110288010",
        "ent": "miniblog",
        "appid": "339644097",
        "uid": "6061119631",
        "ori": "1",
        "mpos": "1",
        "nick": "0",
        "pri": "0",
        "mime": mime_type
    }

    # 计算文件MD5值
    raw_md5 = calculate_file_md5(image_path)
    upload_params["raw_md5"] = raw_md5

    # 添加文件大小参数
    file_size_bytes = os.path.getsize(image_path)
    upload_params["file_size"] = str(file_size_bytes)

    # 添加请求ID
    request_id = str(int(timestamp() * 1000))  # 当前时间戳（毫秒）
    upload_params["request_id"] = request_id

    retry_count = 0
    while retry_count < max_retries:
        try:
            print(f"尝试上传图片 {image_path}，第 {retry_count + 1}/{max_retries} 次尝试")
            # 添加随机延迟，避免频繁请求
            if retry_count > 0:
                delay = random.uniform(1.0, 3.0)
                print(f"等待 {delay:.2f} 秒后重试...")
                time.sleep(delay)

            # 读取图片文件
            with open(image_path, 'rb') as f:
                # 克隆headers并设置Content-Type为application/octet-stream
                upload_headers = headers.copy()
                upload_headers.pop('content-type', None)  # 先移除旧的content-type
                upload_headers['content-type'] = 'application/octet-stream'  # 设置为application/octet-stream

                # 尝试使用新API上传
                try:
                    print(f"使用主要API上传: {upload_url}")
                    files = {'pic': f}
                    response = requests.post(
                        upload_url,
                        headers=upload_headers,
                        files=files,
                        allow_redirects=True
                    )

                    # 如果新API失败，尝试使用备用API
                    if response.status_code != 200:
                        print(f"主要API上传失败，状态码: {response.status_code}，尝试备用API")
                        f.seek(0)  # 重置文件指针
                        # 读取文件内容为二进制数据
                        file_data = f.read()
                        # 直接发送二进制数据，不使用files参数
                        response = requests.post(
                            backup_upload_url,
                            headers=upload_headers,
                            params=upload_params,
                            data=file_data,  # 直接发送二进制数据
                            allow_redirects=True
                        )
                except Exception as e:
                    print(f"主要API上传失败: {str(e)}，尝试备用API")
                    f.seek(0)  # 重置文件指针
                    # 读取文件内容为二进制数据
                    file_data = f.read()
                    # 直接发送二进制数据，不使用files参数
                    response = requests.post(
                        backup_upload_url,
                        headers=upload_headers,
                        params=upload_params,
                        data=file_data,  # 直接发送二进制数据
                        allow_redirects=True
                    )

                # 解析返回数据
                if response.status_code == 200:
                    # 尝试直接解析JSON响应
                    try:
                        result = response.json()
                        # 检查是否成功上传
                        if result.get('pic_id'):
                            pic_id = result['pic_id']
                            print(f"图片上传成功，ID: {pic_id}")
                            return pic_id
                        elif result.get('data') and result['data'].get('pics'):
                            # 获取图片ID
                            pic_id = list(result['data']['pics'].keys())[0]
                            print(f"图片上传成功，ID: {pic_id}")
                            return pic_id
                        else:
                            print(f"API返回格式不符合预期: {result}")
                            # 继续处理其他可能的格式
                    except Exception as e:
                        print(f"JSON解析失败，尝试其他格式: {str(e)}")

                    # 如果直接解析失败，继续使用原有逻辑
                    json_text = response.text
                elif response.status_code == 302 and 'Location' in response.headers:
                    redirect_url = response.headers['Location']
                    print(f"正在跟随重定向到: {redirect_url}")
                    try:
                        # 检查重定向URL是否为空
                        if not redirect_url.strip():
                            print("警告：重定向URL为空，无法跟随重定向")
                        else:
                            # 确保URL有正确的协议前缀
                            if not redirect_url.startswith(('http://', 'https://')):
                                redirect_url = 'https:' + redirect_url if redirect_url.startswith(
                                    '//') else 'https://' + redirect_url
                                print(f"修正后的重定向URL: {redirect_url}")

                            redirect_response = requests.get(redirect_url, headers=upload_headers)
                            print(f"重定向响应状态码: {redirect_response.status_code}")
                            json_text = redirect_response.text
                            # 打印部分响应内容用于调试
                            print(f"重定向响应内容前100个字符: {json_text[:100] if json_text else '空响应'}")
                    except Exception as e:
                        print(f"跟随重定向时发生错误: {str(e)}")
                        # 继续使用原始响应
                        print("使用原始响应继续处理")

                # 打印响应内容的前100个字符用于调试
                print(f"响应内容前100个字符: {json_text[:100] if json_text else '空响应'}")

                if json_text and json_text.startswith('<script>'):
                    # 处理JSONP格式
                    start = json_text.find('(') + 1
                    end = json_text.rfind(')')
                    json_text = json_text[start:end]

                try:
                    result = json.loads(json_text)
                except json.JSONDecodeError as e:
                    print(f"JSON解析错误: {str(e)}")
                    print(f"尝试解析的内容: {json_text[:200]}...")

                    # 检查是否是HTML响应，尝试从中提取信息
                    if json_text.strip().startswith('<html'):
                        print("检测到HTML响应，尝试使用备用上传方法...")
                        # 尝试使用备用上传URL
                        try:
                            # 备用上传URL
                            backup_upload_url = "https://weibo.com/ajax/statuses/uploadPic"
                            print(f"使用备用上传URL: {backup_upload_url}")

                            # 重新打开文件
                            with open(image_path, 'rb') as f:
                                # 确保使用正确的Content-Type
                                backup_headers = upload_headers.copy()
                                backup_headers['content-type'] = 'application/octet-stream'
                                # 读取文件内容为二进制数据
                                file_data = f.read()
                                backup_response = requests.post(
                                    backup_upload_url,
                                    headers=backup_headers,
                                    params=upload_params,
                                    data=file_data,  # 直接发送二进制数据
                                    allow_redirects=True
                                )

                                if backup_response.status_code == 200:
                                    try:
                                        backup_result = backup_response.json()
                                        if backup_result.get('pic_id'):
                                            pic_id = backup_result['pic_id']
                                            print(f"备用方法图片上传成功，ID: {pic_id}")
                                            return pic_id
                                        else:
                                            print(f"备用上传失败: {backup_result}")
                                    except Exception as be:
                                        print(f"备用上传解析错误: {str(be)}")
                        except Exception as be:
                            print(f"备用上传方法失败: {str(be)}")
                    return None
                # 处理不同格式的响应
                if result.get('data') and result['data'].get('pics'):
                    # 获取图片ID
                    pic_id = list(result['data']['pics'].keys())[0]
                    print(f"图片上传成功，ID: {pic_id}")
                    return pic_id
                elif result.get('pic_id'):
                    # 某些情况下直接返回pic_id
                    pic_id = result.get('pic_id')
                    print(f"图片上传成功，ID: {pic_id}")
                    return pic_id
                elif result.get('data') and isinstance(result['data'], str) and result['data'].startswith('http'):
                    # 有时返回图片URL而不是ID
                    pic_url = result['data']
                    # 从URL中提取ID
                    pic_id_match = re.search(r'/([^/]+)\.(jpg|png|gif|jpeg)', pic_url)
                    if pic_id_match:
                        pic_id = pic_id_match.group(1)
                        print(f"从URL提取图片上传成功，ID: {pic_id}")
                        return pic_id
                else:
                    print(f"图片上传失败: {result}")
                    return None

            # 如果状态码不是200
            print(f"图片上传请求失败，状态码: {response.status_code}")
            return None

        except Exception as e:
            print(f"图片上传发生错误: {str(e)}")
            retry_count += 1
            if retry_count >= max_retries:
                print(f"已达到最大重试次数 {max_retries}，上传失败")
                return None
            print(f"准备第 {retry_count + 1} 次重试...")


# 使用示例
if __name__ == "__main__":
    # 仅文字微博
    # weibo_content = "这是一条测试微博"
    # post_weibo(weibo_content)

    # 带图片的微博
    weibo_content = "https://weibo.com/6061119631/PEvKRuiv6"
    # image_paths = ["/Users/yanhuizhang/PycharmProjects/weibo-auto-publisher/WechatIMG4.jpg", "/Users/yanhuizhang/PycharmProjects/weibo-auto-publisher/tp.jpg"]

    # 设置最大重试次数为5，增加成功率
    result = post_weibo(weibo_content)

    if result:
        print("\n微博发布完成！")
        if 'id' in result:
            print(f"微博ID: {result['id']}")
        if 'mid' in result:
            print(f"微博MID: {result['mid']}")
    else:
        print("\n微博发布失败，请检查错误信息并重试。")
        print("可能的原因：")
        print("1. Cookie已过期，需要更新")
        print("2. 图片上传失败，可能是网络问题或格式不支持")
        print("3. st参数错误，需要从网页获取最新值")
        print("4. 内容违规被拦截")
