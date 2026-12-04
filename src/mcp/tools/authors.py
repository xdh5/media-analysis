"""作者名单与作品采集工具。"""

from fastmcp import FastMCP
from typing import Annotated, Literal, Callable
from types import ModuleType
from pydantic import Field, JsonValue
from mcp.types import ToolAnnotations
from fastmcp.dependencies import Depends
from ..dependencies import get_authors, get_collection


def register_tools(mcp: FastMCP) -> None:
    """将本模块的工具和资源注册到指定服务。"""

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_manage_authors(
        action: Annotated[
            Literal["list", "add", "remove"],
            Field(
                description="操作：list 查询、add 添加或更新、remove 删除，默认 list。"
            ),
        ] = "list",
        profile_url: Annotated[
            str,
            Field(description="作者主页、分享文字或账号标识；add 和 remove 时必填。"),
        ] = "",
        display_name: Annotated[
            str, Field(description="作者显示名；添加时留空会读取平台昵称。")
        ] = "",
        *,
        service: ModuleType = Depends(get_authors),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="authors 为当前作者名单，author_count 为数量；增删操作还返回 author，昵称读取异常时附带 nickname_warning。"
        ),
    ]:
        """管理本地作者名单。

        入参：
            action：操作：list 查询、add 添加或更新、remove 删除，默认 list。
            profile_url：作者主页、分享文字或账号标识；add 和 remove 时必填。
            display_name：作者显示名；添加时留空会读取平台昵称。

        出参：
            authors 为当前作者名单，author_count 为数量；增删操作还返回 author，昵称读取异常时附带 nickname_warning。"""
        if action == "list":
            return service.analysis_list_source_authors()
        if action == "add":
            changed = service.analysis_add_source_author(profile_url, display_name)
        else:
            changed = service.analysis_remove_source_author(profile_url)
        return {**changed, **service.analysis_list_source_authors()}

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
        """按作者获取作品，下载、转写并保存研究原文。

        入参：
            profile_url：作者主页、分享文字或账号标识，不要求事先加入名单。
            count：需要获取的最新未入库视频数量，范围 1～300。

        出参：
            返回 task_id、task_path、status 和 poll_tool。用 analysis_get_task 查询；成功结果包含 records、requested_count、selected_count、collected_count、saved_count、duplicate_count、completed 和 failures。completed 才表示达到请求条数，识别原文仍需宿主校对。"""
        return {**service(profile_url, count), "poll_tool": "analysis_get_task"}
