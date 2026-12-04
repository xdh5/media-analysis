"""视频下载、转写、指标和任务查询工具。"""

from fastmcp import FastMCP
from typing import Annotated, Literal, Callable
from types import ModuleType
from pydantic import Field, JsonValue
from mcp.types import ToolAnnotations
from fastmcp.dependencies import Depends
from ..dependencies import get_media, get_metrics, get_task_reader


def register_tools(mcp: FastMCP) -> None:
    """将本模块的工具和资源注册到指定服务。"""

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_download_video(
        share_text: Annotated[
            str,
            Field(
                description="视频链接或平台分享文字；支持抖音、快手、B站、微博、小红书、YouTube、TikTok、视频号等现有下载来源。"
            ),
        ],
        output_path: Annotated[
            str, Field(description="本地保存路径；留空时使用本服务缓存目录。")
        ] = "",
        *,
        service: ModuleType = Depends(get_media),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 取得 result.video_path、平台、标题、描述、话题及封面地址；本工具只执行下载。"
        ),
    ]:
        """将视频分享文字或链接下载为本地视频。

        入参：
            share_text：视频链接或平台分享文字；支持抖音、快手、B站、微博、小红书、YouTube、TikTok、视频号等现有下载来源。
            output_path：本地保存路径；留空时使用本服务缓存目录。

        出参：
            返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 取得 result.video_path、平台、标题、描述、话题及封面地址；本工具只执行下载。"""
        return {
            **service.start_download(share_text, output_path),
            "poll_tool": "analysis_get_task",
        }

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_transcribe_video(
        media_path: Annotated[
            str,
            Field(description="首次识别时必填的本地音视频路径；保存校对结果时留空。"),
        ] = "",
        language: Annotated[
            str,
            Field(description="识别语言代码，支持 zh、en，默认 zh；只用于首次识别。"),
        ] = "zh",
        transcription_path: Annotated[
            str,
            Field(
                description="保存校对结果时必填，使用首次任务返回的转写记录路径；首次识别时留空。"
            ),
        ] = "",
        corrected_text: Annotated[
            str,
            Field(
                description="宿主阅读全文后修正错字和标点的完整文字；与 transcription_path 一起提交。"
            ),
        ] = "",
        *,
        service: ModuleType = Depends(get_media),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="首次调用返回 task_id、task_path、status、poll_tool；任务成功后 result 包含 raw_text、segments、correction_prompt 和 transcription_path。提交校对文字时直接返回更新的记录、text_path 和 corrected_by_host 状态，保留原始识别文字，不重复识别。"
        ),
    ]:
        """转写本地音视频，或保存宿主校对后的完整文字。

        入参：
            media_path：首次识别时必填的本地音视频路径；保存校对结果时留空。
            language：识别语言代码，支持 zh、en，默认 zh；只用于首次识别。
            transcription_path：保存校对结果时必填，使用首次任务返回的转写记录路径；首次识别时留空。
            corrected_text：宿主阅读全文后修正错字和标点的完整文字；与 transcription_path 一起提交。

        出参：
            首次调用返回 task_id、task_path、status、poll_tool；任务成功后 result 包含 raw_text、segments、correction_prompt 和 transcription_path。提交校对文字时直接返回更新的记录、text_path 和 corrected_by_host 状态，保留原始识别文字，不重复识别。"""
        result = service.transcribe_video(
            media_path, language, transcription_path, corrected_text
        )
        return (
            {**result, "poll_tool": "analysis_get_task"}
            if "task_path" in result
            else result
        )

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_start_douyin_analysis(
        *, service: Callable[..., dict] = Depends(get_metrics)
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 获取 result.observed_at、public_works 和 works；每条作品包含 work_id、title、published_at、duration_seconds、statistics、metrics。"
        ),
    ]:
        """读取当前授权抖音账号的公开作品和平台原始指标。

        入参：
            无。账号由用户配置的 DY_CREATOR_COOKIES 决定。

        出参：
            返回 task_id、task_path、status 和 poll_tool。通过 analysis_get_task 获取 result.observed_at、public_works 和 works；每条作品包含 work_id、title、published_at、duration_seconds、statistics、metrics。"""
        return {**service(), "poll_tool": "analysis_get_task"}

    @mcp.tool(annotations=ToolAnnotations(readOnlyHint=True, openWorldHint=True))
    def analysis_get_task(
        task_path: Annotated[
            str,
            Field(
                description="启动工具返回的任务文件路径；持续使用同一路径查询直到 done 为 true。"
            ),
        ],
        *,
        service: Callable[..., dict] = Depends(get_task_reader),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回 task_id、task_path、status、done、progress、duration_seconds、result 和 error。status 为 running、succeeded 或 failed；成功时 result 包含对应任务的下载路径、转写原文、采集记录或作品指标，失败时 error 包含原因。"
        ),
    ]:
        """查询已提交的后台任务进度和执行结果。

        入参：
            task_path：启动工具返回的任务文件路径；持续使用同一路径查询直到 done 为 true。

        出参：
            返回 task_id、task_path、status、done、progress、duration_seconds、result 和 error。status 为 running、succeeded 或 failed；成功时 result 包含对应任务的下载路径、转写原文、采集记录或作品指标，失败时 error 包含原因。"""
        return service(task_path=task_path)
