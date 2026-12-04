"""当前抖音账号公开作品与原始指标的后台入口。"""

from media_analysis.config import PROJECT_CACHE_ROOT
from media_analysis.infrastructure.tasks import submit_task as runner_submit_task
from media_analysis.services.douyin_performance import gather_douyin_works


def analysis_start_douyin_analysis() -> dict:
    """只读获取当前登录抖音账号的公开作品和平台原始指标。用 analysis_get_task 读取结果。"""
    result = runner_submit_task(
        cache_dir=PROJECT_CACHE_ROOT / "analysis" / "douyin-analysis",
        run_id="douyin-works",
        step="collect_douyin_works",
        fn=gather_douyin_works,
    )
    return {**result, "poll_tool": "analysis_get_task"}
