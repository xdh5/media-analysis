"""保存、读取作者风格档案，或选择本地默认作者。"""

from typing import Annotated, Literal
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.infrastructure.author_styles import (
    get_style,
    list_styles,
    set_default,
)
from media_analysis.services.author_styles import save_style


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_manage_author_styles(
    action: Annotated[
        Literal["list", "get", "save", "set_default"],
        Field(
            description="操作：list 列出档案、get 读取、save 校验保存、set_default 选择默认作者。"
        ),
    ] = "list",
    author: Annotated[
        str,
        Field(
            description="作者主页、账号标识、风格标识或唯一昵称；get 留空时读取已设置的默认作者。"
        ),
    ] = "",
    samples: Annotated[
        list[dict] | None,
        Field(
            description="save 必填的完整来源样本，格式同 analysis_prepare_author_style；其他操作可省略。"
        ),
    ] = None,
    style_profile: Annotated[
        dict | None,
        Field(
            description="save 必填的风格档案，包含准备结果中的 profile_id、sample_count、source_manifest 以及分析维度与原文依据。"
        ),
    ] = None,
    analysis_report: Annotated[
        str, Field(description="save 必填的完整分析报告，使用中文 Markdown。")
    ] = "",
    writing_skill: Annotated[
        str,
        Field(
            description="save 必填的写作技能正文，包含正确的 frontmatter 和风格档案引用。"
        ),
    ] = "",
    make_default: Annotated[
        bool,
        Field(
            description="save 成功后是否设为默认作者，默认 false；仅按用户要求设置。"
        ),
    ] = False,
) -> Annotated[
    dict,
    Field(
        description="list 返回 records 和 storage_directory；get、save、set_default 返回作者元数据、style_profile、analysis_report、writing_skill，以及 profile_path、skill_path、report_path。本地保存的内容不上传远端数据库。"
    ),
]:
    """保存、读取作者风格档案，或选择本地默认作者。

    入参：
        action：操作：list 列出档案、get 读取、save 校验保存、set_default 选择默认作者。
        author：作者主页、账号标识、风格标识或唯一昵称；get 留空时读取已设置的默认作者。
        samples：save 必填的完整来源样本，格式同 analysis_prepare_author_style；其他操作可省略。
        style_profile：save 必填的风格档案，包含准备结果中的 profile_id、sample_count、source_manifest 以及分析维度与原文依据。
        analysis_report：save 必填的完整分析报告，使用中文 Markdown。
        writing_skill：save 必填的写作技能正文，包含正确的 frontmatter 和风格档案引用。
        make_default：save 成功后是否设为默认作者，默认 false；仅按用户要求设置。

    出参：
        list 返回 records 和 storage_directory；get、save、set_default 返回作者元数据、style_profile、analysis_report、writing_skill，以及 profile_path、skill_path、report_path。本地保存的内容不上传远端数据库。"""
    if action == "list":
        return list_styles()
    if action == "get":
        return get_style(author)
    if action == "set_default":
        return set_default(author)
    return save_style(
        author,
        samples,
        style_profile or {},
        analysis_report,
        writing_skill,
        make_default,
    )
