"""为 MCP 工具提供可注入的业务服务。"""

from types import ModuleType
from typing import Callable
from media_analysis.services import media, author_styles, douyin_performance
from media_analysis.services.collect_author_copies import start_author_collection
from media_analysis.infrastructure.hotspot_sources import fetch_hotspots
from media_analysis.infrastructure.tasks import poll_task


def get_media() -> ModuleType:
    """提供下载、转写和校对保存业务。"""
    return media


def get_styles() -> ModuleType:
    """提供作者风格校验与本地档案操作。"""
    return author_styles


def get_collection() -> Callable[..., dict]:
    """提供作者作品采集任务入口。"""
    return start_author_collection


def get_douyin() -> ModuleType:
    """提供抖音账号、粉丝和作品查询。"""
    return douyin_performance


def get_hotspots() -> Callable[..., dict]:
    """提供平台榜单读取业务。"""
    return fetch_hotspots


def get_task_reader() -> Callable[..., dict]:
    """提供后台任务状态读取。"""
    return poll_task
