"""
日志模块 - 快捷文件夹打开器
提供统一的日志记录功能，按日期分文件存储到 logs/ 目录
"""

import logging
import os
import sys
from datetime import datetime


def _get_base_dir():
    """获取基础目录：打包后为exe所在目录，开发时为脚本所在目录"""
    if getattr(sys, 'frozen', False):
        # PyInstaller打包后，使用exe所在目录
        return os.path.dirname(sys.executable)
    else:
        # 开发环境，使用脚本所在目录
        return os.path.dirname(os.path.abspath(__file__))


def setup_logger(name="fils", log_dir=None):
    """
    配置并返回logger实例
    参数 name: logger名称
    参数 log_dir: 日志目录，默认为基础目录下的 logs/ 文件夹
    """
    logger = logging.getLogger(name)

    # 避免重复添加handler
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)

    # 日志目录：基础目录下的 logs/ 文件夹，首次使用时自动创建
    if log_dir is None:
        log_dir = os.path.join(_get_base_dir(), "logs")
    os.makedirs(log_dir, exist_ok=True)

    # 日志文件名：按日期命名 YYYY-MM-DD.log
    log_file = os.path.join(log_dir, f"{datetime.now().strftime('%Y-%m-%d')}.log")

    # 文件handler：记录所有级别到文件
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # 控制台handler：仅INFO及以上输出到终端
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S"
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    return logger
