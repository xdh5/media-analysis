"""按需读取抖音账号、粉丝统计、作品列表和指定作品指标。"""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from ..infrastructure import douyin_creator

BEIJING_TIMEZONE = ZoneInfo("Asia/Shanghai")


def get_account() -> dict:
    """返回当前账号的基本信息和实时粉丝数。"""
    return {
        "observed_at": datetime.now(BEIJING_TIMEZONE).isoformat(),
        "account": douyin_creator.read_creator_account(),
    }


def _date_range(start_date: str, end_date: str) -> dict:
    """校验北京时间的统计日期并转换为平台格式。"""
    if bool(start_date) != bool(end_date):
        raise ValueError("start_date 和 end_date 需要一起填写")
    date_range = {}
    if start_date:
        start, end = date.fromisoformat(start_date), date.fromisoformat(end_date)
        if start > end or end >= datetime.now(BEIJING_TIMEZONE).date():
            raise ValueError("起始日期不能晚于结束日期，结束日期须早于今天")
        date_range = {"start_date": start.strftime("%Y%m%d"), "end_date": end.strftime("%Y%m%d")}
    return date_range


def _dated_metrics(metrics: list[dict], start_date: str, end_date: str, recent_days: int) -> dict:
    """保留请求范围与实际数据日期，返回平台原始指标和趋势。"""
    dates = sorted({trend["date_time"] for metric in metrics for trend in metric.get("trends", [])})
    return {
        "observed_at": datetime.now(BEIJING_TIMEZONE).isoformat(),
        "requested_start_date": start_date or None,
        "requested_end_date": end_date or None,
        "recent_days": recent_days if not start_date else None,
        "start_date": date.fromisoformat(dates[0]).isoformat() if dates else None,
        "end_date": date.fromisoformat(dates[-1]).isoformat() if dates else None,
        "metrics": metrics,
    }


def get_fans(start_date: str = "", end_date: str = "", recent_days: int = 7) -> dict:
    """返回指定日期或最近若干天的粉丝统计。"""
    metrics = douyin_creator.read_creator_fans(_date_range(start_date, end_date), recent_days)
    return _dated_metrics(metrics, start_date, end_date, recent_days)


def get_daily_trends(start_date: str = "", end_date: str = "", recent_days: int = 7) -> dict:
    """返回账号播放、互动、投稿和观看表现的每日趋势。"""
    metrics = douyin_creator.read_creator_daily_trends(_date_range(start_date, end_date), recent_days)
    return _dated_metrics(metrics, start_date, end_date, recent_days)


def get_work_details(work_id: str, sections: list[str] | None = None) -> dict:
    """返回指定作品的流量来源、搜索词或观众画像。"""
    selected = sections if sections is not None else ["traffic_sources", "search_keywords", "audience"]
    return {
        "observed_at": datetime.now(BEIJING_TIMEZONE).isoformat(),
        "work_id": work_id,
        "details": douyin_creator.read_creator_work_details(work_id, selected),
    }


def list_works(visibility: str = "all", cursor: str = "0", page_size: int = 12) -> dict:
    """读取一页作品并按可见范围筛选，返回下一页游标。"""
    if visibility not in {"all", "public", "private"}:
        raise ValueError("visibility 请选择 all、public 或 private")
    page = douyin_creator.read_creator_works(cursor, page_size)
    works = []
    for work in page["works"]:
        status = work.get("status") or {}
        is_public = (work.get("status_value") == 102 and status.get("private_status") == 0
                     and all(status.get(key) is False for key in (
                         "is_private", "self_see", "is_delete", "is_prohibited", "in_reviewing")))
        is_private = status.get("is_private") is True or status.get("private_status") == 1
        if visibility == "public" and not is_public or visibility == "private" and not is_private:
            continue
        timestamp = (work.get("timer") or {}).get("public_time") or work["create_time"]
        works.append({
            "work_id": str(work["aweme_id"]),
            "title": work.get("item_title") or work.get("desc") or "",
            "published_at": datetime.fromtimestamp(timestamp, BEIJING_TIMEZONE).isoformat(),
            "duration_seconds": work["duration"] / 1000 if work.get("duration") else None,
            "statistics": work.get("statistics"),
            "status_value": work.get("status_value"),
            "status": work.get("status"),
        })
    return {
        "observed_at": datetime.now(BEIJING_TIMEZONE).isoformat(),
        "visibility": visibility, "work_count": len(works), "works": works,
        "has_more": page["has_more"], "next_cursor": page["next_cursor"],
    }


def get_work_metrics(work_ids: list[str]) -> dict:
    """只返回指定作品的指标，不读取账号或遍历作品列表。"""
    works = douyin_creator.read_creator_work_metrics(work_ids)
    return {
        "observed_at": datetime.now(BEIJING_TIMEZONE).isoformat(),
        "work_count": len(works), "works": works,
    }
