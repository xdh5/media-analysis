"""作者风格准备和结果保存工具。"""

from types import ModuleType
from typing import Annotated

from fastmcp import FastMCP
from fastmcp.dependencies import Depends
from mcp.types import ToolAnnotations
from pydantic import Field, JsonValue

from ..dependencies import get_styles


def register_tools(mcp: FastMCP) -> None:
    """注册两个蒸馏工具，并提供已保存档案的读取资源。"""

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_prepare_author_style(
        profile_url: Annotated[str, Field(description="要蒸馏的抖音作者主页链接。")],
        count: Annotated[int, Field(description="希望选用的作品数量，至少5篇；已有原文会复用，不跳过已入库作品。", ge=5)],
        *, service: ModuleType = Depends(get_styles),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回 task_id、task_path、status、poll_tool；任务结果含完整样本、标签、分析要求、完整模板、preparation_path、实际数量和失败明细。")]:
        """给一个作者主页和作品数量，准备风格蒸馏所需的原文与方法。

        入参：
            profile_url：抖音作者主页。
            count：希望选用的最新视频作品数量，至少5篇；已有原文直接复用，其余下载并转写。

        出参：
            返回任务标识，用 analysis_get_task 取得结果。
            结果包含 samples、tag_samples、instructions、references、profile_id、sample_count、sample_manifest 和 preparation_path。
            references 已含分析方法、档案格式和写作技能模板；requested_count、collected_count、reused_count、completed、failures 说明实际采集情况。
            你阅读全文并完成分析，再用 analysis_save_author_style 保存；转写状态按实际返回保留。
        """
        return {**service.start_style_preparation(profile_url, count), "poll_tool": "analysis_get_task"}

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_save_author_style(
        preparation_path: Annotated[str, Field(description="准备任务返回的 preparation_path，内含本次作者、原文样本和来源记录。")],
        style_profile: Annotated[dict, Field(description="你提炼的完整风格档案，按准备结果中的格式填写，profile_id、sample_count、source_manifest 须与本次样本一致。")],
        analysis_report: Annotated[str, Field(description="完整中文分析报告，包含可追溯的原文依据。")],
        writing_skill: Annotated[str, Field(description="完整写作技能正文，按准备结果提供的模板编写。")],
        make_default: Annotated[bool, Field(description="是否设为默认参考作者，默认false；按用户要求设置。") ] = False,
        *, service: ModuleType = Depends(get_styles),
    ) -> Annotated[dict[str, JsonValue], Field(description="返回作者信息、风格档案、分析报告、写作技能及本地保存路径，包含默认作者状态。")]:
        """保存你完成的作者风格分析，无需重新传样本或重复采集。

        入参：
            preparation_path：准备任务返回的记录路径。
            style_profile：完整风格档案，来源指纹与本次样本一致。
            analysis_report：中文分析报告。
            writing_skill：写作技能正文。
            make_default：是否设为默认作者，默认false。

        出参：
            返回作者信息、style_profile、analysis_report、writing_skill、profile_path、skill_path、report_path 和 is_default。
            保存前共用来源、原文依据、标签和技能格式校验；不同作者分别保存在本地。
        """
        return service.save_prepared_style(preparation_path, style_profile, analysis_report, writing_skill, make_default)

    @mcp.resource("media-analysis://author-styles", mime_type="application/json")
    def list_saved_author_styles(*, service: ModuleType = Depends(get_styles)) -> dict:
        """读取已保存的作者档案目录。"""
        return service.list_styles()

    @mcp.resource("media-analysis://author-style/saved/{author}", mime_type="application/json")
    def read_saved_author_style(author: str, *, service: ModuleType = Depends(get_styles)) -> dict:
        """按作者标识、昵称或风格标识读取完整档案。"""
        return service.get_style(author)
