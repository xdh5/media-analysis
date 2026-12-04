"""查询已提交的后台任务进度和执行结果。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.infrastructure.tasks import poll_task


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
def analysis_get_task(
    task_path: Annotated[
        str,
        Field(
            description="启动工具返回的任务文件路径；持续使用同一路径查询直到 done 为 true。"
        ),
    ],
) -> Annotated[
    dict,
    Field(
        description="返回 task_id、task_path、status、done、progress、duration_seconds、result 和 error。status 为 running、succeeded 或 failed；成功时 result 包含对应任务的下载路径、转写原文、采集记录或作品指标，失败时 error 包含原因。"
    ),
]:
    """查询已提交的后台任务进度和执行结果。

    入参：
        task_path：启动工具返回的任务文件路径；持续使用同一路径查询直到 done 为 true。

    出参：
        返回 task_id、task_path、status、done、progress、duration_seconds、result 和 error。status 为 running、succeeded 或 failed；成功时 result 包含对应任务的下载路径、转写原文、采集记录或作品指标，失败时 error 包含原因。"""
    return poll_task(task_path=task_path)
