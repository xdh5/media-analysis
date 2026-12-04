"""媒体下载、转写和校对保存的业务操作。"""

from uuid import uuid4
from media_analysis.infrastructure.collection import PROJECT_CACHE_ROOT
from media_analysis.infrastructure.tasks import submit_task
from media_analysis.infrastructure.tasks import AnalysisError
from .download_video import download
from .transcription import transcribe_media, save_corrected_transcription


def start_download(share_text: str, output_path: str = "") -> dict:
    """校验下载请求并提交后台任务，返回任务状态。"""
    if not share_text.strip():
        raise AnalysisError("请提供视频链接或分享文字")
    run_id = f"download-{uuid4().hex}"
    directory = PROJECT_CACHE_ROOT / "analysis" / run_id
    destination = output_path or str(directory / "video.mp4")
    result = submit_task(
        cache_dir=directory,
        run_id=run_id,
        step="download_video",
        fn=lambda: download(share_text, destination),
    )
    return result


def transcribe_video(
    media_path: str = "",
    language: str = "zh",
    transcription_path: str = "",
    corrected_text: str = "",
) -> dict:
    """首次识别时提交后台任务，已有转写记录时保存校对文字。"""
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
    return result
