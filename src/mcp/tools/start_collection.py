"""按作者获取作品，下载、转写并保存研究原文。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.services.collection_tasks import (
    analysis_start_collect_author_copies,
)
from media_analysis.errors import AnalysisError


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_start_collection(
    profile_url: Annotated[
        str, Field(description="作者主页、分享文字或账号标识，不要求事先加入名单。")
    ],
    count: Annotated[
        int,
        Field(description="需要获取的最新未入库视频数量，范围 1～300。", ge=1, le=300),
    ],
) -> Annotated[
    dict,
    Field(
        description="返回 task_id、task_path、status 和 poll_tool。用 analysis_get_task 查询；成功结果包含 records、requested_count、selected_count、collected_count、saved_count、duplicate_count、completed 和 failures。completed 才表示达到请求条数，识别原文仍需宿主校对。"
    ),
]:
    """按作者获取作品，下载、转写并保存研究原文。

    入参：
        profile_url：作者主页、分享文字或账号标识，不要求事先加入名单。
        count：需要获取的最新未入库视频数量，范围 1～300。

    出参：
        返回 task_id、task_path、status 和 poll_tool。用 analysis_get_task 查询；成功结果包含 records、requested_count、selected_count、collected_count、saved_count、duplicate_count、completed 和 failures。completed 才表示达到请求条数，识别原文仍需宿主校对。"""
    if not profile_url.strip() or not 1 <= count <= 300:
        raise AnalysisError("请提供作者主页和 1 到 300 的作品条数")
    result = analysis_start_collect_author_copies(profile_url, count)
    return {**result, "poll_tool": "analysis_get_task"}
