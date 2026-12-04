"""注册抖音研究工具，热点查询标记为只读。"""

from mcp.types import ToolAnnotations

from .collection import analysis_manage_authors, analysis_start_collection, analysis_get_task
from .media import analysis_download_video, analysis_transcribe_video
from ..workflows.douyin_analysis import analysis_start_douyin_analysis
from .author_styles import analysis_prepare_author_style, analysis_manage_author_styles, analysis_get_style_alchemy_reference
from .hotspots import hotspots_get_douyin, hotspots_get_kuaishou, hotspots_get_bilibili, hotspots_get_zhihu


def register_tools(server) -> None:
    """注册作者、作品获取和四个平台热点。"""
    for handler in (analysis_manage_authors, analysis_start_collection,
                    analysis_download_video, analysis_transcribe_video,
                    analysis_start_douyin_analysis, analysis_get_task,
                    analysis_prepare_author_style, analysis_manage_author_styles,
                    analysis_get_style_alchemy_reference):
        server.tool()(handler)
    for handler in (hotspots_get_douyin, hotspots_get_kuaishou, hotspots_get_bilibili, hotspots_get_zhihu):
        server.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))(handler)
