"""将视频分享文字或链接下载为本地视频。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from uuid import uuid4
from media_analysis.config import PROJECT_CACHE_ROOT
from media_analysis.infrastructure.tasks import submit_task
from media_analysis.services.download_video import download
from media_analysis.errors import AnalysisError


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_download_video(
    share_text: Annotated[
        str,
        Field(
            description="视频链接或平台分享文字；支持抖音、快手、B站、微博、小红书、YouTube、TikTok、视频号等现有下载来源。"
        ),
    ],
    output_path: Annotated[
        str, Field(description="本地保存路径；留空时使用本服务缓存目录。")
    ] = "",
) -> Annotated[
    dict,
    Field(
        description="返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 取得 result.video_path、平台、标题、描述、话题及封面地址；本工具只执行下载。"
    ),
]:
    """将视频分享文字或链接下载为本地视频。

    入参：
        share_text：视频链接或平台分享文字；支持抖音、快手、B站、微博、小红书、YouTube、TikTok、视频号等现有下载来源。
        output_path：本地保存路径；留空时使用本服务缓存目录。

    出参：
        返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 取得 result.video_path、平台、标题、描述、话题及封面地址；本工具只执行下载。"""
    if not share_text.strip():
        raise AnalysisError("请提供视频链接或分享文字")
    run_id = f"download-{uuid4().hex}"
    directory = PROJECT_CACHE_ROOT / "analysis" / run_id
    destination = output_path or str(directory / "video.mp4")
    result = submit_task(
        cache_dir=directory,
        run_id=run_id,
        step="download_video",
        fn=lambda: download(share_text, destination),
    )
    return {**result, "poll_tool": "analysis_get_task"}
