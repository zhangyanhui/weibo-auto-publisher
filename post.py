#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微博自动发布主程序
程序入口和调度逻辑
支持定时执行和批量发布
"""

import sys
import os
import time
import datetime
import logging
from logging.handlers import RotatingFileHandler

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 尝试导入schedule模块
try:
    import schedule

    SCHEDULE_AVAILABLE = True
except ImportError:
    SCHEDULE_AVAILABLE = False
    print("警告: 未安装schedule模块，将无法使用定时功能")
    print("请运行 'pip install schedule' 安装该模块")

from weibo_content_generator import format_weibo_content, format_simple_weibo_content
from weibo_poster import post_weibo, post_weibo_with_hot_search_batch


# 配置日志
def setup_logger():
    """设置日志记录"""
    logger = logging.getLogger('weibo_auto_post')
    logger.setLevel(logging.INFO)

    # 创建日志目录
    if not os.path.exists('logs'):
        os.makedirs('logs')

    # 创建文件处理器
    file_handler = RotatingFileHandler(
        'logs/weibo_auto_post.log',
        maxBytes=1024 * 1024,  # 1MB
        backupCount=5
    )
    file_handler.setLevel(logging.INFO)

    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # 创建格式器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    # 添加处理器到日志记录器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# 初始化日志记录器
logger = setup_logger()


def post_weibo_auto(content_type="full"):
    """
    自动发布微博

    Args:
        content_type (str): 内容类型，"full"为完整版，"simple"为简洁版
    """
    try:
        logger.info("开始自动发布微博")
        logger.info(f"当前时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"内容类型: {'完整版' if content_type == 'full' else '简洁版'}")

        # 发布微博（为每个热搜关键词单独发布，每条微博都会重新生成内容）
        logger.info("正在发布微博...")
        logger.info(f"内容类型: {'完整版' if content_type == 'full' else '简洁版'}")
        logger.info("注意：每条微博都会重新生成内容，确保每条微博都有不同的随机网友")
        results = post_weibo_with_hot_search_batch(content_type)

        if results:
            success_count = sum(1 for r in results if r.get('success', False))
            total_count = len(results)
            
            logger.info(f"✅ 微博批量发布完成！成功 {success_count}/{total_count} 条")
            
            for i, result_info in enumerate(results, 1):
                keyword = result_info.get('keyword', f'第{i}条')
                if result_info.get('success', False):
                    logger.info(f"✅ {keyword} - 发布成功")
                    result = result_info.get('result', {})
                    if 'id' in result:
                        logger.info(f"   微博ID: {result['id']}")
                    if 'mid' in result:
                        logger.info(f"   微博MID: {result['mid']}")
                else:
                    logger.error(f"❌ {keyword} - 发布失败")
                    if 'error' in result_info:
                        logger.error(f"   错误信息: {result_info['error']}")
                    elif result_info.get('result'):
                        logger.error(f"   错误信息: {result_info['result'].get('msg', '未知错误')}")
            
            return success_count > 0
        else:
            logger.error("❌ 微博发布失败 - 未获取到热搜关键词")
            logger.error("可能的解决方案:")
            logger.error("1. 检查Cookie是否已过期，需要更新")
            logger.error("2. 确认st参数是否正确")
            logger.error("3. 检查网络连接")
            logger.error("4. 确认微博内容是否符合平台规范")
            logger.error("5. 检查热搜API是否正常")
            return False

    except Exception as e:
        logger.error(f"❌ 发生错误: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return False


def job_full_weibo():
    """定时任务：发布完整版微博"""
    logger.info("=" * 50)
    logger.info("执行定时任务：发布完整版微博")
    post_weibo_auto("full")


def job_simple_weibo():
    """定时任务：发布简洁版微博"""
    logger.info("=" * 50)
    logger.info("执行定时任务：发布简洁版微博")
    post_weibo_auto("simple")


def setup_schedule():
    """设置定时任务"""
    if not SCHEDULE_AVAILABLE:
        logger.error("schedule模块不可用，无法设置定时任务")
        return False

    try:
        # 每天上午9点发布完整版微博
        schedule.every().day.at("09:00").do(job_full_weibo)

        # 每天下午3点发布简洁版微博
        schedule.every().day.at("15:00").do(job_simple_weibo)

        logger.info("定时任务设置完成")
        logger.info("完整版微博发布时间: 每天 09:00")
        logger.info("简洁版微博发布时间: 每天 15:00")
        return True
    except Exception as e:
        logger.error(f"设置定时任务时出错: {str(e)}")
        return False


def run_scheduler():
    """运行定时调度器"""
    logger.info("微博自动发布系统启动")
    logger.info(f"启动时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # 检查schedule模块是否可用
    if not SCHEDULE_AVAILABLE:
        logger.error("schedule模块不可用，无法运行定时调度器")
        logger.info("请安装schedule模块: pip install schedule")
        return

    if not setup_schedule():
        logger.error("定时任务设置失败")
        return

    # 立即执行一次完整版微博发布（可选）
    logger.info("立即执行一次完整版微博发布测试")
    post_weibo_auto("full")

    # 运行调度器
    logger.info("开始运行定时调度器...")
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
        except KeyboardInterrupt:
            logger.info("程序被用户中断")
            break
        except Exception as e:
            logger.error(f"调度器发生错误: {str(e)}")
            time.sleep(60)  # 出错后等待1分钟再继续


def run_once(content_type="full"):
    """
    运行一次微博发布（非定时模式）

    Args:
        content_type (str): 内容类型，"full"为完整版，"simple"为简洁版
    """
    logger.info("运行单次微博发布")
    success = post_weibo_auto(content_type)
    if success:
        logger.info("单次微博发布完成")
    else:
        logger.error("单次微博发布失败")
    return success


def run_immediate():
    """立即运行一次微博发布（非定时模式）"""
    logger.info("立即运行微博发布")
    success = post_weibo_auto("full")
    if success:
        logger.info("微博发布完成")
    else:
        logger.error("微博发布失败")
    return success


if __name__ == "__main__":
    # 检查命令行参数
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()

        if command == "once":
            # 单次运行模式
            content_type = sys.argv[2] if len(sys.argv) > 2 else "full"
            run_once(content_type)
        elif command == "immediate":
            # 立即运行模式
            run_immediate()
        elif command == "test":
            # 测试模式，立即发布一条微博
            logger.info("测试模式：立即发布微博")
            post_weibo_auto("full")
        elif command == "schedule":
            # 定时模式
            if SCHEDULE_AVAILABLE:
                run_scheduler()
            else:
                logger.error("schedule模块不可用，无法运行定时模式")
                logger.info("请安装schedule模块: pip install schedule")
        else:
            logger.error(f"未知命令: {command}")
            logger.info("可用命令:")
            logger.info("  python post.py once [full|simple]  - 单次运行")
            logger.info("  python post.py immediate           - 立即运行")
            logger.info("  python post.py test                - 测试模式")
            logger.info("  python post.py schedule            - 定时运行（需要schedule模块）")
    else:
        # 默认立即运行模式
        run_immediate()
