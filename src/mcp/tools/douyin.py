"""抖音账号、粉丝、作品指标、每日趋势与细分数据工具。"""

from types import ModuleType
from typing import Annotated, Literal

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from mcp.types import ToolAnnotations
from pydantic import Field, JsonValue

from ..dependencies import get_douyin


def register_tools(mcp: FastMCP) -> None:
    """注册按需查询的抖音工具。"""

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_douyin_account(
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回 observed_at 和 account，包含账号ID、昵称、抖音号、当前粉丝数、关注数、累计获赞。")]:
        """查看自己的抖音账号信息和当前粉丝数。

        入参：
            无。使用 DY_CREATOR_COOKIES 对应账号。

        出参：
            observed_at 为读取时间；account 包含 uid、nickname、unique_id、follower_count、following_count、total_favorited。
        """
        return service.get_account()

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_douyin_fans(
        start_date: Annotated[str, Field(description="统计起始日期 YYYY-MM-DD，与 end_date 一起填写；留空按 recent_days 查询。") ] = "",
        end_date: Annotated[str, Field(description="统计结束日期 YYYY-MM-DD，包含当天且早于今天；按北京时间。") ] = "",
        recent_days: Annotated[int, Field(description="未填日期时查询平台最新多少天的数据，默认7；填日期时以日期区间为准。", ge=1)] = 7,
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回采集时间、请求日期、实际数据日期及粉丝指标；每项包含英文标识、中文名称、数值和逐日趋势。")]:
        """查询涨粉、取关、净增、回访和每日变化，不读取作品。

        入参：
            start_date、end_date：同时填写起止日期，包含结束日；不传则按 recent_days 查询。
            recent_days：最近天数，默认7，填写日期时忽略。

        出参：
            observed_at、requested_start_date、requested_end_date、start_date、end_date、metrics。
            实际数据日期可能滞后；metrics 中每项保留 english_metric_name、metric_name、metric_value、trends。
            期末粉丝数来自统计期，当前粉丝数请用 analysis_get_douyin_account。
        """
        return service.get_fans(start_date, end_date, recent_days)

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_douyin_daily_trends(
        start_date: Annotated[str, Field(description="统计起始日期 YYYY-MM-DD，与 end_date 一起填写；留空按 recent_days 查询。") ] = "",
        end_date: Annotated[str, Field(description="统计结束日期 YYYY-MM-DD，包含当天且早于今天；按北京时间。") ] = "",
        recent_days: Annotated[int, Field(description="未填日期时查询平台最新多少天的数据，默认7；填日期时以日期区间为准。", ge=1)] = 7,
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回采集时间、请求范围、实际日期和 metrics；每项保留指标名、区间值、每日值及平台提供的 change_rate。")]:
        """查询账号每日播放、点赞、评论、分享和观看表现的变化。

        入参：
            start_date、end_date：可指定日期区间，包含结束日，结束日早于今天；不传则按最近天数查询。
            recent_days：最近天数，默认7；日期区间优先。使用 DY_CREATOR_COOKIES 对应账号。

        出参：
            observed_at、requested_start_date、requested_end_date、recent_days、start_date、end_date、metrics。
            每项包含 english_metric_name、metric_name、metric_value 和 trends；保留平台返回的播放、互动、投稿、观看表现等全部指标。
            每日趋势中的 value 为当日数值，change_rate 为平台提供的变化比例，例如0.1表示增长10%；缺失时不补造。
            start_date、end_date 是实际数据日期，可能滞后；不读取作品列表或保存历史快照。
        """
        return service.get_daily_trends(start_date, end_date, recent_days)

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_douyin_work_details(
        work_id: Annotated[str, Field(description="要查询的抖音作品ID，可从作品列表取得，不要传视频链接。", min_length=1)],
        sections: Annotated[list[Literal["traffic_sources", "search_keywords", "audience"]] | None, Field(description="选择细分数据：traffic_sources 流量来源、search_keywords 搜索词、audience 观众画像；留空取三项，仅请求选中的接口。", min_length=1)] = None,
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回 observed_at、work_id 和 details；details 仅包含选中分区，保留平台原始结构与空数据。")]:
        """查看指定作品的流量来源、搜索词或观众画像。

        入参：
            work_id：作品ID，使用 DY_CREATOR_COOKIES 对应账号。
            sections：按需选择 traffic_sources、search_keywords、audience；默认三项，重复项只查一次。

        出参：
            observed_at、work_id、details。只返回选中的分区：
            traffic_sources.play_source 为来源分布；search_keywords 保留 inspire_search、show_from；
            audience 保留性别、年龄、省份、城市等级、职业、活跃度等平台返回的画像字段。
            平台暂无数据时保留空结构，不推测原因或填充数值。
        """
        return service.get_work_details(work_id, sections)

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_list_douyin_works(
        visibility: Annotated[Literal["all", "public", "private"], Field(description="all 全部、public 已公开、private 私密，默认 all；只筛选当前页。") ] = "all",
        cursor: Annotated[str, Field(description="分页游标，首次传0，下一页使用返回的 next_cursor。") ] = "0",
        page_size: Annotated[int, Field(description="每次向平台请求的作品条数，默认12；平台可能限制实际条数，筛选后数量可能更少。", ge=1)] = 12,
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回采集时间、范围、当前页匹配数量、works、has_more 和 next_cursor；即使当前页无匹配，有下一页时仍需继续翻页。")]:
        """分页查看自己的抖音作品，可选全部、公开或私密。

        入参：
            visibility：作品范围，默认 all，包含接口返回的预约和审核等状态。
            cursor：首次0，之后使用 next_cursor。
            page_size：请求的每页条数，默认12；实际条数由平台返回，可见范围在当前页筛选。

        出参：
            observed_at、visibility、work_count、works、has_more、next_cursor。
            每条作品包含 work_id、title、published_at、duration_seconds、status_value、status 和列表自带的 statistics。
            详细指标使用 analysis_get_douyin_work_metrics；has_more 为 true 时可继续翻页。
        """
        return service.list_works(visibility, cursor, page_size)

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_douyin_work_metrics(
        work_ids: Annotated[list[str], Field(description="要查的作品ID列表，至少1个；可从作品列表获取，不要传视频链接。", min_length=1)],
        *, service: ModuleType = Depends(get_douyin),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回 observed_at、work_count、works；每项为 work_id 和平台原始 metrics，未提供时为 null，重复ID只读取一次。")]:
        """只查询指定作品的播放、互动、完播、观看时长和涨粉等指标。

        入参：
            work_ids：作品ID列表，账号使用 DY_CREATOR_COOKIES。

        出参：
            observed_at、work_count、works。每项包含 work_id 与原始 metrics；缺失为 null。
            指标保留平台原值，包括播放、点赞、评论、分享、收藏、完播率、2秒跳出率、平均观看时长、涨粉与取关等。
            返回的是当前指标，不代表两次查询之间的增量。
        """
        return service.get_work_metrics(work_ids)
