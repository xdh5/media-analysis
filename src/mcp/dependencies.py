"""为 MCP 工具提供可注入的业务服务。"""

from types import ModuleType
from typing import Callable
from media_analysis.services import authors, media, author_styles
from media_analysis.services.collect_author_copies import start_author_collection
from media_analysis.services.douyin_performance import start_analysis
from media_analysis.infrastructure.hotspot_sources import fetch_hotspots
from media_analysis.infrastructure.tasks import poll_task


def get_authors() -> ModuleType:
    """提供作者管理业务。"""
    return authors


def get_media() -> ModuleType:
    """提供下载、转写和校对保存业务。"""
    return media


def get_styles() -> ModuleType:
    """提供作者风格校验与本地档案操作。"""
    return author_styles


def get_collection() -> Callable[..., dict]:
    """提供作者作品采集任务入口。"""
    return start_author_collection


def get_metrics() -> Callable[..., dict]:
    """提供抖音指标任务入口。"""
    return start_analysis


def get_hotspots() -> Callable[..., dict]:
    """提供平台榜单读取业务。"""
    return fetch_hotspots


def get_task_reader() -> Callable[..., dict]:
    """提供后台任务状态读取。"""
    return poll_task
