"""读取随包提供的作者风格分析方法、档案规范或写作模板。"""

from typing import Annotated, Literal
from pydantic import Field
from mcp.types import ToolAnnotations
from ..server import mcp
from media_analysis.services.author_styles import read_methodology


@mcp.tool(annotations=ToolAnnotations(openWorldHint=True))
def analysis_get_style_alchemy_reference(
    name: Annotated[
        Literal["analysis-framework", "style-profile-schema", "writing-skill-template"],
        Field(
            description="参考材料名称：analysis-framework、style-profile-schema、writing-skill-template。"
        ),
    ],
) -> Annotated[
    dict,
    Field(
        description="返回 name 和 content，其中 content 为完整的中文 Markdown 参考内容。"
    ),
]:
    """读取随包提供的作者风格分析方法、档案规范或写作模板。

    入参：
        name：参考材料名称：analysis-framework、style-profile-schema、writing-skill-template。

    出参：
        返回 name 和 content，其中 content 为完整的中文 Markdown 参考内容。"""
    return {"name": name, "content": read_methodology(name)}
