"""按模块注册对外工具，每个文件对应一个工具。"""

from importlib import import_module

TOOL_MODULES = (
    "manage_authors",
    "start_collection",
    "get_task",
    "download_video",
    "transcribe_video",
    "start_douyin_analysis",
    "prepare_author_style",
    "manage_author_styles",
    "get_style_alchemy_reference",
    "get_douyin_hotspots",
    "get_kuaishou_hotspots",
    "get_bilibili_hotspots",
    "get_zhihu_hotspots",
)


def register_tools():
    """导入带有 MCP 装饰器的工具模块。"""
    for name in TOOL_MODULES:
        import_module(f"{__package__}.{name}")
