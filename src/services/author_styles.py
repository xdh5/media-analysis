"""按本次完整样本校验并存取作者风格；内容分析和写作由宿主执行。"""

import hashlib
import json
import re

from importlib.resources import files
from pathlib import Path
from uuid import uuid4
from ..infrastructure.collection import PROJECT_CACHE_ROOT
from ..infrastructure.tasks import submit_task, AnalysisError
from .collect_author_copies import collect_author_copies
from ..infrastructure.author_styles import get_style, list_styles, set_default, save_local_style


DIMENSIONS = ("title_craft", "opening_craft", "rhythm", "language_style", "ending_craft")


def tag_sample(record):
    """从原始发布文案读取话题，保留出现顺序，不根据正文补造。"""
    metadata = record["metadata"]
    for field in ("source_title", "description", "title"):
        value = metadata.get(field)
        if isinstance(value, str):
            tags = list(dict.fromkeys(re.findall(r"#([^\s#]+)", value)))
            if tags:
                return {"case_id": record["id"], "field": f"metadata.{field}", "raw_text": value, "tags": tags}
    values = metadata.get("hashtags")
    if isinstance(values, list) and values and all(isinstance(value, str) for value in values):
        tags = list(dict.fromkeys(value.strip().lstrip("#") for value in values if value.strip().lstrip("#")))
        return {"case_id": record["id"], "field": "metadata.hashtags", "raw_text": values, "tags": tags}
    return {"case_id": record["id"], "field": None, "raw_text": None, "tags": []}


def _prompt(name):
    return files("media_analysis").joinpath("prompts", name).read_text(encoding="utf-8")


def read_methodology(name):
    if name not in {"analysis-framework", "style-profile-schema", "writing-skill-template"}:
        raise ValueError("请选择 analysis-framework、style-profile-schema 或 writing-skill-template")
    return _prompt(f"style-alchemy/{name}.md")


def load_samples(author, samples):
    """校验宿主本次提供的完整样本。"""
    if not author.strip():
        raise ValueError("须指定作者")
    rows = samples
    if not rows or len({row["id"] for row in rows}) != len(rows):
        raise ValueError("须提供完整且标识不重复的样本")
    if any(not row["content"].strip() for row in rows):
        raise ValueError("样本正文不能为空")
    if len(rows) < 5:
        raise ValueError(f"该作者只有{len(rows)}篇案例，至少需要5篇完整样本")
    identities = set()
    for record in rows:
        metadata = record["metadata"]
        identity = metadata.get("source_profile_url") or metadata.get("sec_user_id")
        if not identity:
            raise ValueError(f"案例{record['id']}缺少作者主页或账号ID")
        identities.add(identity.rstrip("/"))
    if len(identities) != 1:
        raise ValueError("名称对应多个作者，请使用具体主页或账号ID")
    identity = identities.pop()
    records = sorted(rows, key=lambda row: row["id"], reverse=True)
    metadata = records[0]["metadata"]
    display_name = metadata.get("author_name") or metadata.get("author") or author
    profile_id = "author-" + hashlib.sha256(identity.encode()).hexdigest()[:12]
    manifest = [{"case_id": row["id"], "title": row["title"],
                 "content_sha256": hashlib.sha256(row["content"].encode()).hexdigest(),
                 "tag_source_sha256": hashlib.sha256(json.dumps(tag_sample(row), ensure_ascii=False, sort_keys=True).encode()).hexdigest()} for row in records]
    return {"author_id": identity, "display_name": display_name, "profile_url": metadata.get("source_profile_url") or identity,
            "profile_id": profile_id, "sample_count": len(records), "sample_manifest": manifest, "samples": records}


def prepare_style(author, samples):
    """共用样本校验与分析材料整理，附上完整方法和模板。"""
    result = load_samples(author, samples)
    return {**result, "tag_samples": [tag_sample(row) for row in result["samples"]],
            "instructions": _prompt("author-style-distillation.md"),
            "methodology": json.loads(_prompt("style-alchemy/source.json")),
            "references": {name: read_methodology(name) for name in ("analysis-framework", "style-profile-schema", "writing-skill-template")},
            "sample_quality": "少于15篇时按现有样本标注局限；ASR状态保留，不声称逐条校听"}


def _prepare_homepage_style(profile_url: str, count: int, directory: Path, progress=None) -> dict:
    """获取主页作品原文并保存本次蒸馏材料。"""
    collected = collect_author_copies(profile_url, count, directory, progress=progress, only_new=False)
    if len(collected["records"]) < 5:
        raise AnalysisError("获取的完整作品不足5篇，无法准备风格分析", collected)
    samples = [{
        "id": row["aweme_id"], "title": row["caption"], "content": row["transcript_raw"],
        "metadata": {
            "source_profile_url": collected["profile_url"], "sec_user_id": collected["sec_user_id"],
            "author_name": row["author_name"], "source_title": row["caption"],
            "published_at": row["published_at"], "transcription_status": collected["transcription_status"],
        },
    } for row in collected["records"]]
    prepared = prepare_style(collected["profile_url"], samples)
    preparation_path = directory / "preparation.json"
    result = {
        **prepared, "preparation_path": str(preparation_path),
        **{key: collected[key] for key in (
            "requested_count", "selected_count", "collected_count", "reused_count", "completed", "failures",
        )},
    }
    directory.mkdir(parents=True, exist_ok=True)
    preparation_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def start_style_preparation(profile_url: str, count: int) -> dict:
    """提交主页蒸馏准备任务，复用作品采集和转写服务。"""
    if count < 5:
        raise ValueError("至少选择5篇作品")
    run_id = f"author-style-{uuid4().hex}"
    directory = PROJECT_CACHE_ROOT / "analysis" / run_id
    return submit_task(
        cache_dir=directory, run_id=run_id, step="prepare_author_style",
        fn=lambda progress: _prepare_homepage_style(profile_url, count, directory, progress),
    )


def save_prepared_style(preparation_path: str, style_profile: dict, analysis_report: str,
                        writing_skill: str, make_default: bool = False) -> dict:
    """使用本次准备记录校验并保存结果，无需重复传作品样本。"""
    prepared = json.loads(Path(preparation_path).read_text(encoding="utf-8"))
    return save_style(prepared["profile_url"], prepared["samples"], style_profile,
                      analysis_report, writing_skill, make_default)


def save_style(author, samples, style_profile, analysis_report, writing_skill, make_default=False):
    prepared = load_samples(author, samples)
    profile = dict(style_profile)
    if profile.get("profile_id") != prepared["profile_id"] or profile.get("sample_count") != prepared["sample_count"]:
        raise ValueError("风格标识和样本数须与准备结果一致")
    if profile.get("source_manifest") != prepared["sample_manifest"]:
        raise ValueError("样本内容已变化或未提交准备时的来源指纹，请重新准备")
    if any(not isinstance(profile.get(name), dict) or not profile[name] for name in DIMENSIONS):
        raise ValueError("风格档案须包含五个完整分析维度")
    samples = {row["id"]: row for row in prepared["samples"]}
    evidence = profile.get("evidence", [])
    for item in evidence:
        field = item.get("field", "content")
        if (item.get("dimension") not in DIMENSIONS or field not in {"title", "content"}
                or not item.get("quote") or item["quote"] not in samples.get(item.get("case_id"), {}).get(field, "")):
            raise ValueError("风格依据须引用本次样本中的连续原文")
    for dimension in DIMENSIONS:
        if len({item["case_id"] for item in evidence if item["dimension"] == dimension}) < 2:
            raise ValueError(f"{dimension}至少需要两篇不同案例的原文依据")
    if "tag_craft" in profile:
        craft = profile["tag_craft"]
        sources = {row["id"]: tag_sample(row) for row in prepared["samples"]}
        available = sum(bool(row["tags"]) for row in sources.values())
        if craft.get("sample_count") != len(samples) or craft.get("tagged_sample_count") != available:
            raise ValueError("标签样本数须与原始发布文案一致")
        seen = set()
        for item in craft.get("evidence", []):
            source = sources.get(item.get("case_id"))
            if not source or not source["tags"] or item.get("field") != source["field"] or item.get("tags") != source["tags"]:
                raise ValueError("标签依据须与本次案例原始话题及顺序一致")
            seen.add(item["case_id"])
        if len(seen) < min(2, available):
            raise ValueError("标签规律至少需要两篇有原始话题的案例依据；不足时如实记录")
    name = f"write-as-{prepared['profile_id']}"
    if not writing_skill.startswith("---\n") or f"name: {name}\n" not in writing_skill or "references/style_profile.yaml" not in writing_skill:
        raise ValueError("写作Skill须包含正确名称的frontmatter并读取风格档案")
    if not analysis_report.strip():
        raise ValueError("分析报告不能为空")
    profile.update(display_name=prepared["display_name"], schema_version="1.0")
    profile["methodology"] = json.loads(_prompt("style-alchemy/source.json"))
    profile["source_manifest"] = prepared["sample_manifest"]
    body = {key: prepared[key] for key in ("author_id", "display_name", "profile_url", "sample_manifest")}
    body.update(style_profile=profile, analysis_report=analysis_report, writing_skill=writing_skill)
    return save_local_style(body, make_default=make_default)
