"""作者风格准备、档案管理和方法参考工具。"""

from fastmcp import FastMCP
from typing import Annotated, Literal, Callable
from types import ModuleType
from pydantic import Field, JsonValue
from mcp.types import ToolAnnotations
from fastmcp.dependencies import Depends
from ..dependencies import get_styles


def register_tools(mcp: FastMCP) -> None:
    """将本模块的工具和资源注册到指定服务。"""

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_prepare_author_style(
        author: Annotated[str, Field(description="本次要分析的作者标识或名称。")],
        samples: Annotated[
            list[dict],
            Field(
                description="至少 5 篇完整样本，每项包含 id、title、content、metadata；metadata 必须包含 source_profile_url 或 sec_user_id，可包含作者名称与原始发布标签。"
            ),
        ],
        limit: Annotated[
            int,
            Field(
                description="本次最多选用的样本数量，范围 5～50，默认 40。", ge=5, le=50
            ),
        ] = 40,
        *,
        service: ModuleType = Depends(get_styles),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回作者标识、profile_id、sample_count、samples、sample_manifest、tag_samples、instructions、methodology 和 references。来源指纹用于随后保存时校验；宿主阅读样本并完成分析。"
        ),
    ]:
        """校验作者完整样本，准备宿主进行风格蒸馏所需的材料。

        入参：
            author：本次要分析的作者标识或名称。
            samples：至少 5 篇完整样本，每项包含 id、title、content、metadata；metadata 必须包含 source_profile_url 或 sec_user_id，可包含作者名称与原始发布标签。
            limit：本次最多选用的样本数量，范围 5～50，默认 40。

        出参：
            返回作者标识、profile_id、sample_count、samples、sample_manifest、tag_samples、instructions、methodology 和 references。来源指纹用于随后保存时校验；宿主阅读样本并完成分析。"""
        return service.prepare_style(author, samples, limit)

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
        *,
        service: ModuleType = Depends(get_styles),
    ) -> Annotated[
        dict[str, JsonValue],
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
            return service.list_styles()
        if action == "get":
            return service.get_style(author)
        if action == "set_default":
            return service.set_default(author)
        return service.save_style(
            author,
            samples,
            style_profile or {},
            analysis_report,
            writing_skill,
            make_default,
        )

    @mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
    def analysis_get_style_alchemy_reference(
        name: Annotated[
            Literal[
                "analysis-framework", "style-profile-schema", "writing-skill-template"
            ],
            Field(
                description="参考材料名称：analysis-framework、style-profile-schema、writing-skill-template。"
            ),
        ],
        *,
        service: ModuleType = Depends(get_styles),
    ) -> Annotated[
        dict[str, JsonValue],
        Field(
            description="返回 name 和 content，其中 content 为完整的中文 Markdown 参考内容。"
        ),
    ]:
        """读取随包提供的作者风格分析方法、档案规范或写作模板。

        入参：
            name：参考材料名称：analysis-framework、style-profile-schema、writing-skill-template。

        出参：
            返回 name 和 content，其中 content 为完整的中文 Markdown 参考内容。"""
        return {"name": name, "content": service.read_methodology(name)}

    @mcp.resource("media-analysis://author-style/{name}", mime_type="text/markdown")
    def read_author_style_reference(
        name: str, *, service: ModuleType = Depends(get_styles)
    ) -> str:
        """读取方法参考资源；入参为参考名称，出参为完整 Markdown。"""
        return service.read_methodology(name)
