"""抖音创作者接口，按需读取账号、粉丝、作品和指标。"""

import json
import os
from contextlib import contextmanager

import requests
from dotenv import load_dotenv

from media_analysis.infrastructure.collection import PROJECT_ROOT
from media_analysis.services.list_author_works._profile import get_profile

CREATOR_ORIGIN = "https://creator.douyin.com"


@contextmanager
def creator_session():
    """使用用户配置的创作者 Cookie 建立请求会话。"""
    load_dotenv(PROJECT_ROOT / ".env")
    cookie = os.getenv("DY_CREATOR_COOKIES", "").strip()
    if not cookie:
        raise RuntimeError("缺少 DY_CREATOR_COOKIES，请配置抖音创作者登录 Cookie")
    with requests.Session() as session:
        session.headers.update({
            "Cookie": cookie,
            "User-Agent": get_profile()["ua"],
            "Referer": CREATOR_ORIGIN + "/creator-micro/content/manage",
        })
        yield session


def _read(session: requests.Session, path: str, params: dict, headers=None, *, body: dict | None = None) -> dict:
    if body is None:
        response = session.get(CREATOR_ORIGIN + path, params=params, headers=headers, timeout=30)
    else:
        response = session.post(CREATOR_ORIGIN + path, json=body, headers=headers, timeout=30)
    response.raise_for_status()
    try:
        result = response.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise RuntimeError("抖音创作者接口未返回 JSON，请检查登录状态或平台验证要求") from exc
    if result.get("status_code") != 0:
        message = f"抖音接口 {path} 返回业务状态码 {result.get('status_code')}：{result.get('status_msg', '')}"
        if result.get("status_code") == 8:
            message += "；登录已失效，请更新 DY_CREATOR_COOKIES"
        raise RuntimeError(message)
    return result


def read_creator_account() -> dict:
    """读取当前账号信息。"""
    with creator_session() as session:
        account = _read(session, "/web/api/media/user/info/", {})["user"]
    return {key: account.get(key) for key in (
        "uid", "nickname", "unique_id", "follower_count", "following_count", "total_favorited",
    )}


def read_creator_fans(date_range: dict, recent_days: int) -> list[dict]:
    """按日期区间或最近天数读取粉丝统计。"""
    params = {"recent_days": recent_days}
    if date_range:
        params["date_range"] = json.dumps(date_range)
    with creator_session() as session:
        return _read(session, "/janus/douyin/creator/data/overview/dashboard/fans", params)["metrics"]


def read_creator_daily_trends(date_range: dict, recent_days: int) -> list[dict]:
    """读取账号各项指标的区间汇总和每日趋势。"""
    body = {"recent_days": recent_days}
    if date_range:
        body["date_range"] = date_range
    with creator_session() as session:
        return _read(session, "/janus/douyin/creator/data/overview/dashboard", {}, body=body)["metrics"]


def read_creator_work_details(work_id: str, sections: list[str]) -> dict:
    """只请求指定作品的选定分区。"""
    endpoints = {
        "traffic_sources": ("/janus/douyin/creator/data/item/play/source", {"aid": 2906, "item_id": work_id}),
        "search_keywords": ("/janus/douyin/creator/data/item_analysis/search/keyword", {"aid": 2906, "id": work_id}),
        "audience": ("/janus/douyin/creator/data/fans/item/portrait", {"item_id": work_id}),
    }
    details = {}
    with creator_session() as session:
        for section in dict.fromkeys(sections):
            path, params = endpoints[section]
            response = _read(session, path, params)
            details[section] = {key: value for key, value in response.items() if key not in {"status_code", "status_msg"}}
    return details


def read_creator_works(cursor: str, page_size: int) -> dict:
    """只读取一页作品，不请求单条作品指标。"""
    with creator_session() as session:
        response = _read(session, "/janus/douyin/creator/pc/work_list", {
            "status": 0, "count": page_size, "max_cursor": cursor,
            "scene": "star_atlas", "device_platform": "android", "aid": 1128,
        })
    data = response.get("data", response)
    works = data.get("aweme_list", data.get("work_list"))
    if not isinstance(works, list):
        raise RuntimeError("抖音创作者接口未返回作品列表")
    has_more = bool(data.get("has_more"))
    next_cursor = data.get("max_cursor", data.get("cursor"))
    if has_more and (next_cursor is None or str(next_cursor) == cursor):
        raise RuntimeError("抖音作品分页游标未前进")
    return {"works": works, "has_more": has_more, "next_cursor": str(next_cursor) if has_more else None}


def read_creator_work_metrics(work_ids: list[str]) -> list[dict]:
    """只读取指定作品的指标，保留平台的原始字段。"""
    works = []
    with creator_session() as session:
        for work_id in dict.fromkeys(work_ids):
            response = _read(session, "/web/api/creator/item/mget", {
                "ids": work_id, "fields": "metrics",
            }, {"Agw-Js-Conv": "str"})
            item = next((item for item in response["items"] if str(item["id"]) == work_id), None)
            works.append({"work_id": work_id, "metrics": item.get("metrics") or None if item else None})
    return works
