"""转写本地音视频，或保存宿主校对后的完整文字。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from uuid import uuid4
from media_analysis.config import PROJECT_CACHE_ROOT
from media_analysis.infrastructure.tasks import submit_task
from media_analysis.services.transcription import (
    transcribe_media,
    save_corrected_transcription,
)
from media_analysis.errors import AnalysisError


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_transcribe_video(
    media_path: Annotated[
        str, Field(description="首次识别时必填的本地音视频路径；保存校对结果时留空。")
    ] = "",
    language: Annotated[
        str, Field(description="识别语言代码，支持 zh、en，默认 zh；只用于首次识别。")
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
) -> Annotated[
    dict,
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
    if transcription_path:
        if media_path:
            raise AnalysisError("保存校对结果时只提供转写记录路径和校对文字")
        return save_corrected_transcription(transcription_path, corrected_text)
    if not media_path.strip() or corrected_text:
        raise AnalysisError(
            "首次转写请提供本地视频路径；校对文字须与转写记录路径一起提交"
        )
    run_id = f"transcribe-{uuid4().hex}"
    directory = PROJECT_CACHE_ROOT / "analysis" / run_id
    result = submit_task(
        cache_dir=directory,
        run_id=run_id,
        step="transcribe_video",
        fn=lambda: transcribe_media(media_path, language, directory),
    )
    return {**result, "poll_tool": "analysis_get_task"}
