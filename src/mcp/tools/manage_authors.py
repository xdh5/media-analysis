"""管理本地作者名单。"""

from typing import Annotated, Literal
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.services import authors
from media_analysis.errors import AnalysisError


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_manage_authors(
    action: Annotated[
        Literal["list", "add", "remove"],
        Field(description="操作：list 查询、add 添加或更新、remove 删除，默认 list。"),
    ] = "list",
    profile_url: Annotated[
        str, Field(description="作者主页、分享文字或账号标识；add 和 remove 时必填。")
    ] = "",
    display_name: Annotated[
        str, Field(description="作者显示名；添加时留空会读取平台昵称。")
    ] = "",
) -> Annotated[
    dict,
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
        return authors.analysis_list_source_authors()
    if action == "add":
        changed = authors.analysis_add_source_author(profile_url, display_name)
    elif action == "remove":
        changed = authors.analysis_remove_source_author(profile_url)
    else:
        raise AnalysisError("作者操作必须为 list、add 或 remove")
    return {**changed, **authors.analysis_list_source_authors()}
