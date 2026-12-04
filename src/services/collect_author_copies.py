"""获取指定作者的作品并直接保存研究原文。"""

from pathlib import Path

from media_analysis.services.list_author_works import (
    list_author_works,
    resolve_author_profile,
)
from media_analysis.infrastructure.tasks import AnalysisError
from ..infrastructure.collection import list_saved_script_ids, load_saved_scripts
from .collect_copy import collect_copy


def collect_author_copies(
    profile_url: str, count: int, cache_dir: str | Path, *, progress=None, only_new: bool = True
) -> dict:
    """共用作者选片、下载与转写；蒸馏时可复用已有作品原文。"""
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise AnalysisError("作品条数必须是正整数")
    author = resolve_author_profile(profile_url)
    works = list_author_works(author["profile_url"], min(1000, count * 20 if only_new else count))
    works.sort(key=lambda work: work["published_at"], reverse=True)
    seen = set(list_saved_script_ids()) if only_new else set()
    selected = []
    for work in works:
        if not work["is_video"] or work["aweme_id"] in seen:
            continue
        selected.append(work)
        seen.add(work["aweme_id"])
        if len(selected) == count:
            break
    records, failures = [], []
    saved_count = duplicate_count = reused_count = 0
    cached = load_saved_scripts([work["aweme_id"] for work in selected]) if not only_new else {}
    root = Path(cache_dir).resolve()
    for index, work in enumerate(selected, 1):
        if progress:
            progress(f"获取第{index}/{len(selected)}条作品：{work['aweme_id']}")
        source = {**work, **author, "search_rank": index}
        if work["aweme_id"] in cached:
            record = cached[work["aweme_id"]]
            records.append({**record, "source_profile_url": author["profile_url"], "sec_user_id": author["sec_user_id"]})
            reused_count += 1
            continue
        try:
            result = collect_copy(
                work["work_url"],
                root / work["aweme_id"],
                source=source,
            )
        except Exception as error:
            failures.append({"aweme_id": work["aweme_id"], "message": str(error)})
            continue
        records.extend(result["records"])
        saved_count += result["saved_count"]
        duplicate_count += result["duplicate_count"]
    return {
        **author,
        "requested_count": count,
        "selected_count": len(selected),
        "collected_count": len(records),
        "saved_count": saved_count,
        "duplicate_count": duplicate_count,
        "reused_count": reused_count,
        "completed": len(records) == count,
        "records": records,
        "transcription_status": "原始转写，未校听",
        "failures": failures,
    }


def start_author_collection(profile_url: str, count: int) -> dict:
    """提交作者作品采集任务，由任务执行器记录进度。"""
    import time
    from media_analysis.infrastructure.collection import PROJECT_CACHE_ROOT
    from media_analysis.infrastructure.tasks import submit_task

    run_id = f"run-{time.time_ns()}"
    directory = PROJECT_CACHE_ROOT / "analysis" / run_id
    return submit_task(
        cache_dir=directory,
        run_id=run_id,
        step="collect_author_copies",
        fn=lambda progress: collect_author_copies(
            profile_url, count, directory, progress=progress
        ),
    )
