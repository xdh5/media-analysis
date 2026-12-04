"""按作者采集作品工具。"""

from typing import Annotated, Callable

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from mcp.types import ToolAnnotations
from pydantic import Field, JsonValue

from ..dependencies import get_collection


def register_tools(mcp: FastMCP) -> None:
    """注册作者作品采集工具。"""

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_start_collection(
        profile_url: Annotated[
            str, Field(description="作者主页、分享文字或账号标识，不要求事先加入名单。")
        ],
        count: Annotated[
            int,
            Field(
                description="需要获取的最新未入库视频数量，范围 1～300。", ge=1, le=300
            ),
        ],
        *,
        service: Callable[..., dict] = Depends(get_collection),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回 task_id、task_path、status 和 poll_tool。用 analysis_get_task 查询；成功结果包含 records、requested_count、selected_count、collected_count、saved_count、duplicate_count、completed 和 failures。completed 才表示达到请求条数，识别原文仍需宿主校对。"
        ),
    ]:
        """获取指定抖音作者的新作品，下载视频、识别口播文字并保存为研究素材。

        跳过已入库作品，作者无需先加入名单。需要 DY_COOKIES 和 GROQ_API_KEY；识别文字需你校对。

        入参：
            profile_url：作者主页、分享文字或账号标识，不要求事先加入名单。
            count：需要获取的最新未入库视频数量，范围 1～300。

        出参：
            返回 task_id、task_path、status 和 poll_tool。用 analysis_get_task 查询；成功结果包含 records、requested_count、selected_count、collected_count、saved_count、duplicate_count、completed 和 failures。completed 才表示达到请求条数，识别原文仍需宿主校对。"""
        return {**service(profile_url, count), "poll_tool": "analysis_get_task"}
