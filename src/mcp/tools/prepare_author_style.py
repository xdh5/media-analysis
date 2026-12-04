"""校验作者完整样本，准备宿主进行风格蒸馏所需的材料。"""

from typing import Annotated
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.services.author_styles import prepare_style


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
        Field(description="本次最多选用的样本数量，范围 5～50，默认 40。", ge=5, le=50),
    ] = 40,
) -> Annotated[
    dict,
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
    return prepare_style(author, samples, limit)
