"""查询当前快手首页热榜。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.infrastructure.hotspot_sources import fetch_hotspots
from media_analysis.schemas.hotspots import HotspotRankingResult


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
    return HotspotRankingResult(**fetch_hotspots("kuaishou", limit))
