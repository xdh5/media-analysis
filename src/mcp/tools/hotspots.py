"""抖音、快手、B站与知乎热点工具。"""

from fastmcp import FastMCP
from typing import Annotated, Literal, Callable
from types import ModuleType
from pydantic import Field, JsonValue
from mcp.types import ToolAnnotations
from fastmcp.dependencies import Depends
from ..dependencies import get_hotspots
from media_analysis.schemas.hotspots import HotspotRankingResult


def register_tools(mcp: FastMCP) -> None:
    """将本模块的工具和资源注册到指定服务。"""

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def hotspots_get_douyin(
        limit: Annotated[
            int,
            Field(
                description="最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。",
                ge=1,
                le=100,
            ),
        ] = 50,
        *,
        service: Callable[..., dict] = Depends(get_hotspots),
    ) -> Annotated[
        HotspotRankingResult,
        Field(
            description="返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"
        ),
    ]:
        """查询当前抖音热搜主榜。

        入参：
            limit：最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。

        出参：
            返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"""
        return HotspotRankingResult(**service("douyin", limit))

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def hotspots_get_kuaishou(
        limit: Annotated[
            int,
            Field(
                description="最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。",
                ge=1,
                le=100,
            ),
        ] = 50,
        *,
        service: Callable[..., dict] = Depends(get_hotspots),
    ) -> Annotated[
        HotspotRankingResult,
        Field(
            description="返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"
        ),
    ]:
        """查询当前快手首页热榜。

        入参：
            limit：最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。

        出参：
            返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"""
        return HotspotRankingResult(**service("kuaishou", limit))

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def hotspots_get_bilibili(
        limit: Annotated[
            int,
            Field(
                description="最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。",
                ge=1,
                le=100,
            ),
        ] = 50,
        *,
        service: Callable[..., dict] = Depends(get_hotspots),
    ) -> Annotated[
        HotspotRankingResult,
        Field(
            description="返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"
        ),
    ]:
        """查询当前B站热搜词榜。

        入参：
            limit：最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。

        出参：
            返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"""
        return HotspotRankingResult(**service("bilibili", limit))

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def hotspots_get_zhihu(
        limit: Annotated[
            int,
            Field(
                description="最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。",
                ge=1,
                le=100,
            ),
        ] = 50,
        *,
        service: Callable[..., dict] = Depends(get_hotspots),
    ) -> Annotated[
        HotspotRankingResult,
        Field(
            description="返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"
        ),
    ]:
        """查询当前知乎热榜。

        入参：
            limit：最多返回的条数，范围 1～100，默认 50；按原榜单顺序截取，不足时返回实际数量。

        出参：
            返回平台、榜单名、source_url、UTC 采集时间 fetched_at、完整榜单条数 total、实际条数 returned 和 items。每条包含 rank、id、title、hot、hot_text、url、tag；平台缺少的热度或标记为 null。"""
        return HotspotRankingResult(**service("zhihu", limit))
