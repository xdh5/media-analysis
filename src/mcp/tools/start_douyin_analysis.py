"""读取当前授权抖音账号的公开作品和平台原始指标。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.config import PROJECT_CACHE_ROOT
from media_analysis.infrastructure.tasks import submit_task as runner_submit_task
from media_analysis.services.douyin_performance import gather_douyin_works


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_start_douyin_analysis() -> Annotated[
    dict,
    Field(
        description="返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 获取 result.observed_at、public_works 和 works；每条作品包含 work_id、title、published_at、duration_seconds、statistics、metrics。"
    ),
]:
    """读取当前授权抖音账号的公开作品和平台原始指标。

    入参：
        无。账号由用户配置的 DY_CREATOR_COOKIES 决定。

    出参：
        返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 获取 result.observed_at、public_works 和 works；每条作品包含 work_id、title、published_at、duration_seconds、statistics、metrics。"""
    result = runner_submit_task(
        cache_dir=PROJECT_CACHE_ROOT / "analysis" / "douyin-analysis",
        run_id="douyin-works",
        step="collect_douyin_works",
        fn=gather_douyin_works,
    )
    return {**result, "poll_tool": "analysis_get_task"}
